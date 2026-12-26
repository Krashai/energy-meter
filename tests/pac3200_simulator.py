"""
Minimal Siemens PAC3200 simulator (Modbus TCP, function 0x03) for tests.

It is a hand-written server rather than pymodbus' own, so that it can also
misbehave on purpose: hang, drop the connection halfway through a response, or
answer with a Modbus exception.

Standalone usage (e.g. as a container in the verification stack):
    python tests/pac3200_simulator.py --port 502 --power-w 50000
"""

import argparse
import asyncio
import struct

# Register addresses are the ones used by src/modbus/pac3200_registers.py, but
# written out here on purpose: a typo there must make the tests fail.
FLOAT32_DEFAULTS = {
    1: 230.0, 3: 231.0, 5: 229.0,        # U L-N
    7: 400.0, 9: 401.0, 11: 399.0,       # U L-L
    13: 70.0, 15: 72.0, 17: 74.0,        # I
    43: 2.0, 45: 2.1, 47: 2.2,           # THD U
    49: 5.0, 51: 5.1, 53: 5.2,           # THD I
    55: 50.0,                            # Hz
    57: 400.0, 59: 230.0, 61: 72.0,      # averages
    65: 50_000.0,                        # total active power [W]
    69: 0.95,                            # total PF
}
FLOAT64_DEFAULTS = {801: 1_000_000.0, 817: 200_000.0, 825: 10_000.0}  # Wh / varh


class PAC3200Simulator:
    """mode: "ok", "exception" (Modbus error), "truncate" (cut mid-response), "hang"."""

    def __init__(self) -> None:
        self.float32 = dict(FLOAT32_DEFAULTS)
        self.float64 = dict(FLOAT64_DEFAULTS)
        self.mode = "ok"
        self.requests = 0
        self.port = 0
        self._server: asyncio.Server | None = None
        self._writers: set[asyncio.StreamWriter] = set()

    async def start(self, host: str = "127.0.0.1", port: int = 0) -> None:
        self._server = await asyncio.start_server(self._handle, host, port)
        self.port = self._server.sockets[0].getsockname()[1]

    async def stop(self) -> None:
        if self._server is None:
            return
        self._server.close()
        for writer in list(self._writers):
            writer.close()
        await self._server.wait_closed()
        self._server = None

    def _registers(self, address: int, count: int) -> list[int]:
        memory: dict[int, int] = {}
        for start, value in self.float32.items():
            memory.update(enumerate(struct.unpack(">HH", struct.pack(">f", value)), start))
        for start, value in self.float64.items():
            memory.update(enumerate(struct.unpack(">HHHH", struct.pack(">d", value)), start))
        return [memory.get(a, 0) for a in range(address, address + count)]

    async def _handle(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        self._writers.add(writer)
        try:
            while True:
                header = await reader.readexactly(7)
                tid, _, length, unit = struct.unpack(">HHHB", header)
                pdu = await reader.readexactly(length - 1)
                self.requests += 1
                function, address, count = struct.unpack(">BHH", pdu[:5])
                if self.mode == "hang":
                    continue
                if self.mode == "exception" or function != 3:
                    body = struct.pack(">BB", function | 0x80, 2)
                else:
                    regs = self._registers(address, count)
                    body = struct.pack(f">BB{count}H", function, count * 2, *regs)
                frame = struct.pack(">HHHB", tid, 0, len(body) + 1, unit) + body
                if self.mode == "truncate":
                    writer.write(frame[: len(frame) // 2])
                    await writer.drain()
                    return
                writer.write(frame)
                await writer.drain()
        except (asyncio.IncompleteReadError, ConnectionError):
            pass
        finally:
            self._writers.discard(writer)
            writer.close()


async def _main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=502)
    parser.add_argument("--power-w", type=float, default=50_000.0)
    parser.add_argument("--thd-u", type=float, default=2.0)
    parser.add_argument("--mode", default="ok", choices=["ok", "exception", "truncate", "hang"])
    args = parser.parse_args()

    sim = PAC3200Simulator()
    sim.mode = args.mode
    sim.float32[65] = args.power_w
    sim.float32.update({43: args.thd_u, 45: args.thd_u, 47: args.thd_u})
    await sim.start(args.host, args.port)
    print(f"PAC3200 simulator on {args.host}:{sim.port}", flush=True)
    while True:  # energy counter grows with the simulated power
        await asyncio.sleep(1)
        sim.float64[801] += max(0.0, args.power_w) / 3600


if __name__ == "__main__":
    asyncio.run(_main())
