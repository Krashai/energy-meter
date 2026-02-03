"""
Database connection management for Energy Monitor.

Provides async PostgreSQL connection pooling using asyncpg.
"""

import asyncio
from typing import Optional

import asyncpg
from asyncpg import Pool

from src.config import settings
from src.logging_config import get_logger

logger = get_logger(__name__)

# Global connection pool
_pool: Optional[Pool] = None
_pool_lock = asyncio.Lock()


async def get_pool() -> Pool:
    """
    Get or create the database connection pool.
    
    Returns:
        asyncpg connection pool
        
    Raises:
        RuntimeError: If pool creation fails
    """
    global _pool
    
    async with _pool_lock:
        if _pool is None or _pool._closed:
            try:
                _pool = await asyncpg.create_pool(
                    dsn=settings.database.dsn,
                    min_size=settings.database.min_pool_size,
                    max_size=settings.database.max_pool_size,
                    command_timeout=60,
                    server_settings={
                        "application_name": "energy_monitor"
                    }
                )
                logger.info(
                    "database_pool_created",
                    host=settings.database.host,
                    database=settings.database.name,
                    min_size=settings.database.min_pool_size,
                    max_size=settings.database.max_pool_size
                )
            except Exception as e:
                logger.error("database_pool_creation_failed", error=str(e))
                raise RuntimeError(f"Failed to create database pool: {e}") from e
        
        return _pool


async def close_pool() -> None:
    """Close the database connection pool."""
    global _pool
    
    async with _pool_lock:
        if _pool is not None:
            await _pool.close()
            _pool = None
            logger.info("database_pool_closed")


async def check_connection() -> bool:
    """
    Check if database connection is healthy.
    
    Returns:
        True if connection is healthy, False otherwise
    """
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            result = await conn.fetchval("SELECT 1")
            return result == 1
    except Exception as e:
        logger.error("database_health_check_failed", error=str(e))
        return False


async def wait_for_database(max_retries: int = 30, delay_seconds: float = 2.0) -> None:
    """
    Wait for database to become available.
    
    Args:
        max_retries: Maximum number of connection attempts
        delay_seconds: Delay between attempts
        
    Raises:
        RuntimeError: If database doesn't become available
    """
    for attempt in range(max_retries):
        try:
            if await check_connection():
                logger.info("database_ready", attempts=attempt + 1)
                return
        except Exception:
            pass
        
        logger.warning(
            "database_not_ready",
            attempt=attempt + 1,
            max_retries=max_retries
        )
        await asyncio.sleep(delay_seconds)
    
    raise RuntimeError(f"Database not available after {max_retries} attempts")
