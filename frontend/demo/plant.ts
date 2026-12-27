// The made-up plant shown in the demo: every meter, address and value here is invented.
// Power is a pure function of the meter and the time, so all views agree with each other.

export interface DemoMeter {
    id: number;
    name: string;
    ip_address: string;
    location: string | null;
    contracted_power_kw: number;
    modbus_unit_id: number;
    modbus_port: number;
    is_active: boolean;
    parent_meter_id: number | null;
}

type Profile = 'shifts' | 'constant' | 'office' | 'night' | 'cycles';

interface Load {
    profile: Profile;
    peak: number;        // kW
    thdCurrent: number;  // %
    silent?: boolean;    // lost communication 40 minutes ago
}

export const MINUTE = 60_000;
export const HOUR = 60 * MINUTE;
export const SILENT_FOR = 40 * MINUTE;

const meter = (id: number, name: string, location: string, limit: number, parent: number | null): DemoMeter => ({
    id, name, location,
    ip_address: `192.0.2.${10 + id}`, // addresses reserved for examples
    contracted_power_kw: limit,
    modbus_unit_id: 1, modbus_port: 502, is_active: true,
    parent_meter_id: parent,
});

export const METERS: DemoMeter[] = [
    meter(1, 'TR-1', 'Stacja A', 630, null),
    meter(2, 'TR-2', 'Stacja B', 400, null),
    meter(3, 'RG Hala 1', 'Hala 1', 350, 1),
    meter(4, 'RG Hala 2', 'Hala 2', 250, 1),
    meter(5, 'Wtryskarka 1', 'Hala 1', 130, 3),
    meter(6, 'Wtryskarka 2', 'Hala 1', 110, 3),
    meter(7, 'Linia pakowania', 'Hala 2', 90, 4),
    meter(8, 'Wentylacja', 'Hala 2', 60, 4),
    meter(9, 'Sprężarkownia', 'Budynek C', 160, 2),
    meter(10, 'Piec indukcyjny', 'Budynek C', 170, 2),
    meter(11, 'Biurowiec', 'Budynek D', 60, 2),
    meter(12, 'Oświetlenie placu', 'Teren', 20, 2),
];

export const GROUPS = [
    { id: 1, name: 'Produkcja', meter_ids: [5, 6, 7] },
    { id: 2, name: 'Media', meter_ids: [8, 9] },
];

const LOADS: Record<number, Load> = {
    5: { profile: 'cycles', peak: 118, thdCurrent: 9 },
    6: { profile: 'cycles', peak: 96, thdCurrent: 8 },
    7: { profile: 'shifts', peak: 62, thdCurrent: 6 },
    8: { profile: 'constant', peak: 41, thdCurrent: 12 },
    9: { profile: 'cycles', peak: 128, thdCurrent: 7 },
    10: { profile: 'constant', peak: 134, thdCurrent: 31 },
    11: { profile: 'office', peak: 44, thdCurrent: 14 },
    12: { profile: 'night', peak: 14, thdCurrent: 18, silent: true },
};

/** Meters added in the demo have no measurements: like a new meter that never answered. */
export const isSilent = (id: number, meters: DemoMeter[]): boolean =>
    LOADS[id]?.silent === true || (!LOADS[id] && !meters.some((m) => m.parent_meter_id === id));

function noise(seed: number, t: number, periodMs: number): number {
    const at = (n: number) => {
        const x = Math.sin(n * 127.1 + seed * 311.7) * 43758.5453;
        return x - Math.floor(x);
    };
    const pos = t / periodMs;
    const n = Math.floor(pos);
    const f = pos - n;
    const s = f * f * (3 - 2 * f);
    return at(n % 100_000) * (1 - s) + at((n + 1) % 100_000) * s;
}

/** Weeks are counted from a Monday. Every fifth weekend has a Saturday shift; every third one
 *  the packing line and a compressor are left on. */
const weekNumber = (t: number) => Math.floor((t - 4 * 24 * HOUR) / (7 * 24 * HOUR));
const saturdayShift = (d: Date) => d.getDay() === 6 && d.getHours() >= 6 && d.getHours() < 14 && weekNumber(d.getTime()) % 5 === 3;
const leftOn = (t: number) => weekNumber(t) % 3 === 1;

function profileShare(profile: Profile, t: number, seed: number): number {
    const d = new Date(t);
    const hour = d.getHours() + d.getMinutes() / 60;
    const weekend = (d.getDay() === 0 || d.getDay() === 6) && !saturdayShift(d);
    // After the weekend cold machines take more until they warm up
    const monday = d.getDay() === 1;
    const rest = weekend || (monday && hour < 6);
    const surge = monday && hour >= 6 && hour < 6.75 ? 1.35 : 1;
    switch (profile) {
        case 'constant': return 0.9;
        case 'shifts': return !weekend && hour >= 6 && hour < 22 ? 0.9 * surge : weekend && !leftOn(t) ? 0.02 : 0.15;
        case 'cycles': return ((rest ? (seed === 9 && leftOn(t) ? 0.2 : 0.08) : 0.65) + (rest ? 0.05 : 0.25) * noise(seed + 50, t, 9 * MINUTE)) * surge;
        case 'office': return !weekend && hour >= 7 && hour < 17 ? 0.35 + 0.55 * Math.sin(((hour - 7) * Math.PI) / 10) : 0.15;
        case 'night': return hour >= 16 || hour < 7 ? 0.95 : 0.02;
    }
}

/** Power in kW. A meter with others below it shows their sum and 3% of its own losses. */
export function powerAt(id: number, t: number, meters: DemoMeter[], now: number, seen: number[] = []): number {
    if (seen.includes(id)) return 0; // a loop made in the settings
    const children = meters.filter((m) => m.parent_meter_id === id && m.is_active);
    const load = LOADS[id];
    let kw = 0;
    if (load && !(load.silent && t > now - SILENT_FOR)) {
        kw = load.peak * profileShare(load.profile, t, id) * (0.95 + 0.1 * noise(id, t, 2 * MINUTE));
    }
    const below = children.reduce((sum, m) => sum + powerAt(m.id, t, meters, now, [...seen, id]), 0);
    return kw + below * 1.03;
}

/** Energy in kWh used between two moments, never later than now. */
export function energyBetween(id: number, from: number, to: number, meters: DemoMeter[], now: number, stepMs = 15 * MINUTE): number {
    const end = Math.min(to, now);
    let kwh = 0;
    for (let t = from; t < end; t += stepMs) {
        const step = Math.min(stepMs, end - t);
        kwh += (powerAt(id, t + step / 2, meters, now) * step) / HOUR;
    }
    return kwh;
}

export const thdCurrent = (id: number, t: number): number => (LOADS[id]?.thdCurrent ?? 8) * (0.95 + 0.1 * noise(id + 20, t, MINUTE));

/** The induction furnace distorts the voltage of its transformer, above the default 8% threshold. */
export function thdVoltage(id: number, t: number, meters: DemoMeter[]): number {
    let current: number | null = id;
    for (let i = 0; i < meters.length && current !== null; i++) {
        if (current === 2) return 9.1 + 0.6 * noise(id + 40, t, MINUTE);
        current = meters.find((m) => m.id === current)?.parent_meter_id ?? null;
    }
    return 2.4 + 0.6 * noise(id + 40, t, MINUTE);
}
