"""The README promises 5 demo meters with 7 days of history; the script made 24 hours."""

from datetime import timedelta

from ._scripts import run_script


async def test_demo_data_covers_seven_days_and_can_be_seeded_twice(test_db_pool):
    try:
        for _ in range(2):
            code, output = await run_script(test_db_pool, "scripts/seed_full_demo.py")
            assert code == 0, output
        rows = await test_db_pool.fetch(
            "SELECT meter_id, MAX(time) - MIN(time) AS span, COUNT(*) AS n "
            "FROM measurements GROUP BY 1")
        assert len(rows) == 5
        assert {r["span"] for r in rows} == {timedelta(days=7)}
        assert {r["n"] for r in rows} == {7 * 96 + 1}
    finally:
        await test_db_pool.execute("DELETE FROM meters_config WHERE ip_address << '10.0.0.0/24'")
