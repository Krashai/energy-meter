"""End-to-end check of the README features on the stack started by verify.sh.

Standard library only. Talks to the application the way a user does: through nginx.
"""

import json
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

WEB = "http://127.0.0.1:15173"
GRAFANA = "http://127.0.0.1:13000"
APP, DB = "energy_verify_app", "energy_verify_timescaledb"
token = None
failures = 0


def check(name: str, ok: bool, detail: object = "") -> None:
    global failures
    failures += not ok
    print(f"  {'ok  ' if ok else 'FAIL'}  {name}" + (f"  [{detail}]" if detail != "" else ""))


def http(method: str, url: str, body=None, form=None):
    """Return (status, bytes, final URL)."""
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    data = None
    if form is not None:
        data = urllib.parse.urlencode(form).encode()
    elif body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data, headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=30) as r:
            return r.status, r.read(), r.url
    except urllib.error.HTTPError as e:
        return e.code, e.read(), url
    except OSError as e:
        return 0, str(e).encode(), url


def api(method: str, path: str, body=None, form=None):
    status, raw, _ = http(method, f"{WEB}/energy{path}", body, form)
    try:
        return status, json.loads(raw)
    except ValueError:
        return status, raw


def docker(*args: str, stdin: bytes | None = None) -> tuple[int, str]:
    p = subprocess.run(["docker", *args], input=stdin, capture_output=True)
    return p.returncode, (p.stdout + p.stderr).decode(errors="replace").strip()


def sql(query: str) -> str:
    return docker("exec", DB, "psql", "-U", "energy", "-d", "energy_monitor", "-Atc", query)[1]


def wait_for(condition, seconds: int = 60) -> bool:
    deadline = time.time() + seconds
    while time.time() < deadline:
        if condition():
            return True
        time.sleep(1)
    return False


def login(password: str = "admin123") -> int:
    global token
    token = None
    status, body = api("POST", "/auth/login", form={"username": "admin", "password": password})
    if status == 200:
        token = body["access_token"]
    return status


def meter_ip(name: str) -> str:
    out = docker("inspect", f"energy_verify_meter_{name}")[1]
    return next(iter(json.loads(out)[0]["NetworkSettings"]["Networks"].values()))["IPAddress"]


print("Addresses from the README")
for path in ("/", "/energy", "/energy/", "/energy/logs", "/energy/export", "/energy/standstill",
             "/energy/topology", "/energy/power-guard"):
    status, page, final = http("GET", WEB + path)
    check(f"GET {path} shows the application", status == 200 and b'id="root"' in page, final)
page = http("GET", WEB + "/energy/")[1].decode()
script = WEB + page.split('<script type="module" crossorigin src="')[1].split('"')[0]
with urllib.request.urlopen(urllib.request.Request(script, headers={"Accept-Encoding": "gzip"})) as r:
    check("JavaScript is sent compressed", r.headers["Content-Encoding"] == "gzip")
check("API documentation", docker("exec", APP, "python", "-c",
      "import urllib.request as u; print(u.urlopen('http://127.0.0.1:8000/docs').status)")[1] == "200")

print("Login")
check("wrong password rejected", login("wrong") == 401)
check("no token rejected", api("GET", "/meters")[0] == 401)
check("default admin logs in", login() == 200)

print("Empty system")
check("no meters", api("GET", "/meters") == (200, []))
period = {"date_from": (datetime.now(timezone.utc) - timedelta(days=2)).isoformat(),
          "date_to": datetime.now(timezone.utc).isoformat()}
check("report export without data is a 404",
      api("POST", "/reports/export", {**period, "meter_ids": [1]})[0] == 404)

print("Meters over Modbus")
ids = {}
for name in ("ok", "overload", "hung"):
    ip = meter_ip(name)
    status, result = api("POST", "/meters/test", {"ip_address": ip})
    check(f"connection test: {name}",
          status == 200 and result["status"] == ("error" if name == "hung" else "success"),
          result.get("reading", ""))
    status, meter = api("POST", "/meters", {
        "name": name, "ip_address": ip, "contracted_power_kw": 100, "location": "Hala A"})
    check(f"add meter: {name}", status == 201)
    ids[name] = meter["id"]
check("adding the same IP again rejected", api("POST", "/meters", {
    "name": "again", "ip_address": meter_ip("ok"), "contracted_power_kw": 1})[0] == 400)


def meters() -> dict:
    return {m["name"]: m for m in api("GET", "/meters")[1]}


check("Online and Offline are told apart", wait_for(
    lambda: meters()["ok"]["last_seen"] and meters()["hung"]["last_error"]))
check("full electrical profile stored", sql(
    "SELECT active_power_kw, voltage_l1_n, frequency_hz, thd_current_l1::numeric(4,1) "
    f"FROM power_readings WHERE meter_id={ids['ok']} LIMIT 1") == "50|230|50|5.0")
check("overload raises one CRITICAL alert", wait_for(lambda: sql(
    f"SELECT string_agg(alert_type, ',') FROM power_guard_alerts WHERE meter_id={ids['overload']}"
) == "CRITICAL"))
live = api("GET", f"/power-guard/live?meter_id={ids['overload']}")[1]
check("Power Guard screen shows the same alarm", live["level"] == "CRITICAL", live["forecast_kw"])
time.sleep(25)
gaps = sql("SELECT ROUND(MAX(EXTRACT(EPOCH FROM g))) FROM (SELECT time - LAG(time) OVER "
           f"(ORDER BY time) AS g FROM power_readings WHERE meter_id={ids['ok']}) s")
check("a hung meter does not slow down the others (10 s cycle)",
      gaps.isdigit() and int(gaps) <= 11, f"longest gap {gaps} s")
status, renamed = api("PUT", f"/meters/{ids['ok']}", {"name": "ok-renamed"})
check("renaming keeps history", status == 200 and int(sql(
    f"SELECT COUNT(*) FROM power_readings WHERE meter_id={ids['ok']}")) > 0)

print("EnergyGuard")
check("harmonics alarm for the distorted meter only", wait_for(lambda: "harmonic_alarmed" in (
    live := docker("exec", APP, "python", "-c", f"""
import json, urllib.request as u
r = u.Request('http://127.0.0.1:8000/topology/live', headers={{'Authorization': 'Bearer {token}'}})
for line in u.urlopen(r, timeout=20):
    if line.startswith(b'data: '):
        print('harmonic_alarmed', [m['meter_id'] for m in json.loads(line[6:]) if m['harmonic_alarmed']])
        break
""")[1]) and live == f"harmonic_alarmed [{ids['overload']}]", 45))

print("Archiving, event log")
archive = """
import asyncio, sys
from datetime import datetime, timezone
from src.database.connection import get_pool
from src.database.repository import *
from src.loops.archiver import process_meter_archive
from src.notifications.dispatcher import NotificationDispatcher
async def main():
    pool = await get_pool()
    meter = await MeterRepository(pool).get_meter_by_id(int(sys.argv[1]))
    print('archived', await process_meter_archive(meter, datetime.now(timezone.utc),
        MeasurementRepository(pool), EventRepository(pool), NotificationDispatcher(pool)))
asyncio.run(main())
"""


def archive_now() -> str:  # one cycle of the 15-minute loop, without waiting for the quarter
    output = docker("exec", APP, "python", "-c", archive, str(ids["ok"]))[1]
    return next((line for line in output.splitlines() if line.startswith("archived ")), output)


to_quarter = 900 - time.time() % 900
if to_quarter < 60:  # the real loop must not archive in the middle of this section
    time.sleep(to_quarter + 5)
check("energy counters archived", archive_now() == "archived True" and float(sql(
    f"SELECT active_energy_import_kwh FROM measurements WHERE meter_id={ids['ok']} "
    "ORDER BY time DESC LIMIT 1")) >= 1000)
docker("stop", "-t", "1", "energy_verify_meter_ok")
check("reading fails while the meter is off", archive_now() == "archived False")
archive_now()  # a repeated failure must not add a second event
docker("start", "energy_verify_meter_ok")
api("PUT", f"/meters/{ids['ok']}", {"ip_address": meter_ip("ok")})
check("reading works again", archive_now() == "archived True")
events = [e for e in api("GET", "/events")[1] if e["source_id"] == ids["ok"]]
check("one loss and one recovery with duration logged",
      [e["event_type"] for e in events] == ["COMM_RESTORED", "COMM_LOST"]
      and events[0]["duration_sec"] is not None)

print("Demo data, groups, reports")
for attempt in ("first", "repeated"):
    check(f"demo seed ({attempt})", docker(
        "exec", APP, "python", "scripts/seed_full_demo.py")[0] == 0)
demo = [m["id"] for m in api("GET", "/meters")[1] if m["ip_address"].startswith("10.0.0.")]
check("5 demo meters", len(demo) == 5)
check("create group", api("POST", "/groups", {"name": "Hala A", "meter_ids": demo})[0] == 201)
check("same group again rejected",
      api("POST", "/groups", {"name": "Hala A", "meter_ids": demo})[0] == 400)
status, standstill = api("GET", "/reports/standstill")
check("standstill report", status == 200 and len(standstill["history"]) == 13, status)
totals = {}
for granularity in ("15m", "1h", "1d"):
    status, report = api("POST", "/reports/generate", {
        **period, "meter_ids": demo, "granularity": granularity, "rate_pln_per_kwh": 0.85})
    totals[granularity] = report.get("total_energy_kwh")
check("same total at every granularity", totals["15m"] and len(set(totals.values())) == 1, totals)
status, raw, _ = http("POST", f"{WEB}/energy/reports/export", {
    **period, "meter_ids": demo, "granularity": "1d"})
check("CSV: BOM and ';'", status == 200 and raw.startswith(b"\xef\xbb\xbf")
      and f"(kWh):;{totals['1d']:.2f}".replace(".", ",") in raw.decode("utf-8-sig"))
check("price setting", api("PUT", "/settings", {"energy_price_kwh": 1.23})[0] == 204
      and api("GET", "/settings")[1]["energy_price_kwh"] == 1.23)

print("Interruptions")
docker("kill", APP)
docker("start", APP)
check("app returns after SIGKILL with its data",
      wait_for(lambda: login() == 200) and len(meters()) == 8)
docker("restart", "-t", "5", DB)
check("app reconnects after a database restart",
      wait_for(lambda: login() == 200) and len(meters()) == 8)
before = sql("SELECT COUNT(*) FROM power_readings")
check("monitoring resumes", wait_for(
    lambda: int(sql("SELECT COUNT(*) FROM power_readings")) > int(before), 45))

print("Grafana")
opener = urllib.request.build_opener(urllib.request.HTTPBasicAuthHandler(
    urllib.request.HTTPPasswordMgrWithDefaultRealm()))
opener.addheaders = [("Authorization", "Basic YWRtaW46YWRtaW4=")]  # admin:admin


def grafana(path: str) -> dict:
    try:
        return json.loads(opener.open(GRAFANA + path, timeout=10).read())
    except OSError:
        return {}


check("data source reaches the database", wait_for(
    lambda: grafana("/api/datasources/uid/energy_v12_fixed/health").get("status") == "OK"))
check("dashboard provisioned", wait_for(
    lambda: "dashboard" in grafana("/api/dashboards/uid/meter-tech-analysis")))



def grafana_sql(query: str) -> bool:
    """Run SQL the way any Grafana user can, whatever the dashboards contain."""
    body = json.dumps({"queries": [{"refId": "A", "datasource": {"uid": "energy_v12_fixed"},
                                    "rawSql": query, "format": "table"}]}).encode()
    request = urllib.request.Request(GRAFANA + "/api/ds/query", body,
                                     {"Content-Type": "application/json"})
    try:
        result = json.loads(opener.open(request, timeout=10).read())["results"]["A"]
        return "error" not in result
    except urllib.error.HTTPError:
        return False


check("Grafana reads the measurements", grafana_sql("SELECT COUNT(*) FROM power_readings"))
check("Grafana cannot write or read user accounts", not any(map(grafana_sql, (
    "CREATE TABLE hacked (id INT)", "DELETE FROM meters_config", "SELECT * FROM users"))))

print("Password change, backup and restore (README procedures)")
change = ("exec", APP, "python", "scripts/change_password.py", "admin")
check("password changed", docker(*change, "nowe_haslo")[0] == 0
      and login() == 401 and login("nowe_haslo") == 200)
docker(*change, "admin123")
login()
dump = subprocess.run(["docker", "exec", DB, "pg_dump", "-U", "energy", "energy_monitor"],
                      capture_output=True).stdout
count = "SELECT (SELECT COUNT(*) FROM meters_config), (SELECT COUNT(*) FROM measurements)"
docker("stop", APP)
expected = sql(count)
sql("DELETE FROM meters_config")
psql = ("exec", "-i", DB, "psql", "-v", "ON_ERROR_STOP=1", "-U", "energy", "-d")
steps = [
    docker(*psql, "postgres", "-c", "DROP DATABASE energy_monitor WITH (FORCE)",
           "-c", "CREATE DATABASE energy_monitor"),
    docker(*psql, "energy_monitor", "-c", "CREATE EXTENSION IF NOT EXISTS timescaledb",
           "-c", "SELECT timescaledb_pre_restore()"),
    docker(*psql, "energy_monitor", "-q", stdin=dump),
    docker(*psql, "energy_monitor", "-c", "SELECT timescaledb_post_restore()"),
]
errors = [out[-300:] for code, out in steps if code]
check("backup restores the deleted data", not errors and sql(count) == expected, errors or expected)
docker("start", APP)
check("app works on the restored database", wait_for(lambda: login() == 200))
status, _ = api("DELETE", f"/meters/{ids['hung']}")
check("delete meter, repeated delete is a 404",
      status == 204 and api("DELETE", f"/meters/{ids['hung']}")[0] == 404)

print(f"\n{failures} failed" if failures else "\nall checks passed")
sys.exit(bool(failures))
