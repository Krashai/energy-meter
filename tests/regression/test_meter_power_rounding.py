"""A limit that NUMERIC(10,2) rounds to 0.00 used to be reported as rejected but
stay in the table, after which every read of the meter list (API and all loops) failed."""


async def test_rejected_meter_is_not_stored(admin_client):
    response = await admin_client.post("/meters", json={
        "name": "tiny", "ip_address": "10.9.0.1", "contracted_power_kw": 0.001,
    })
    assert response.status_code == 400

    listing = await admin_client.get("/meters")
    assert listing.status_code == 200
    assert all(m["name"] != "tiny" for m in listing.json())
