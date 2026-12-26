"""A report for a meter that does not exist was an empty success instead of a 404."""


async def test_unknown_meter_is_a_404(admin_client):
    response = await admin_client.post("/reports/generate", json={
        "meter_ids": [999999], "date_from": "2026-01-01T00:00:00Z",
        "date_to": "2026-01-02T00:00:00Z"})
    assert response.status_code == 404
