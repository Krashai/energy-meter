"""
Integration tests for the Energy Monitor Web API.

These tests use the `api_client` fixture defined in `conftest.py`
to send HTTP requests to a test instance of the application that is
connected to a temporary, isolated test database.
"""

import pytest
from httpx import AsyncClient

from src.models import MeterConfig

pytestmark = pytest.mark.asyncio


async def test_get_meters_empty(admin_client: AsyncClient):
    """
    Test GET /meters when the database is empty.
    It should return an empty list and a 200 OK status.
    """
    response = await admin_client.get("/meters")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize("method, path", [
    ("GET", "/meters"), ("POST", "/meters"), ("PUT", "/meters/1"), ("DELETE", "/meters/1"),
    ("POST", "/meters/test"), ("GET", "/groups"), ("POST", "/groups"), ("GET", "/settings"),
    ("PUT", "/settings"), ("GET", "/events"), ("POST", "/reports/generate"),
    ("POST", "/reports/export"), ("GET", "/topology/tree"), ("GET", "/topology/live"),
])
async def test_endpoints_require_login(api_client: AsyncClient, method: str, path: str):
    """Every data endpoint must reject a request without a token."""
    response = await api_client.request(method, path)
    assert response.status_code == 401


async def test_create_and_get_meter(admin_client: AsyncClient):
    """
    Test creating a new meter via POST /meters and then retrieving it.
    """
    # Define the new meter data
    new_meter_data = {
        "ip_address": "192.168.1.101",
        "name": "Test Meter 1",
        "location": "Test Location",
        "contracted_power_kw": 150.75,
        "modbus_unit_id": 1,
        "modbus_port": 502,
        "is_active": True,
    }
    
    # 1. Create the meter
    response = await admin_client.post("/meters", json=new_meter_data)
    
    # Check the response
    assert response.status_code == 201, response.text
    created_meter = response.json()
    
    # Verify the returned data matches what was sent, plus the new ID
    assert "id" in created_meter
    assert created_meter["name"] == new_meter_data["name"]
    assert created_meter["ip_address"] == new_meter_data["ip_address"]
    assert created_meter["contracted_power_kw"] == new_meter_data["contracted_power_kw"]
    
    # Store the new ID for later use
    meter_id = created_meter["id"]
    
    # 2. Get all meters and verify the new one is there
    response = await admin_client.get("/meters")
    assert response.status_code == 200
    meters_list = response.json()
    
    assert len(meters_list) == 1
    assert meters_list[0]["id"] == meter_id
    assert meters_list[0]["name"] == new_meter_data["name"]

    # Leave the shared session database empty for the next tests
    assert (await admin_client.delete(f"/meters/{meter_id}")).status_code == 204


async def test_create_meter_validation_error(admin_client: AsyncClient):
    """
    Test that POST /meters returns a 422 Unprocessable Entity error
    if the request payload is invalid.
    """
    # Invalid data: 'name' is missing, which is a required field
    invalid_meter_data = {
        "ip_address": "192.168.1.102",
        "contracted_power_kw": 100.0,
    }
    
    response = await admin_client.post("/meters", json=invalid_meter_data)
    assert response.status_code == 422


async def test_delete_meter(admin_client: AsyncClient):
    """
    Test deleting a meter. It should first create a meter, then delete it,
    and finally verify that it's gone.
    """
    # 1. Create a meter to delete
    meter_to_delete = {
        "ip_address": "192.168.1.103",
        "name": "Meter to be Deleted",
        "contracted_power_kw": 50.0,
    }
    post_response = await admin_client.post("/meters", json=meter_to_delete)
    assert post_response.status_code == 201
    meter_id = post_response.json()["id"]
    
    # 2. Delete the meter
    delete_response = await admin_client.delete(f"/meters/{meter_id}")
    assert delete_response.status_code == 204
    
    # 3. Verify it's gone
    get_response = await admin_client.get("/meters")
    assert get_response.status_code == 200
    # The list should now be empty (assuming tests run in order on an empty DB)
    # A more robust check is to ensure the ID is not in the list
    existing_ids = [meter["id"] for meter in get_response.json()]
    assert meter_id not in existing_ids


async def test_delete_meter_not_found(admin_client: AsyncClient):
    """
    Test that DELETE /meters/{meter_id} returns a 404 Not Found error
    if the meter ID does not exist.
    """
    non_existent_id = 99999
    response = await admin_client.delete(f"/meters/{non_existent_id}")
    assert response.status_code == 404


# --- Authentication Tests ---

async def test_login_success(api_client: AsyncClient):
    """
    Test successful login with default admin credentials.
    """
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    # OAuth2 login uses form data, not JSON
    response = await api_client.post("/auth/login", data=login_data)
    
    assert response.status_code == 200
    token_data = response.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"


async def test_login_failure(api_client: AsyncClient):
    """
    Test login failure with incorrect credentials.
    """
    login_data = {
        "username": "admin",
        "password": "wrongpassword"
    }
    response = await api_client.post("/auth/login", data=login_data)
    
    assert response.status_code == 401
    assert "detail" in response.json()


async def test_get_current_user_info(api_client: AsyncClient):
    """
    Test retrieving info about the currently logged-in user.
    """
    # 1. Login to get token
    login_data = {"username": "admin", "password": "admin123"}
    login_res = await api_client.post("/auth/login", data=login_data)
    token = login_res.json()["access_token"]
    
    # 2. Call /auth/me with token
    headers = {"Authorization": f"Bearer {token}"}
    response = await api_client.get("/auth/me", headers=headers)
    
    assert response.status_code == 200
    user_data = response.json()
    assert user_data["username"] == "admin"
    assert user_data["role"] == "admin"
    assert "hashed_password" not in user_data  # Security check
