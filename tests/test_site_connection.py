"""The meters and the contracted power of the whole site."""

import pytest
import pytest_asyncio

from src.database.repository import SettingsRepository


@pytest_asyncio.fixture
async def site(admin_client, test_db_pool):
    """Adds meters by name; removes them and the site settings afterwards."""
    await test_db_pool.execute("DELETE FROM meters_config")
    ids: dict[str, int] = {}

    async def add(name: str, limit: float = 100, parent: str | None = None, active: bool = True) -> int:
        response = await admin_client.post("/meters", json={
            "name": name, "ip_address": f"10.20.0.{len(ids) + 1}", "contracted_power_kw": limit,
            "parent_meter_id": ids.get(parent), "is_active": active,
        })
        assert response.status_code == 201, response.text
        ids[name] = response.json()["id"]
        return ids[name]

    yield add
    await test_db_pool.execute("DELETE FROM meters_config")
    await test_db_pool.execute("DELETE FROM app_settings WHERE key LIKE 'site_%'")


async def test_single_root_meter_is_the_site(site, test_db_pool):
    main = await site("main", limit=250)
    await site("hall", parent="main")
    await site("old", active=False)
    assert await SettingsRepository(test_db_pool).get_site_connection() == {
        "meter_ids": [main], "contracted_power_kw": 250.0}


async def test_several_root_meters_need_the_power_entered(site, admin_client, test_db_pool):
    first, second = await site("tr1"), await site("tr2")
    repo = SettingsRepository(test_db_pool)
    assert await repo.get_site_connection() == {"meter_ids": [first, second], "contracted_power_kw": None}

    response = await admin_client.put("/settings", json={"site_contracted_power_kw": 160.5})
    assert response.status_code == 204
    assert (await repo.get_site_connection())["contracted_power_kw"] == 160.5

    await admin_client.put("/settings", json={"energy_price_kwh": 0.85})  # says nothing about the site
    assert (await repo.get_site_connection())["contracted_power_kw"] == 160.5
    await admin_client.put("/settings", json={"site_contracted_power_kw": None})
    assert (await repo.get_site_connection())["contracted_power_kw"] is None


async def test_chosen_meter_below_another_is_not_counted_twice(site, admin_client, test_db_pool):
    main = await site("main")
    middle = await site("middle", parent="main")
    leaf = await site("leaf", parent="middle")
    await site("other")
    await admin_client.put("/settings", json={"site_meter_ids": [main, leaf, 999_999]})
    repo = SettingsRepository(test_db_pool)
    assert (await repo.get_site_connection())["meter_ids"] == [main]

    await admin_client.put("/settings", json={"site_meter_ids": [middle]})
    assert (await repo.get_site_connection())["meter_ids"] == [middle]
    assert (await admin_client.get("/settings")).json()["site_meter_ids"] == [middle]


async def test_without_meters_the_site_is_empty(site, test_db_pool):
    assert await SettingsRepository(test_db_pool).get_site_connection() == {
        "meter_ids": [], "contracted_power_kw": None}


@pytest.mark.parametrize("body", [
    {"site_contracted_power_kw": 0}, {"site_contracted_power_kw": -5}, {"site_meter_ids": ["x"]},
])
async def test_wrong_values_are_rejected(admin_client, body):
    assert (await admin_client.put("/settings", json=body)).status_code == 422


async def test_infinite_power_is_rejected(admin_client):
    response = await admin_client.put(
        "/settings", content='{"site_contracted_power_kw": 1e999}',
        headers={"Content-Type": "application/json"})
    assert response.status_code == 422
