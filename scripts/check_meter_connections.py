"""
Can the meters be read by two machines at the same time?

Reads lines "ip|port|unit id|name" from standard input, holds one connection to each meter
and reads it through a second one. Nothing is written to the meters.
"""

import asyncio
import sys

from pymodbus.client import AsyncModbusTcpClient

ATTEMPTS = 3  # the other machine may be using a connection just now


async def reads(client: AsyncModbusTcpClient, unit: int) -> bool:
    try:
        return not (await client.read_holding_registers(65, 2, slave=unit)).isError()
    except Exception:
        return False


async def connections(ip: str, port: int, unit: int) -> int:
    """How many of two simultaneous connections answer."""
    clients = [AsyncModbusTcpClient(ip, port=port, timeout=2, retries=0) for _ in range(2)]
    working = 0
    try:
        for client in clients:
            if await client.connect() and await reads(client, unit):
                working += 1
        # The second one must not have pushed out the first
        if working == 2 and not await reads(clients[0], unit):
            working = 1
        return working
    finally:
        for client in clients:
            client.close()


async def main() -> None:
    results = []
    for line in sys.stdin.read().splitlines():
        ip, port, unit, name = line.split("|", 3)
        best = 0
        for _ in range(ATTEMPTS):
            best = max(best, await connections(ip, int(port), int(unit)))
            if best == 2:
                break
            await asyncio.sleep(2)
        results.append(best)
        print(f"  {name} ({ip}): " + ("nie odpowiada", "tylko jedno połączenie", "dwa połączenia naraz")[best])
    if results and min(results) == 2:
        print("Wszystkie liczniki przyjmują odczyt z dwóch urządzeń naraz.")
    else:
        print("Nie wszystkie liczniki przyjmują odczyt z dwóch urządzeń naraz.")


asyncio.run(main())
