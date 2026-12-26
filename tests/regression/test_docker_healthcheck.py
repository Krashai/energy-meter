"""The container was reported healthy with the database down: the check printed the result
and always exited with 0."""

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

from src.config import settings

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize("reachable", [True, False])
def test_healthcheck_exit_code_follows_the_database(reachable):
    code = re.search(r'HEALTHCHECK.*?CMD python -c "(.*?)"', (ROOT / "Dockerfile").read_text(), re.S)[1]
    env = {**os.environ, "DATABASE_HOST": settings.database.host, "DATABASE_NAME": "postgres",
           "DATABASE_PORT": str(settings.database.port) if reachable else "1",
           "DATABASE_USER": settings.database.user, "DATABASE_PASSWORD": settings.database.password}
    result = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True)
    assert (result.returncode == 0) is reachable
