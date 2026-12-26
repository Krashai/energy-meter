"""
Pytest configuration and fixtures for the Energy Monitor test suite.
"""

import asyncio
import os
import uuid
from typing import AsyncGenerator, Callable

import asyncpg
import pytest
import pytest_asyncio
from asyncpg import Pool
from fastapi import FastAPI
from httpx import AsyncClient

# Import the application's settings and main app object
from src.config import settings
from src.database.connection import get_pool, close_pool
from src.web.api import app as fastapi_app

# Read the database schema once
INIT_SQL = ""
try:
    sql_file_path = os.path.join(os.path.dirname(__file__), "..", "db", "init.sql")
    with open(sql_file_path, "r") as f:
        INIT_SQL = f.read()
except FileNotFoundError:
    pytest.fail("db/init.sql file not found. Make sure it exists at the project root.", pytrace=False)


# @pytest_asyncio.fixture(scope="session")
# def event_loop():
#     """
#     Creates a new event loop for the test session.
#     Prevents tests from interfering with each other.
#     """
#     loop = asyncio.get_event_loop_policy().new_event_loop()
#     yield loop
#     loop.close()


@pytest_asyncio.fixture(scope="session")
async def test_db_pool() -> AsyncGenerator[Pool, None]:
    """
    Main fixture to set up and tear down a temporary test database.
    
    This fixture creates a unique database for the test session, applies the
    schema, provides a connection pool, and then drops the database.
    """
    # Use a unique name for the test database
    db_name = f"test_db_{uuid.uuid4().hex}"
    
    # Connect to the default 'postgres' database to create the new test DB
    conn_to_postgres = await asyncpg.connect(
        user=settings.database.user,
        password=settings.database.password,
        host=settings.database.host,
        port=settings.database.port,
        database="postgres",
    )
    
    try:
        await conn_to_postgres.execute(f'CREATE DATABASE "{db_name}"')
    except Exception as e:
        pytest.fail(f"Failed to create test database: {e}", pytrace=False)
    finally:
        await conn_to_postgres.close()
    
    # Now connect to the newly created test database
    test_db_dsn = settings.database.dsn.replace(settings.database.name, db_name)
    
    test_pool = None
    try:
        test_pool = await asyncpg.create_pool(dsn=test_db_dsn)
        
        # Apply the database schema
        async with test_pool.acquire() as conn:
            await conn.execute(INIT_SQL)
        
        print(f"Test database '{db_name}' created and schema applied.")
        
        # Yield the pool to the tests
        yield test_pool
        
    finally:
        # Teardown: close the pool and drop the test database
        if test_pool:
            await test_pool.close()
        
        conn_to_postgres = await asyncpg.connect(
            user=settings.database.user,
            password=settings.database.password,
            host=settings.database.host,
            port=settings.database.port,
            database="postgres",
        )
        try:
            # Terminate any active connections to the test database
            await conn_to_postgres.execute(f"""
                SELECT pg_terminate_backend(pg_stat_activity.pid)
                FROM pg_stat_activity
                WHERE pg_stat_activity.datname = '{db_name}'
                  AND pid <> pg_backend_pid();
            """)
            await conn_to_postgres.execute(f'DROP DATABASE "{db_name}"')
            print(f"Test database '{db_name}' dropped.")
        except Exception as e:
            print(f"Warning: Failed to drop test database '{db_name}': {e}")
        finally:
            await conn_to_postgres.close()


@pytest_asyncio.fixture
async def api_client(test_db_pool: Pool) -> AsyncGenerator[AsyncClient, None]:
    """
    Pytest fixture that provides an isolated httpx.AsyncClient for API testing.
    
    This client is configured to talk to a test instance of the FastAPI app
    that uses the isolated test database.
    """
    
    # Dependency override: replace the production `get_pool` with one that
    # returns the test database pool.
    def override_get_pool() -> Pool:
        return test_db_pool

    fastapi_app.dependency_overrides[get_pool] = override_get_pool
    
    # Create the test client
    async with AsyncClient(app=fastapi_app, base_url="http://test") as client:
        yield client
    
    # Clear the dependency override after the test
    fastapi_app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def admin_client(api_client: AsyncClient) -> AsyncClient:
    """`api_client` logged in as the default administrator from db/init.sql."""
    response = await api_client.post(
        "/auth/login", data={"username": "admin", "password": "admin123"}
    )
    assert response.status_code == 200, response.text
    api_client.headers["Authorization"] = f"Bearer {response.json()['access_token']}"
    return api_client
