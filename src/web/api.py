"""
Web API for Energy Monitor configuration.

Provides RESTful endpoints for managing meter configurations.
"""

import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timezone
import csv
import io
import json
import math

import asyncpg
from fastapi import FastAPI, Depends, HTTPException, Query, Request, Response, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, StreamingResponse
from fastapi.security import OAuth2PasswordRequestForm
from asyncpg import Pool
from typing import List, Annotated

from src.logging_config import get_logger
from src.database.connection import get_pool
from src.database.repository import MeterRepository, ReportRepository, SettingsRepository, GroupRepository, UserRepository, EventRepository
from src.database.billing import BillingRepository
from src.loops.energy_guard import EnergyGuardState
from src.models import (
    MeterConfig, MeterCreate, MeterUpdate, ReportRequest, ReportResponse,
    AppSettings, AppSettingsUpdate, MeterGroup, MeterGroupCreate,
    MeterTestRequest, MonthlyStatement, Token, User, SystemEvent, TopologyNode, TopologyLiveEvent
)
from src.modbus.client import ModbusClient
from src.auth import create_access_token, password_fingerprint, verify_password
from src.web import login_limiter, power_guard, standstill
from src.web.deps import get_user_repo, get_current_user, get_admin_user
from src.web.startup import router as startup_router

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan - startup/shutdown hooks."""
    logger.info("api_startup")
    yield
    logger.info("api_shutdown")


app = FastAPI(
    title="Energy Monitor API",
    description="API for configuring and managing energy meters.",
    version="1.0.0",
    lifespan=lifespan,
)

@app.exception_handler(asyncpg.DataError)
async def database_rejected_value(request: Request, exc: asyncpg.DataError) -> JSONResponse:
    """A value out of range for its column (e.g. an id above INT) is the client's mistake."""
    logger.warning("database_rejected_value", path=request.url.path, error=str(exc))
    return JSONResponse(status_code=422, content={"detail": "Value out of range."})


# Mount static files
app.mount("/static", StaticFiles(directory="frontend"), name="static")


app.include_router(standstill.router)
app.include_router(power_guard.router)


@app.get("/", include_in_schema=False)
async def root():
    """Redirect to the dashboard."""
    return RedirectResponse(url="/static/index.html")


def get_meter_repo(pool: Pool = Depends(get_pool)) -> MeterRepository:
    """Dependency injection for MeterRepository."""
    return MeterRepository(pool)


def get_report_repo(pool: Pool = Depends(get_pool)) -> ReportRepository:
    """Dependency injection for ReportRepository."""
    return ReportRepository(pool)


def get_settings_repo(pool: Pool = Depends(get_pool)) -> SettingsRepository:
    """Dependency injection for SettingsRepository."""
    return SettingsRepository(pool)


def get_group_repo(pool: Pool = Depends(get_pool)) -> GroupRepository:
    """Dependency injection for GroupRepository."""
    return GroupRepository(pool)


def get_event_repo(pool: Pool = Depends(get_pool)) -> EventRepository:
    """Dependency injection for EventRepository."""
    return EventRepository(pool)


# --- Authentication Endpoints ---

@app.post(
    "/auth/login",
    response_model=Token,
    summary="Login to get access token",
    tags=["Authentication"],
)
async def login_for_access_token(
    request: Request,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    user_repo: Annotated[UserRepository, Depends(get_user_repo)],
):
    """
    Standard OAuth2 login flow.
    Exchanges username and password for a JWT access token.
    """
    # nginx passes the real address; without it (direct access) use the connection's own
    address = request.headers.get("x-real-ip") or (request.client.host if request.client else "")
    # Cut like the column, so that long made-up names do not fill the memory
    username = form_data.username[:50]
    wait = login_limiter.seconds_to_wait(address, username)
    if wait:
        logger.warning("login_blocked", address=address, username=username, wait_seconds=wait)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Zbyt wiele nieudanych prób logowania. Spróbuj ponownie za {math.ceil(wait / 60)} min.",
            headers={"Retry-After": str(wait)},
        )
    # Counted before the slow check, so that parallel guesses cannot slip through
    login_limiter.record_failure(address, username)

    user = await user_repo.get_user_by_username(form_data.username)

    # bcrypt takes about 0.2 s of processor time: keep it out of the event loop
    if not user or not await asyncio.to_thread(
        verify_password, form_data.password, user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")

    login_limiter.record_success(address, username)

    # Update last login time
    await user_repo.update_last_login(user.id)

    access_token = create_access_token(
        data={
            "sub": user.username,
            "role": user.role,
            "pwd": password_fingerprint(user.hashed_password),
        }
    )
    
    return Token(access_token=access_token, token_type="bearer")


@app.get(
    "/auth/me",
    response_model=User,
    summary="Get current user info",
    tags=["Authentication"],
)
async def read_users_me(
    current_user: Annotated[User, Depends(get_current_user)]
):
    """Get details of the currently logged-in user."""
    return current_user


@app.get(
    "/meters",
    response_model=List[MeterConfig],
    summary="Get all configured meters",
    tags=["Meters"],
)
async def get_all_meters(
    repo: MeterRepository = Depends(get_meter_repo),
    _: User = Depends(get_current_user),
):
    """
    Retrieve a list of all configured meters, including active and inactive ones.
    """
    return await repo.get_all_meters()


@app.post(
    "/meters",
    response_model=MeterConfig,
    status_code=201,
    summary="Add a new meter",
    tags=["Meters"],
)
async def create_meter(
    meter_data: MeterCreate,
    repo: MeterRepository = Depends(get_meter_repo),
    _: User = Depends(get_admin_user),
):
    """
    Add a new meter to the system configuration.
    The application will automatically start monitoring this meter on the next cycle.
    """
    try:
        new_meter = await repo.add_meter(meter_data)
        return new_meter
    except Exception as e:
        logger.error("meter_creation_failed", error=str(e))
        raise HTTPException(
            status_code=400,
            detail="Failed to create meter. A meter with the same name or IP address may already exist.",
        )


@app.put(
    "/meters/{meter_id}",
    response_model=MeterConfig,
    summary="Update a meter",
    tags=["Meters"],
)
async def update_meter(
    meter_id: int,
    meter_data: MeterUpdate,
    repo: MeterRepository = Depends(get_meter_repo),
    _: User = Depends(get_admin_user),
):
    """
    Update an existing meter configuration.
    Changes will be applied on the next monitoring cycle.
    """
    try:
        updated_meter = await repo.update_meter(meter_id, meter_data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except (asyncpg.DataError, asyncpg.IntegrityConstraintViolationError) as e:
        logger.error("meter_update_failed", meter_id=meter_id, error=str(e))
        raise HTTPException(
            status_code=400,
            detail="Failed to update meter. Check the values; the IP address may already be in use.",
        )
    if not updated_meter:
        raise HTTPException(
            status_code=404,
            detail=f"Meter with ID {meter_id} not found."
        )
    return updated_meter


@app.delete(
    "/meters/{meter_id}",
    status_code=204,
    summary="Delete a meter",
    tags=["Meters"],
)
async def delete_meter(
    meter_id: int,
    repo: MeterRepository = Depends(get_meter_repo),
    _: User = Depends(get_admin_user),
):
    """
    Delete a meter from the system configuration by its ID.
    The application will automatically stop monitoring this meter on the next cycle.
    """
    success = await repo.delete_meter(meter_id)
    if not success:
        raise HTTPException(
            status_code=404,
            detail=f"Meter with ID {meter_id} not found."
        )
    return Response(status_code=204)


@app.post(
    "/meters/test",
    summary="Test meter connection",
    tags=["Meters"],
)
async def test_meter_connection(
    test_data: MeterTestRequest,
    _: User = Depends(get_current_user),
):
    """
    Test connection to a meter before adding it.
    Attempts to connect and read active power.
    """
    # Create a temporary config object
    temp_config = MeterConfig(
        id=0, # Dummy ID
        name="TEST_METER",
        ip_address=test_data.ip_address,
        location="TEST",
        contracted_power_kw=1.0,
        modbus_unit_id=test_data.modbus_unit_id,
        modbus_port=test_data.modbus_port,
        is_active=True
    )
    
    client = ModbusClient(temp_config)
    try:
        async with client.connection():
            power = await client.read_active_power_kw()
            return {
                "status": "success", 
                "message": f"Connection successful. Active Power: {power:.2f} kW",
                "reading": power
            }
    except Exception as e:
        logger.warning("meter_test_failed", ip=test_data.ip_address, error=str(e))
        return {
            "status": "error",
            "message": "Connection failed. Check IP address, port, and that the device is reachable."
        }


@app.post(
    "/reports/generate",
    response_model=ReportResponse,
    summary="Generate energy report",
    tags=["Reports"],
)
async def generate_report(
    request: ReportRequest,
    repo: ReportRepository = Depends(get_report_repo),
    _: User = Depends(get_current_user),
):
    """
    Generate a detailed energy consumption and cost report for a specific period.
    Aggregates data using TimescaleDB time buckets.
    """
    report = await repo.generate_report(
        meter_ids=request.meter_ids,
        date_from=request.date_from,
        date_to=request.date_to,
        granularity=request.granularity.value,
        rate=request.rate_pln_per_kwh
    )
    
    if not report:
        raise HTTPException(
            status_code=404,
            detail="No data found for selected meters."
        )
        
    return report


@app.post(
    "/reports/export",
    summary="Export energy report to CSV",
    tags=["Reports"],
)
async def export_report_csv(
    request: ReportRequest,
    repo: ReportRepository = Depends(get_report_repo),
    current_user: User = Depends(get_current_user),
):
    """
    Generate and download a professional CSV report for selected meters and period.
    Includes metadata header, summary section, and detailed data using consistent LAG() logic.
    """
    # Use the same logic as Dashboard to ensure data consistency
    report = await repo.generate_report(
        meter_ids=request.meter_ids,
        date_from=request.date_from,
        date_to=request.date_to,
        granularity=request.granularity.value,
        rate=request.rate_pln_per_kwh
    )
    
    if not report or not report.get("data"):
        raise HTTPException(status_code=404, detail="No data to export")

    output = io.StringIO()
    # Use semicolon for better compatibility with Polish Excel
    writer = csv.writer(output, delimiter=';')
    
    # 1. METADATA HEADER
    writer.writerow(["RAPORT ZUŻYCIA ENERGII ELEKTRYCZNEJ"])
    writer.writerow(["Źródło:", report["device_name"]])
    writer.writerow(["Okres od (UTC):", request.date_from.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M")])
    writer.writerow(["Okres do (UTC):", request.date_to.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M")])
    writer.writerow(["Stawka (PLN/kWh):", f"{request.rate_pln_per_kwh:.4f}".replace('.', ',')])
    writer.writerow(["Wygenerowano przez:", current_user.full_name or current_user.username])
    writer.writerow(["Data wygenerowania:", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")])
    writer.writerow([]) # Separator
    
    # 2. SUMMARY SECTION
    writer.writerow(["PODSUMOWANIE OKRESU"])
    writer.writerow(["Całkowite zużycie (kWh):", f"{report['total_energy_kwh']:.2f}".replace('.', ',')])
    writer.writerow(["Całkowity koszt (PLN):", f"{report['total_cost_pln']:.2f}".replace('.', ',')])
    writer.writerow(["Maksymalna moc (kW):", f"{report['max_power_kw']:.2f}".replace('.', ',')])
    writer.writerow([]) # Separator
    
    # 3. DETAILED DATA TABLE
    writer.writerow(["DANE SZCZEGÓŁOWE"])
    writer.writerow([
        "Data i godzina (UTC)", 
        "Zużycie w interwale (kWh)", 
        "Koszt w interwale (PLN)", 
        "Średnia moc (kW)", 
        "Moc maksymalna (kW)"
    ])
    
    for row in report["data"]:
        energy = row['active_energy_kwh']
        writer.writerow([
            row['time'].strftime("%Y-%m-%d %H:%M"),
            f"{energy:.3f}".replace('.', ','),
            f"{row['cost_pln']:.2f}".replace('.', ','),
            f"{row['avg_power_kw']:.2f}".replace('.', ','),
            f"{row['max_power_kw']:.2f}".replace('.', ',')
        ])
    
    # Get the CSV string and encode with BOM for Excel compatibility
    csv_content = output.getvalue()
    bom = b'\xef\xbb\xbf'
    encoded_content = bom + csv_content.encode('utf-8')
    
    output.close()
    
    filename = f"raport_energii_{request.date_from.strftime('%Y%m%d')}_{request.date_to.strftime('%Y%m%d')}.csv"
    
    return StreamingResponse(
        iter([encoded_content]),
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename={filename}",
            "Content-Type": "text/csv; charset=utf-8"
        }
    )


@app.get(
    "/reports/monthly",
    response_model=MonthlyStatement,
    summary="Monthly statement of the site",
    tags=["Reports"],
)
async def get_monthly_statement(
    month: str = Query(pattern=r"^20\d\d-(0[1-9]|1[0-2])$", description="Calendar month, e.g. 2026-11"),
    pool: Pool = Depends(get_pool),
    _: User = Depends(get_current_user),
):
    """Energy, cost, peak power and reactive energy of one month, to compare with the invoice."""
    return await BillingRepository(pool).get_monthly_statement(month)


@app.get(
    "/settings",
    response_model=AppSettings,
    summary="Get global settings",
    tags=["Settings"],
)
async def get_settings(
    repo: SettingsRepository = Depends(get_settings_repo),
    _: User = Depends(get_current_user),
):
    """Get current application settings."""
    return await repo.get_settings()


@app.put(
    "/settings",
    summary="Update global settings",
    tags=["Settings"],
)
async def update_settings(
    settings: AppSettingsUpdate,
    repo: SettingsRepository = Depends(get_settings_repo),
    _: User = Depends(get_admin_user),
):
    """Update global application settings."""
    # Checked here because FastAPI cannot serialise inf in its own validation error
    if settings.energy_price_kwh is not None and math.isinf(settings.energy_price_kwh):
        raise HTTPException(status_code=422, detail="energy_price_kwh must be a finite number")
    if settings.site_contracted_power_kw is not None and math.isinf(settings.site_contracted_power_kw):
        raise HTTPException(status_code=422, detail="site_contracted_power_kw must be a finite number")
    if settings.energy_price_kwh is not None:
        await repo.update_price(settings.energy_price_kwh)
    if settings.thd_alarm_threshold_pct is not None or settings.energy_guard_correlation_window_sec is not None:
        await repo.update_energy_guard_settings(
            thd_threshold=settings.thd_alarm_threshold_pct,
            correlation_window_sec=settings.energy_guard_correlation_window_sec,
        )
    site = settings.model_dump(exclude_unset=True, include={"site_contracted_power_kw", "site_meter_ids"})
    if site:
        await repo.update_site_connection(site)
    return Response(status_code=204)


# --- System Events Endpoints ---

@app.get(
    "/events",
    summary="Get recent system events",
    tags=["System Logs"],
)
async def get_recent_events(
    limit: int = Query(default=100, ge=1, le=500),
    repo: EventRepository = Depends(get_event_repo),
    _: User = Depends(get_current_user),
):
    """Retrieve the most recent system log entries and device alerts."""
    return await repo.get_recent_events(limit)


# --- Group Management Endpoints ---

@app.get(
    "/groups",
    response_model=List[MeterGroup],
    summary="Get all meter groups",
    tags=["Groups"],
)
async def get_groups(
    repo: GroupRepository = Depends(get_group_repo),
    _: User = Depends(get_current_user),
):
    """Get list of all meter groups."""
    return await repo.get_all_groups()


@app.post(
    "/groups",
    response_model=MeterGroup,
    status_code=201,
    summary="Create a meter group",
    tags=["Groups"],
)
async def create_group(
    group: MeterGroupCreate,
    repo: GroupRepository = Depends(get_group_repo),
    _: User = Depends(get_admin_user),
):
    """Create a new group of meters."""
    try:
        return await repo.create_group(group.name, group.meter_ids)
    except Exception as e:
        logger.error("group_creation_failed", error=str(e))
        raise HTTPException(status_code=400, detail="Failed to create group.")


@app.delete(
    "/groups/{group_id}",
    status_code=204,
    summary="Delete a meter group",
    tags=["Groups"],
)
async def delete_group(
    group_id: int,
    repo: GroupRepository = Depends(get_group_repo),
    _: User = Depends(get_admin_user),
):
    """Delete a meter group."""
    success = await repo.delete_group(group_id)
    if not success:
        raise HTTPException(status_code=404, detail="Group not found")
    return Response(status_code=204)


# --- Topology Endpoints ---

@app.get(
    "/topology/tree",
    response_model=list[TopologyNode],
    summary="Get meter hierarchy as flat list",
    tags=["Topology"],
)
async def get_topology_tree(
    repo: MeterRepository = Depends(get_meter_repo),
    _: User = Depends(get_current_user),
):
    """
    Return all active meters as a flat list with parent_meter_id references.
    Frontend uses this to construct the visual tree.
    """
    return await repo.get_meter_tree()


@app.get(
    "/topology/unassigned",
    summary="Count meters without hierarchy assignment",
    tags=["Topology"],
)
async def get_unassigned_count(
    repo: MeterRepository = Depends(get_meter_repo),
    _: User = Depends(get_current_user),
):
    """Return count of active meters that have no parent and are not parents of others."""
    count = await repo.count_unassigned_meters()
    return {"unassigned_count": count}


def _sanitize(obj):
    """Recursively replace NaN/Inf floats with None so JSON.parse() in the browser doesn't choke."""
    if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
        return None
    if isinstance(obj, dict):
        return {k: _sanitize(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_sanitize(v) for v in obj]
    return obj


@app.get(
    "/topology/live",
    summary="SSE stream of live meter data for topology view",
    tags=["Topology"],
)
async def topology_live_stream(
    repo: MeterRepository = Depends(get_meter_repo),
    _: User = Depends(get_current_user),
):
    """
    Server-Sent Events stream. Emits a JSON array of TopologyLiveEvent every 5 seconds.
    Connect using fetch() with ReadableStream (not EventSource — requires auth header).
    Emits keepalive comments every 15s to detect dead connections.
    """
    async def event_generator():
        tick = 0
        try:
            while True:
                if tick % 3 == 0:
                    yield ": keepalive\n\n"

                try:
                    events = await asyncio.wait_for(repo.get_topology_snapshot(), timeout=4.0)
                    eg_state = EnergyGuardState.get()
                    enriched: list = []
                    for event in events:
                        status = eg_state.get_status(event.meter_id)
                        if status:
                            event = event.model_copy(update={
                                "harmonic_alarmed": status.is_root_alarmed,
                                "is_culprit": status.is_culprit,
                                "harmonic_current_a": status.harmonic_current_a,
                                "thd_voltage_avg": status.thd_voltage_avg if status.is_root_alarmed else None,
                            })
                        enriched.append(event)
                    payload = json.dumps(
                        [_sanitize(e.model_dump(mode="json")) for e in enriched],
                    )
                    yield f"data: {payload}\n\n"
                except asyncio.TimeoutError:
                    logger.warning("topology_sse_snapshot_timeout")
                except asyncio.CancelledError:
                    raise
                except Exception as e:
                    logger.error("topology_sse_snapshot_error", error=str(e))

                tick += 1
                await asyncio.sleep(5)
        except asyncio.CancelledError:
            logger.info("topology_sse_client_disconnected")
            raise

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )


app.include_router(startup_router)


@app.get("/{full_path:path}", include_in_schema=False)
async def spa_fallback(full_path: str):
    return FileResponse("frontend/index.html")
