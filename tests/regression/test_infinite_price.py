"""An infinite price was stored, and /settings then returned null, breaking the UI."""


async def test_infinite_price_is_rejected(admin_client):
    before = (await admin_client.get("/settings")).json()
    response = await admin_client.put(
        "/settings", content='{"energy_price_kwh": 1e999}',
        headers={"Content-Type": "application/json"})
    assert response.status_code == 422
    assert (await admin_client.get("/settings")).json() == before
