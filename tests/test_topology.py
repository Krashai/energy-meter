"""
Tests for topology feature: MeterRepository tree methods + API endpoints.
"""

import pytest
import pytest_asyncio
from asyncpg import Pool

from src.database.repository import MeterRepository
from src.models import MeterCreate


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest_asyncio.fixture
async def repo(test_db_pool: Pool) -> MeterRepository:
    return MeterRepository(test_db_pool)


@pytest_asyncio.fixture
async def three_meters(repo: MeterRepository):
    """Create root → child → grandchild hierarchy and return their IDs."""
    root = await repo.add_meter(MeterCreate(
        ip_address="10.0.1.1", name="Root", contracted_power_kw=100.0
    ))
    child = await repo.add_meter(MeterCreate(
        ip_address="10.0.1.2", name="Child", contracted_power_kw=50.0,
        parent_meter_id=root.id
    ))
    grandchild = await repo.add_meter(MeterCreate(
        ip_address="10.0.1.3", name="Grandchild", contracted_power_kw=25.0,
        parent_meter_id=child.id
    ))
    yield root, child, grandchild
    # Cleanup: delete in reverse order to avoid FK constraint errors
    await repo.delete_meter(grandchild.id)
    await repo.delete_meter(child.id)
    await repo.delete_meter(root.id)


# ---------------------------------------------------------------------------
# Repository: get_meter_tree
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_get_meter_tree_returns_flat_list(repo, three_meters):
    root, child, grandchild = three_meters
    tree = await repo.get_meter_tree()
    ids = {n.id for n in tree}
    assert root.id in ids
    assert child.id in ids
    assert grandchild.id in ids


@pytest.mark.asyncio
async def test_get_meter_tree_parent_refs_correct(repo, three_meters):
    root, child, grandchild = three_meters
    tree = await repo.get_meter_tree()
    by_id = {n.id: n for n in tree}

    assert by_id[root.id].parent_meter_id is None
    assert by_id[child.id].parent_meter_id == root.id
    assert by_id[grandchild.id].parent_meter_id == child.id


# ---------------------------------------------------------------------------
# Repository: add_meter persists parent_meter_id
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_add_meter_with_parent(repo, three_meters):
    root, child, _ = three_meters
    assert child.parent_meter_id == root.id


# ---------------------------------------------------------------------------
# Repository: update_meter parent_meter_id round-trip
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_update_meter_parent_persisted(repo, three_meters):
    root, child, grandchild = three_meters
    from src.models import MeterUpdate
    # Reassign grandchild directly to root
    updated = await repo.update_meter(grandchild.id, MeterUpdate(parent_meter_id=root.id))
    assert updated is not None
    assert updated.parent_meter_id == root.id
    # Restore
    await repo.update_meter(grandchild.id, MeterUpdate(parent_meter_id=child.id))


# ---------------------------------------------------------------------------
# Repository: cycle detection
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_update_meter_self_parent_rejected(repo, three_meters):
    root, _, _ = three_meters
    from src.models import MeterUpdate
    with pytest.raises(ValueError, match="own parent"):
        await repo.update_meter(root.id, MeterUpdate(parent_meter_id=root.id))


@pytest.mark.asyncio
async def test_update_meter_cycle_rejected(repo, three_meters):
    """Setting root's parent to its own grandchild would create a cycle."""
    root, _, grandchild = three_meters
    from src.models import MeterUpdate
    with pytest.raises(ValueError, match="[Cc]ycle"):
        await repo.update_meter(root.id, MeterUpdate(parent_meter_id=grandchild.id))


# ---------------------------------------------------------------------------
# Repository: get_topology_snapshot handles empty power_readings
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_topology_snapshot_empty_readings(repo, three_meters):
    events = await repo.get_topology_snapshot()
    root, child, grandchild = three_meters
    ids_with_data = {e.meter_id for e in events}
    # All three should appear even with no power readings
    assert root.id in ids_with_data
    assert child.id in ids_with_data
    assert grandchild.id in ids_with_data
    for e in events:
        if e.meter_id in {root.id, child.id, grandchild.id}:
            assert e.power_kw == 0.0
            assert e.current_hour_kwh == 0.0
            assert e.current_hour_pct == 0.0


# ---------------------------------------------------------------------------
# API: /topology/tree
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_topology_tree_requires_auth(api_client):
    resp = await api_client.get("/topology/tree")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_topology_tree_returns_hierarchy(api_client, three_meters):
    root, child, grandchild = three_meters

    # Login
    token_resp = await api_client.post(
        "/auth/login",
        data={"username": "admin", "password": "admin123"},
    )
    if token_resp.status_code != 200:
        pytest.skip("No test admin user available")
    token = token_resp.json()["access_token"]

    resp = await api_client.get(
        "/topology/tree",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    ids = {m["id"] for m in data}
    assert root.id in ids
    assert child.id in ids
    assert grandchild.id in ids
    by_id = {m["id"]: m for m in data}
    assert by_id[child.id]["parent_meter_id"] == root.id


# ---------------------------------------------------------------------------
# API: update_meter rejects cycle with 400
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_update_meter_cycle_returns_400(api_client, three_meters):
    root, _, grandchild = three_meters

    token_resp = await api_client.post(
        "/auth/login",
        data={"username": "admin", "password": "admin123"},
    )
    if token_resp.status_code != 200:
        pytest.skip("No test admin user available")
    token = token_resp.json()["access_token"]

    resp = await api_client.put(
        f"/meters/{root.id}",
        json={"parent_meter_id": grandchild.id},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 400
    assert "cycle" in resp.json()["detail"].lower() or "Cycle" in resp.json()["detail"]
