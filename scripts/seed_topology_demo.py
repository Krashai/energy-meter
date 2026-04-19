"""
Demo seed script: creates a realistic 3-level factory meter hierarchy
with simulated power readings so the topology view has something to show.

Usage:
    docker exec -it energy_monitor_app python /app/scripts/seed_topology_demo.py

The script is idempotent — it only inserts if the demo meters don't exist yet.
"""

import asyncio
import random
import sys
from datetime import datetime, timedelta, timezone

import asyncpg


# ──────────────────────────────────────────────────────────────────────────────
# Hierarchy definition
# ──────────────────────────────────────────────────────────────────────────────
# Each entry: (name, location, contracted_power_kw, parent_name_or_None, ip_suffix)
METERS = [
    # Level 0 – main transformer
    ("Transformator Główny", "Rozdzielnia główna", 500.0, None, "10.99.0.1"),

    # Level 1 – distribution boards
    ("RG-Hala Produkcyjna", "Hala Produkcyjna", 250.0, "Transformator Główny", "10.99.1.1"),
    ("RG-Biurowiec",         "Biurowiec",         80.0,  "Transformator Główny", "10.99.1.2"),
    ("RG-Magazyn",           "Magazyn",           60.0,  "Transformator Główny", "10.99.1.3"),

    # Level 2 – sub-meters in Hala Produkcyjna
    ("Linia Produkcyjna A",  "Hala – sekcja A",   80.0,  "RG-Hala Produkcyjna", "10.99.2.1"),
    ("Linia Produkcyjna B",  "Hala – sekcja B",   80.0,  "RG-Hala Produkcyjna", "10.99.2.2"),
    ("Sprężarkownia",        "Hala – media",      40.0,  "RG-Hala Produkcyjna", "10.99.2.3"),
    ("Wentylacja hali",      "Hala – HVAC",       30.0,  "RG-Hala Produkcyjna", "10.99.2.4"),

    # Level 2 – sub-meters in Biurowiec
    ("Piętro 1",             "Biurowiec – P1",    25.0,  "RG-Biurowiec",        "10.99.2.5"),
    ("Piętro 2",             "Biurowiec – P2",    25.0,  "RG-Biurowiec",        "10.99.2.6"),
    ("Klimatyzacja biuro",   "Biurowiec – HVAC",  20.0,  "RG-Biurowiec",        "10.99.2.7"),

    # Level 2 – sub-meters in Magazyn
    ("Regały automatyczne",  "Magazyn – AS/RS",   30.0,  "RG-Magazyn",          "10.99.2.8"),
    ("Oświetlenie magazyn",  "Magazyn – oświetl.",10.0,  "RG-Magazyn",          "10.99.2.9"),

    # Level 3 – machines under Linia A
    ("Prasa hydrauliczna",   "Hala A – stanowisko 1", 30.0, "Linia Produkcyjna A", "10.99.3.1"),
    ("Tokarka CNC-1",        "Hala A – stanowisko 2", 20.0, "Linia Produkcyjna A", "10.99.3.2"),
    ("Tokarka CNC-2",        "Hala A – stanowisko 3", 20.0, "Linia Produkcyjna A", "10.99.3.3"),
]


async def seed():
    import os

    db_dsn = (
        f"postgresql://{os.getenv('DATABASE_USER', 'energy')}:"
        f"{os.getenv('DATABASE_PASSWORD', 'energy_secret')}@"
        f"{os.getenv('DATABASE_HOST', 'timescaledb')}:"
        f"{os.getenv('DATABASE_PORT', '5432')}/"
        f"{os.getenv('DATABASE_NAME', 'energy_monitor')}"
    )

    conn = await asyncpg.connect(dsn=db_dsn)

    try:
        # Check if demo meters already exist
        existing = await conn.fetchval(
            "SELECT COUNT(*) FROM meters_config WHERE ip_address::text LIKE '10.99.%'"
        )
        if existing > 0:
            print(f"Demo meters already present ({existing} rows). Skipping insert.")
            return

        print("Inserting demo meters...")
        name_to_id: dict[str, int] = {}

        for name, location, power, parent_name, ip in METERS:
            parent_id = name_to_id.get(parent_name) if parent_name else None
            row = await conn.fetchrow(
                """
                INSERT INTO meters_config
                    (ip_address, name, location, contracted_power_kw, modbus_unit_id,
                     modbus_port, is_active, parent_meter_id)
                VALUES ($1, $2, $3, $4, 1, 502, TRUE, $5)
                RETURNING id
                """,
                ip, name, location, power, parent_id,
            )
            name_to_id[name] = row["id"]
            print(f"  + [{row['id']:2d}] {name}  (parent: {parent_name or 'root'})")

        # ──────────────────────────────────────────────────────────────────────
        # Seed simulated power_readings for the last 2 hours
        # Values are random but realistic for each meter's contracted power.
        # ──────────────────────────────────────────────────────────────────────
        print("\nInserting simulated power readings (last 2 hours, 10s intervals)...")
        now = datetime.now(timezone.utc)
        start = now - timedelta(hours=2)
        interval = timedelta(seconds=10)

        leaf_ids = [name_to_id[n] for n, *_, parent in METERS if parent is not None]
        contracted = {name_to_id[n]: p for n, _, p, *_ in METERS}

        readings = []
        t = start
        while t <= now:
            for mid in leaf_ids:
                pct = random.uniform(0.3, 0.85)
                base_kw = contracted[mid] * pct
                noise = random.gauss(0, base_kw * 0.04)
                kw = max(0.1, base_kw + noise)

                thd_v = round(random.uniform(1.5, 4.5), 2)
                thd_i = round(random.uniform(5.0, 18.0), 2)

                readings.append((
                    t, mid, round(kw, 3),
                    thd_v, thd_v + random.uniform(-0.3, 0.3), thd_v + random.uniform(-0.3, 0.3),
                    thd_i, thd_i + random.uniform(-1, 1), thd_i + random.uniform(-1, 1),
                ))
            t += interval

        await conn.executemany(
            """
            INSERT INTO power_readings
                (time, meter_id, active_power_kw,
                 thd_voltage_l1, thd_voltage_l2, thd_voltage_l3,
                 thd_current_l1, thd_current_l2, thd_current_l3)
            VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9)
            ON CONFLICT DO NOTHING
            """,
            readings,
        )
        print(f"  Inserted {len(readings)} readings for {len(leaf_ids)} leaf meters.")

        # Create admin user if none exists
        admin_exists = await conn.fetchval(
            "SELECT COUNT(*) FROM users WHERE username = 'admin'"
        )
        if not admin_exists:
            from passlib.context import CryptContext
            pwd_ctx = CryptContext(schemes=["bcrypt"])
            hashed = pwd_ctx.hash("admin123")
            await conn.execute(
                """
                INSERT INTO users (username, full_name, hashed_password, role, is_active)
                VALUES ('admin', 'Demo Admin', $1, 'admin', TRUE)
                """,
                hashed,
            )
            print("\nCreated admin user: admin / admin123")

        print("\nDone! Open http://localhost:5173 → Topografia to see the hierarchy.")

    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(seed())
