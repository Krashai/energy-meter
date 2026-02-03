"""
Web API for Energy Monitor configuration.

Provides RESTful endpoints for managing meter configurations.
"""

from fastapi import FastAPI, Depends, HTTPException, Response
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from asyncpg import Pool
from typing import List

from src.logging_config import get_logger
from src.database.connection import get_pool
from src.database.repository import MeterRepository, ReportRepository, SettingsRepository, GroupRepository
from src.models import MeterConfig, MeterCreate, ReportRequest, ReportResponse, AppSettings, AppSettingsUpdate, MeterGroup, MeterGroupCreate, MeterTestRequest
from src.modbus.client import ModbusClient

logger = get_logger(__name__)

app = FastAPI(
    title="Energy Monitor API",
    description="API for configuring and managing energy meters.",
    version="1.0.0",
)

# Mount static files
app.mount("/static", StaticFiles(directory="frontend"), name="static")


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


@app.on_event("startup")
async def startup_event():
    """Log API startup."""
    logger.info("api_startup")


@app.get(
    "/meters",
    response_model=List[MeterConfig],
    summary="Get all configured meters",
    tags=["Meters"],
)
async def get_all_meters(repo: MeterRepository = Depends(get_meter_repo)):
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
            detail=f"Failed to create meter. Check if a meter with the same name or IP already exists. Error: {e}",
        )


@app.delete(
    "/meters/{meter_id}",
    status_code=204,
    summary="Delete a meter",
    tags=["Meters"],
)
async def delete_meter(
    meter_id: int,
    repo: MeterRepository = Depends(get_meter_repo),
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
async def test_meter_connection(test_data: MeterTestRequest):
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
        logger.warning(f"Test connection failed for {test_data.ip_address}: {e}")
        return {
            "status": "error", 
            "message": str(e)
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


@app.get(
    "/settings",
    response_model=AppSettings,
    summary="Get global settings",
    tags=["Settings"],
)
async def get_settings(repo: SettingsRepository = Depends(get_settings_repo)):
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
):
    """Update global application settings (e.g. energy price)."""
    await repo.update_price(settings.energy_price_kwh)
    return Response(status_code=204)


# --- Group Management Endpoints ---

@app.get(
    "/groups",
    response_model=List[MeterGroup],
    summary="Get all meter groups",
    tags=["Groups"],
)
async def get_groups(repo: GroupRepository = Depends(get_group_repo)):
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
):
    """Create a new group of meters."""
    try:
        return await repo.create_group(group.name, group.meter_ids)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete(
    "/groups/{group_id}",
    status_code=204,
    summary="Delete a meter group",
    tags=["Groups"],
)
async def delete_group(
    group_id: int,
    repo: GroupRepository = Depends(get_group_repo),
):
    """Delete a meter group."""
    success = await repo.delete_group(group_id)
    if not success:
        raise HTTPException(status_code=404, detail="Group not found")
    return Response(status_code=204)
