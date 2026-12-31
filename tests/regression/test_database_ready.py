"""On a slow SD card update.sh failed on a new installation with 'relation "meters_config" does
not exist'. While the image creates an empty database it runs a temporary server, reachable only
through the socket, and pg_isready without a host reported that one as ready."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize("name", ["docker-compose.yml", "update.sh"])
def test_database_is_ready_only_when_it_accepts_network_connections(name):
    checks = re.findall(r"pg_isready .*", (ROOT / name).read_text())
    assert checks and all("-h 127.0.0.1" in check for check in checks)
