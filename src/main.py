"""
Energy Monitor - Main Application Entry Point.

This module starts the Energy Monitor system with two concurrent loops:
1. Power Guard Loop - Real-time power monitoring (15-30s interval)
2. Archiver Loop - 15-minute billing data collection

Usage:
    python -m src.main
"""

import asyncio
import signal
import sys
from typing import Optional

import uvicorn

from src.config import settings
from src.logging_config import configure_logging, get_logger
from src.database.connection import get_pool, close_pool, wait_for_database
from src.database.grafana_role import ensure_grafana_role
from src.database.repository import MeterRepository, EventRepository
from src.models import SystemEvent, SystemEventType, EventSeverity
from src.loops.power_guard import power_guard_loop
from src.loops.archiver import archiver_loop
from src.loops.energy_guard import energy_guard_loop
from src.notifications.dispatcher import NotificationDispatcher
from src.web.api import app as fastapi_app

# Configure logging before anything else
configure_logging()
logger = get_logger(__name__)


async def run_web_server() -> None:
    """Run the FastAPI web server using Uvicorn."""
    config = uvicorn.Config(
        app=fastapi_app,
        host=settings.api.host,
        port=settings.api.port,
        log_level=settings.api.log_level,
        factory=False,
    )
    server = uvicorn.Server(config)
    logger.info("api_starting", host=settings.api.host, port=settings.api.port)
    await server.serve()


class EnergyMonitor:
    """
    Main Energy Monitor application controller.
    
    Manages lifecycle of the monitoring loops and handles graceful shutdown.
    """
    
    def __init__(self):
        self._shutdown_event = asyncio.Event()
        self._tasks: list[asyncio.Task] = []
        self._pool = None
    
    async def start(self) -> None:
        """Start the Energy Monitor system."""
        logger.info("energy_monitor_starting", version="1.1.0")
        
        try:
            # Wait for database to be ready
            logger.info("waiting_for_database")
            await wait_for_database()
            
            # Get database pool
            self._pool = await get_pool()
            await ensure_grafana_role(self._pool)
            
            # Check for meters to provide a helpful startup message
            meter_repo = MeterRepository(self._pool)
            initial_meters = await meter_repo.get_active_meters()
            
            if not initial_meters:
                logger.warning("no_active_meters_found_at_startup")
            else:
                logger.info(
                    "meters_loaded_at_startup", 
                    count=len(initial_meters), 
                    meters=[m.name for m in initial_meters]
                )
            
            # Send startup notification
            dispatcher = NotificationDispatcher(self._pool)
            await dispatcher.send_startup_notification(len(initial_meters))
            
            # Record system startup event in DB
            event_repo = EventRepository(self._pool)
            await event_repo.save_event(SystemEvent(
                source_type="SYSTEM",
                event_type=SystemEventType.SYSTEM_STARTUP,
                severity=EventSeverity.INFO,
                message=f"System Energy Monitor uruchomiony z {len(initial_meters)} aktywnymi licznikami."
            ))
            
            # Start monitoring loops and web server as concurrent tasks
            self._tasks = [
                asyncio.create_task(
                    power_guard_loop(self._pool),
                    name="power_guard"
                ),
                asyncio.create_task(
                    archiver_loop(self._pool),
                    name="archiver"
                ),
                asyncio.create_task(
                    energy_guard_loop(self._pool),
                    name="energy_guard"
                ),
                asyncio.create_task(
                    run_web_server(),
                    name="web_server"
                ),
            ]
            
            logger.info("loops_started", loops=[t.get_name() for t in self._tasks])
            
            # Wait for shutdown signal or task failure
            done, pending = await asyncio.wait(
                self._tasks,
                return_when=asyncio.FIRST_COMPLETED
            )
            
            # Check if any task failed
            for task in done:
                if task.exception():
                    logger.error(
                        "task_failed",
                        task_name=task.get_name(),
                        error=str(task.exception()),
                        exc_info=task.exception()
                    )
            
        except asyncio.CancelledError:
            logger.info("shutdown_requested")
        except Exception as e:
            logger.error("startup_failed", error=str(e), exc_info=e)
            raise
        finally:
            await self.shutdown()
    
    async def shutdown(self) -> None:
        """Gracefully shutdown the Energy Monitor."""
        logger.info("shutting_down")
        
        # Cancel all running tasks
        for task in self._tasks:
            if not task.done():
                task.cancel()
                try:
                    await asyncio.wait_for(task, timeout=5.0)
                except (asyncio.CancelledError, asyncio.TimeoutError):
                    pass
        
        # Close database pool
        await close_pool()
        
        logger.info("shutdown_complete")


def setup_signal_handlers(monitor: EnergyMonitor) -> None:
    """
    Setup OS signal handlers for graceful shutdown.
    
    Args:
        monitor: EnergyMonitor instance
    """
    def handle_signal(sig: signal.Signals) -> None:
        logger.info("signal_received", signal=sig.name)
        # Cancel all tasks to trigger shutdown
        for task in asyncio.all_tasks():
            task.cancel()
    
    loop = asyncio.get_running_loop()
    
    # Handle SIGTERM and SIGINT
    for sig in (signal.SIGTERM, signal.SIGINT):
        try:
            loop.add_signal_handler(sig, lambda s=sig: handle_signal(s))
        except NotImplementedError:
            # Windows doesn't support add_signal_handler
            signal.signal(sig, lambda s, f: handle_signal(signal.Signals(s)))


async def async_main() -> None:
    """Async entry point."""
    monitor = EnergyMonitor()
    
    try:
        setup_signal_handlers(monitor)
    except Exception as e:
        logger.warning("signal_handler_setup_failed", error=str(e))
    
    await monitor.start()


def main() -> None:
    """Main entry point."""
    try:
        asyncio.run(async_main())
    except KeyboardInterrupt:
        logger.info("interrupted_by_user")
    except Exception as e:
        logger.error("fatal_error", error=str(e))
        sys.exit(1)


if __name__ == "__main__":
    main()
