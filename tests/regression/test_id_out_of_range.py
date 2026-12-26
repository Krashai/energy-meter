"""Ids larger than a PostgreSQL INT caused a 500."""

import pytest

BIG = 2**40


@pytest.mark.parametrize("method, path, body, expected", [
    ("PUT", f"/meters/{BIG}", {"name": "x"}, 400),  # as any invalid update
    ("DELETE", f"/meters/{BIG}", None, 422),
    ("DELETE", f"/groups/{BIG}", None, 422),
    ("POST", "/reports/generate", {"meter_ids": [BIG], "date_from": "2026-01-01T00:00:00Z",
                                   "date_to": "2026-01-02T00:00:00Z"}, 422),
])
async def test_oversized_id_is_a_client_error(admin_client, method, path, body, expected):
    response = await admin_client.request(method, path, json=body)
    assert response.status_code == expected
