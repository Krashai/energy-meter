"""update.sh went on without a backup when the database was stopped, and stopped without
help when .env lacked a password that docker-compose.yml requires."""

import os
import pty
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]

# Stands in for docker; state/ holds what the pretend machine looks like, calls are logged.
FAKE_DOCKER = r"""#!/bin/bash
cd "$(dirname "$0")/../state" || exit 1
echo "$*" >> calls
case "$*" in
  "ps -aq"*) [ -f container ] && echo id ;;
  "ps "*) [ -f running ] && echo energy_timescaledb ;;
  "start "*) [ -f broken ] && exit 1; touch running ;;
  "volume ls"*project=*) [ -f own_volume ] && echo energy-meter_timescale_data ;;
  "volume ls"*) [ -f volume ] && echo energy-meter_timescale_data ;;
  "compose config"*) echo "name: energy-meter" ;;
  "inspect "*) echo "POSTGRES_PASSWORD=$(cat password)" ;;
  *"hostname -i"*) [ "$PGPASSWORD" = "$(cat password)" ] || exit 2 ;;
  *pg_dump*) cat dump ;;
  *pg_database_size*) cat size_kb ;;
  *"FROM measurements"*) grep -q "up -d --build" calls && cat after || echo 1000 ;;
  *"SELECT count"*|*"SELECT COUNT"*) echo 3 ;;
esac
exit 0
"""
FULL_ENV = "DATABASE_PASSWORD=now\nGRAFANA_PASSWORD=g\nGRAFANA_DB_PASSWORD=r\n"


class Machine:
    def __init__(self, path: Path):
        self.app, self.state, fake_bin = path / "app", path / "state", path / "bin"
        for directory in (self.app, self.state, fake_bin):
            directory.mkdir()
        shutil.copy(ROOT / "update.sh", self.app)
        shutil.copy(ROOT / "docker-compose.yml", self.app)
        for name, body in (("docker", FAKE_DOCKER),
                           ("git", f"#!/bin/bash\necho git >> {self.state}/calls\n")):
            (fake_bin / name).write_text(body)
            (fake_bin / name).chmod(0o755)
        self.set(running="", container="", volume="", own_volume="", password="now",
                 dump="data\n--\n-- PostgreSQL database dump complete\n--\n\n\\unrestrict x\n\n",
                 size_kb="1", after="1000")
        self.env = {"PATH": f"{fake_bin}:{os.environ['PATH']}"}
        (self.app / ".env").write_text(FULL_ENV)

    def set(self, **files: str | None) -> None:
        for name, content in files.items():
            if content is None:
                (self.state / name).unlink()
            else:
                (self.state / name).write_text(content)

    def update(self, answers: str | None = None) -> subprocess.CompletedProcess:
        """Run update.sh, in a terminal when `answers` are given."""
        stdin, terminal = subprocess.DEVNULL, None
        if answers is not None:
            terminal, stdin = pty.openpty()
            os.write(terminal, answers.encode())
        try:
            return subprocess.run([str(self.app / "update.sh")], env=self.env, stdin=stdin,
                                  capture_output=True, text=True, timeout=30)
        finally:
            if terminal is not None:
                os.close(stdin)
                os.close(terminal)

    def called(self, text: str) -> bool:
        return text in (self.state / "calls").read_text()

    def saved(self) -> dict[str, str]:
        lines = (self.app / ".env").read_text().splitlines()
        return {k: v.strip("'") for k, v in (line.split("=", 1) for line in lines)}


@pytest.fixture
def machine(tmp_path):
    return Machine(tmp_path)


def test_complete_update_keeps_a_backup_and_compares(machine):
    result = machine.update()
    assert result.returncode == 0, result.stderr
    assert "1000 -> 1000" in result.stdout
    assert len(list((machine.app / "backups").glob("*.sql"))) == 1


@pytest.mark.parametrize("state", [
    {"dump": "data, then the connection broke\n"},
    {"size_kb": "999999999999"},                    # larger than the free space
    {"running": None, "broken": ""},                # stopped and does not start
    {"running": None, "container": None, "own_volume": None},  # started from another directory
])
def test_no_backup_means_no_update(machine, state):
    machine.set(**state)
    assert machine.update().returncode != 0
    assert not machine.called("git")
    assert not machine.called("--build")
    assert not list(machine.app.glob("backups/*"))


def test_stopped_database_is_started_for_the_backup(machine):
    machine.set(running=None)
    assert machine.update().returncode == 0
    assert list((machine.app / "backups").glob("*.sql"))


def test_new_installation_needs_no_backup(machine):
    machine.set(running=None, container=None, volume=None, own_volume=None)
    assert machine.update().returncode == 0
    assert machine.called("--build")


def test_lost_measurements_are_reported(machine):
    machine.set(after="999")
    result = machine.update()
    assert result.returncode != 0
    assert "1000 -> 999" in result.stderr


def test_missing_settings_are_named_without_a_terminal(machine):
    (machine.app / ".env").write_text("DATABASE_USER=energy\n")
    result = machine.update()
    assert result.returncode != 0
    assert "GRAFANA_DB_PASSWORD GRAFANA_PASSWORD" in result.stderr
    assert not machine.called("--build")
    assert machine.saved()["DATABASE_PASSWORD"] == "now"  # found in the running installation


def test_missing_settings_are_asked_for_in_a_terminal(machine):
    (machine.app / ".env").write_text("SMTP_FROM='a <b@c>'")  # no newline at the end
    result = machine.update(answers="pa$s #1\nt\n")
    assert result.returncode == 0, result.stderr
    saved = machine.saved()
    assert saved["SMTP_FROM"] == "a <b@c>"
    assert saved["DATABASE_PASSWORD"] == "now"
    assert saved["GRAFANA_PASSWORD"] == "pa$s #1"
    assert saved["GRAFANA_BIND"] == "0.0.0.0"
    assert len(saved["GRAFANA_DB_PASSWORD"]) == len(saved["AUTH_SECRET_KEY"]) == 48

    assert machine.update(answers="").returncode == 0  # the second time there is nothing to ask
    assert machine.saved() == saved


def test_wrong_database_password_stops_before_the_rebuild(machine):
    machine.set(password="other")
    result = machine.update()
    assert result.returncode != 0
    assert "DATABASE_PASSWORD" in result.stderr
    assert not machine.called("--build")
