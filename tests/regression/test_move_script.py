"""przenies.sh replaces the database of this machine and stops the old one, so an incomplete
copy must change nothing here and must leave the old machine collecting data."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]

# Both stand-ins log their calls; ssh answers as the old machine
DOCKER = r"""#!/bin/bash
echo "$*" >> "$STATE/new"
case "$*" in
  "ps "*) echo energy_timescaledb ;;
  "exec -i "*) grep -q "FROM measurements" && cat "$STATE/rows" ;;
esac
exit 0
"""
SSH = r"""#!/bin/bash
echo "$*" >> "$STATE/old"
case "$*" in
  *machine-id*) cat "$STATE/machine_id" ;;
  *psql*) cat > /dev/null; cat "$STATE/dump" ;;
esac
exit 0
"""


@pytest.fixture
def machine(tmp_path):
    for name, body in (("docker", DOCKER), ("ssh", SSH)):
        (tmp_path / name).write_text(body)
        (tmp_path / name).chmod(0o755)
    shutil.copy(ROOT / "przenies.sh", tmp_path)
    (tmp_path / "rows").write_text("0\n")
    (tmp_path / "machine_id").write_text("old machine\nok\n")
    (tmp_path / "dump").write_text("half of the data")
    return tmp_path


def run(machine: Path, *args: str, answer: str = "") -> subprocess.CompletedProcess:
    return subprocess.run([str(machine / "przenies.sh"), *args], input=answer, capture_output=True,
                          text=True, timeout=30,
                          env={"PATH": f"{machine}:{os.environ['PATH']}", "STATE": str(machine)})


def test_incomplete_copy_leaves_both_machines_as_they_were(machine):
    result = run(machine, "przelacz", "pi@old")
    assert result.returncode != 0
    old = (machine / "old").read_text()
    assert old.index("docker stop energy_monitor_app") < old.index("docker start energy_monitor_app")
    assert "energy_monitor_new" not in (machine / "new").read_text()


def test_trial_never_stops_the_old_machine(machine):
    assert run(machine, "proba", "pi@old").returncode != 0
    assert "docker stop" not in (machine / "old").read_text()


def test_existing_measurements_are_replaced_only_after_a_yes(machine):
    (machine / "rows").write_text("1000\n")
    assert run(machine, "przelacz", "pi@old", answer="n\n").returncode != 0
    assert "docker stop" not in (machine / "old").read_text()


def test_the_machine_is_not_copied_onto_itself(machine):
    (machine / "machine_id").write_text(Path("/etc/machine-id").read_text().strip() + "\nok\n")
    result = run(machine, "przelacz", "pi@old")
    assert result.returncode != 0
    assert "to samo urządzenie" in result.stderr


def test_the_application_starts_without_building(machine):
    """In the production network there may be no internet, and a build needs it."""
    shutil.copy(ROOT / "update.sh", machine)
    (machine / ".env").write_text("")
    result = subprocess.run([str(machine / "update.sh"), "--after-pull"], capture_output=True, text=True,
                            timeout=30, stdin=subprocess.DEVNULL,
                            env={"PATH": f"{machine}:{os.environ['PATH']}", "STATE": str(machine),
                                 "UPDATE_UP_OPTION": "--no-build", "DATABASE_PASSWORD": "x"})
    calls = (machine / "new").read_text()
    assert "compose up -d --no-build" in calls, result.stderr
    assert "--build" not in calls
    assert "UPDATE_UP_OPTION=--no-build bash ./update.sh --after-pull" in (machine / "przenies.sh").read_text()
