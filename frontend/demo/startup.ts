// The startup analysis of the demo. The backend looks for the best order of starting
// (src/startup_analysis.py); here one fixed order is tried on the made-up plant.
import { DemoMeter, HOUR, MINUTE, isSilent, powerAt } from './plant';

const QUARTER = 15 * MINUTE;
const DELAYS: Record<number, number> = { 9: 45 * MINUTE }; // the compressors

const median = (values: number[]) => [...values].sort((a, b) => a - b)[Math.floor(values.length / 2)];
const quarters = (from: number, to: number) => Array.from({ length: Math.round((to - from) / QUARTER) }, (_, i) => from + i * QUARTER);
const iso = (t: number) => new Date(t).toISOString();

export function startupReport(month: string, meters: DemoMeter[], now: number) {
    const [year, number] = month.split('-').map(Number);
    const start = new Date(year, number - 1, 1).getTime();
    const end = Math.min(new Date(year, number, 1).getTime(), Math.floor(now / QUARTER) * QUARTER);
    const active = meters.filter((m) => m.is_active);
    const roots = active.filter((m) => !active.some((p) => p.id === m.parent_meter_id));

    const power = (id: number, t: number) => powerAt(id, t + QUARTER / 2, meters, now);
    const own = (m: DemoMeter, t: number) =>
        power(m.id, t) - active.filter((c) => c.parent_meter_id === m.id).reduce((sum, c) => sum + power(c.id, t), 0);
    const plant = (t: number) => roots.reduce((sum, m) => sum + power(m.id, t), 0);
    const highest = (times: number[]) => times.map((time) => ({ time, kw: plant(time) })).reduce((a, b) => (b.kw > a.kw ? b : a));

    const restarts: number[] = [];
    for (const d = new Date(start); d.getTime() < end; d.setDate(d.getDate() + 1)) {
        const six = new Date(d.getFullYear(), d.getMonth(), d.getDate(), 6).getTime();
        if (d.getDay() === 1 && six + 4 * HOUR <= end) restarts.push(six);
    }
    const inStartup = (t: number) => restarts.some((r) => t >= r - HOUR && t < r + 3 * HOUR);
    const others = end > start ? quarters(start, end).filter((t) => !inStartup(t)) : [];
    const other = others.length ? highest(others) : null;

    const planned = (r: number, t: number) => plant(t) + (t < r - HOUR ? 0 : active.reduce(
        (sum, m) => sum + (DELAYS[m.id] ? own(m, t - DELAYS[m.id]) - own(m, t) : 0), 0));
    const profileTimes = (r: number) => quarters(r - 2 * HOUR, r + 4 * HOUR);

    const peaks = restarts.map((r) => highest(quarters(r - HOUR, r + 3 * HOUR)));
    const before = Math.max(0, ...peaks.map((p) => p.kw));
    const after = Math.max(other?.kw ?? 0, ...restarts.flatMap((r) => profileTimes(r).map((t) => planned(r, t))));
    const isPeak = other !== null && before > other.kw;
    const helps = isPeak && before - after >= 0.02 * before;

    const startups = restarts.map((r, i) => {
        const loads = active.map((m) => {
            const beforeKw = median(quarters(r - 3 * HOUR, r - HOUR).map((t) => own(m, t)));
            const curve = quarters(r - HOUR, r + 3 * HOUR).map((t) => ({ t, kw: own(m, t) }));
            const rise = Math.max(...curve.map((p) => p.kw)) - beforeKw;
            const atPeak = own(m, peaks[i].time);
            return {
                meter_id: m.id, name: m.name, location: m.location,
                is_remainder: active.some((c) => c.parent_meter_id === m.id),
                started_at: rise >= 5 ? iso(curve.find((p) => p.kw >= beforeKw + rise / 2)!.t) : null,
                before_kw: beforeKw, at_peak_kw: atPeak, rise_kw: atPeak - beforeKw,
                after_kw: median(quarters(r + 3 * HOUR, r + 4 * HOUR).map((t) => own(m, t))),
            };
        }).sort((a, b) => b.rise_kw - a.rise_kw);
        return {
            restart: iso(r), peak_time: iso(peaks[i].time), peak_kw: peaks[i].kw,
            before_kw: loads.reduce((sum, m) => sum + m.before_kw, 0),
            after_kw: loads.reduce((sum, m) => sum + m.after_kw, 0),
            is_month_peak: isPeak && peaks[i].kw === before,
            meters: loads,
            missing_meters: active.filter((m) => isSilent(m.id, meters) && r + 3 * HOUR > now - 40 * MINUTE).map((m) => m.name),
            profile: profileTimes(r).map((t) => ({ time: iso(t), power_kw: plant(t), planned_kw: helps ? planned(r, t) : null })),
        };
    });

    return {
        month,
        verdict: !other ? 'no_data' : !restarts.length ? 'no_startups' : !isPeak ? 'not_the_peak' : helps ? 'start_in_turn' : 'level_stays_high',
        other_peak: other && { time: iso(other.time), power_kw: other.kw },
        startups,
        plan: helps ? {
            moves: active.filter((m) => DELAYS[m.id]).map((m) => ({ meter_id: m.id, name: m.name, location: m.location, delay_minutes: DELAYS[m.id] / MINUTE })),
            peak_before_kw: before, peak_after_kw: after,
        } : null,
    };
}
