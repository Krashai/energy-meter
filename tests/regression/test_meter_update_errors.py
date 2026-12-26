"""PUT /meters/{id} answered 500 to input that POST /meters rejects with 400."""

import pytest
import pytest_asyncio


@pytest_asyncio.fixture
async def two_meters(admin_client):
    ids = []
    for n in (1, 2):
        r = await admin_client.post("/meters", json={
            "name": f"upd-{n}", "ip_address": f"10.9.1.{n}", "contracted_power_kw": 10,
        })
        ids.append(r.json()["id"])
    yield ids
    for meter_id in ids:
        await admin_client.delete(f"/meters/{meter_id}")


@pytest.mark.parametrize("change", [
    {"ip_address": "not-an-ip"},
    {"ip_address": "10.9.1.2"},  # taken by the other meter
    {"name": "x" * 51},
    {"name": None},
    {"contracted_power_kw": 1e12},
    {"parent_meter_id": 2_000_000_000},
], ids=["bad-ip", "duplicate-ip", "long-name", "null-name", "huge-limit", "unknown-parent"])
async def test_invalid_update_is_a_400_and_changes_nothing(admin_client, two_meters, change):
    before = (await admin_client.get("/meters")).json()
    response = await admin_client.put(f"/meters/{two_meters[0]}", json=change)
    assert response.status_code == 400
    assert (await admin_client.get("/meters")).json() == before
