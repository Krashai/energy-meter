import asyncio
import struct
from pymodbus.client import AsyncModbusTcpClient

async def diagnose():
    ip = "10.10.0.156"
    port = 502
    unit_ids = [1, 126, 255]
    test_registers = [0, 1, 32, 33, 64]

    print(f"--- Diagnoza PAC3200 na {ip}:{port} ---")
    client = AsyncModbusTcpClient(ip, port=port, timeout=2)
    
    if not await client.connect():
        print("BŁĄD: Nie można połączyć się z " + ip)
        return

    for uid in unit_ids:
        print("\nTestowanie Unit ID: " + str(uid))
        for reg in test_registers:
            try:
                result = await client.read_holding_registers(reg, 2, slave=uid)
                if result.isError():
                    print("  Reg " + str(reg) + ": BŁĄD Modbus: " + str(result))
                else:
                    raw = result.registers
                    packed = struct.pack('>HH', raw[0], raw[1])
                    val = struct.unpack('>f', packed)[0]
                    print("  Reg " + str(reg) + ": SUKCES | Raw: " + str(raw) + " | Val: " + str(val))
            except Exception as e:
                print("  Reg " + str(reg) + ": Wyjątek: " + str(e))

    client.close()

if __name__ == "__main__":
    asyncio.run(diagnose())