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
_pool_lock: Optional[asyncio.Lock] = None


def _get_pool_lock() -> asyncio.Lock:
    """Return the singleton pool lock, creating it inside the running event loop.

    asyncio.Lock() at module level binds to whatever loop is active at import
    time — on Python 3.9 (Raspberry Pi OS default) that raises a
    DeprecationWarning and the lock silently breaks when asyncio.run() creates a
    new loop. Creating it lazily, on first use inside an async context, avoids
    the problem on all Python versions.
    """
    global _pool_lock
    if _pool_lock is None:
        _pool_lock = asyncio.Lock()
    return _pool_lock


async def get_pool() -> Pool:
    """
    Get or create the database connection pool.
    
    Returns:
        asyncpg connection pool
        
    Raises:
        RuntimeError: If pool creation fails
    """
    global _pool
    
    async with _get_pool_lock():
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
    
    async with _get_pool_lock():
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
                # Auto-initialize schema if needed
                await initialize_schema()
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


async def initialize_schema() -> None:
    """
    Initialize database schema if tables are missing.
    Reads from db/init.sql.
    """
    import os
    
    pool = await get_pool()
    
    async with pool.acquire() as conn:
        # Check if a core table exists
        table_exists = await conn.fetchval("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'meters_config'
            );
        """)
        
        if table_exists:
            logger.info("database_schema_already_exists")
            return
            
        logger.info("initializing_database_schema")
        
        # Paths to check (local dev vs docker)
        sql_path = "db/init.sql"
        if not os.path.exists(sql_path):
            sql_path = "/app/db/init.sql"
            
        if not os.path.exists(sql_path):
            logger.error("init_sql_not_found", searched_path=sql_path)
            return

        try:
            with open(sql_path, "r", encoding="utf-8") as f:
                sql_content = f.read()
            
            # Execute script. asyncpg's execute() can handle multiple statements.
            await conn.execute(sql_content)
            logger.info("database_schema_initialized_successfully")
            
        except Exception as e:
            logger.error("database_schema_initialization_failed", error=str(e))
            # We don't raise here to allow the app to try and start anyway, 
            # though it will likely fail later.
