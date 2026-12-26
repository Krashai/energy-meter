"""docker-compose.yml opened the database, the API and Grafana to the whole network and fell
back to passwords published in the repository."""

import re
from pathlib import Path

COMPOSE = (Path(__file__).resolve().parents[2] / "docker-compose.yml").read_text()


def test_only_the_frontend_is_open_to_the_network():
    ports = re.findall(r'^\s+- "(\S+:\d+)"', COMPOSE, re.M)
    assert [p for p in ports if not p.startswith(("127.0.0.1:", "${GRAFANA_BIND:-127.0.0.1}:"))] == ["5173:80"]


def test_passwords_have_no_default():
    passwords = re.findall(r"\$\{(\w*PASSWORD)(.*?)\}", COMPOSE)
    assert {name for name, _ in passwords} == {
        "DATABASE_PASSWORD", "GRAFANA_PASSWORD", "GRAFANA_DB_PASSWORD"}
    assert all(rest.startswith(":?") for _, rest in passwords)
