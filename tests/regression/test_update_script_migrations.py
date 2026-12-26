"""update.sh recorded a failed migration as applied and reported success, so the
broken schema change would never be retried."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from src.config import settings

ROOT = Path(__file__).resolve().parents[2]

# Stand-ins for `docker` and `git`: psql runs against the test database, the rest is a no-op.
FAKE_DOCKER = """#!/bin/bash
if [ "$1" = exec ]; then
  shift; [ "$1" = -i ] && shift; shift   # container name
  [ "$1" = pg_isready ] && exit 0
  exec "$@"
fi
exit 0
"""


@pytest.mark.skipif(shutil.which("psql") is None, reason="psql client is not installed")
async def test_failed_migration_stops_the_update_and_is_not_recorded(test_db_pool, tmp_path):
    db_name = await test_db_pool.fetchval("SELECT current_database()")
    shutil.copy(ROOT / "update.sh", tmp_path)
    migrations = tmp_path / "db" / "migrations"
    migrations.mkdir(parents=True)
    (migrations / "001_good.sql").write_text("CREATE TABLE mig_good (id INT);")
    bad = migrations / "002_bad.sql"
    bad.write_text("CREATE TABLE mig_half (id INT);\nALTER TABLE no_such_table ADD COLUMN x INT;")
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    for name, body in (("docker", FAKE_DOCKER), ("git", "#!/bin/bash\nexit 0\n")):
        (fake_bin / name).write_text(body)
        (fake_bin / name).chmod(0o755)
    env = {**os.environ, "PATH": f"{fake_bin}:{os.environ['PATH']}",
           "PGHOST": settings.database.host, "PGPORT": str(settings.database.port),
           "PGPASSWORD": settings.database.password,
           "DATABASE_USER": settings.database.user, "DATABASE_NAME": db_name}

    def update() -> int:
        return subprocess.run([str(tmp_path / "update.sh")], env=env, capture_output=True).returncode

    async def applied() -> list[str]:
        rows = await test_db_pool.fetch("SELECT filename FROM schema_migrations ORDER BY 1")
        return [r["filename"] for r in rows]

    try:
        assert update() != 0
        assert await applied() == ["001_good.sql"]
        assert await test_db_pool.fetchval("SELECT to_regclass('mig_half')") is None

        bad.write_text("CREATE TABLE mig_half (id INT);")  # corrected and run again
        assert update() == 0
        assert await applied() == ["001_good.sql", "002_bad.sql"]
    finally:
        await test_db_pool.execute("DROP TABLE IF EXISTS mig_good, mig_half, schema_migrations")
