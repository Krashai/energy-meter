"""One date with a time zone and one without caused a 500 instead of a validation error."""

import pytest


@pytest.mark.parametrize("path", ["/reports/generate", "/reports/export"])
async def test_mixed_naive_and_aware_dates_are_rejected(admin_client, path):
    response = await admin_client.post(path, json={
        "meter_ids": [1], "date_from": "2026-01-01T00:00:00", "date_to": "2026-01-02T00:00:00Z"})
    assert response.status_code == 422
