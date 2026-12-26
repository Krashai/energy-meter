"""Run a file from scripts/ the way the README does, against the test database."""

import asyncio
import os
import sys
from pathlib import Path

from src.config import settings

ROOT = Path(__file__).resolve().parents[2]


async def run_script(pool, *args: str) -> tuple[int, str]:
    env = {
        **os.environ,
        "DATABASE_NAME": await pool.fetchval("SELECT current_database()"),
        "DATABASE_HOST": settings.database.host,
        "DATABASE_PORT": str(settings.database.port),
        "DATABASE_USER": settings.database.user,
        "DATABASE_PASSWORD": settings.database.password,
        "PYTHONIOENCODING": "utf-8",
    }
    env.pop("PYTHONPATH", None)
    process = await asyncio.create_subprocess_exec(
        sys.executable, *args, cwd=ROOT, env=env,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
    output, _ = await process.communicate()
    return process.returncode, output.decode()
