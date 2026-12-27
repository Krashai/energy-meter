// The Power Guard part of the demo backend: the same answers as src/web/power_guard.py,
// from the made-up plant.
import { DemoMeter, HOUR, MINUTE, energyBetween, isSilent, powerAt } from './plant';

const QUARTER = 15 * MINUTE;
const round = (x: number) => Number(x.toFixed(1));
const sum = (values: number[]) => values.reduce((a, b) => a + b, 0);

export interface DemoTarget {
    name: string;
    meter_ids: number[];
    limit_kw: number | null;
}

export function powerGuardLive(target: DemoTarget, meters: DemoMeter[], now: number) {
    const start = Math.floor(now / QUARTER) * QUARTER;
    const remaining = Math.floor((start + QUARTER - now) / 1000);
    const limit = target.limit_kw;
    const silent = target.meter_ids.filter((id) => isSilent(id, meters));
    const names = (ids: number[]) => ids.map((id) => meters.find((m) => m.id === id)?.name ?? target.name);
    const answer = {
        name: target.name, measured_by: names(target.meter_ids), limit_kw: limit,
        window_start: new Date(start).toISOString(), seconds_remaining: remaining,
        silent_meters: names(silent),
        incomplete: false, current_kw: null as number | null, forecast_kw: null as number | null,
        level: null as string | null, allowed_kw: null as number | null, shed_kw: null as number | null,
        limit_used_up: false, trajectory: [] as object[], has_submeters: false, rising: [] as any[],
    };
    if (silent.length > 0) return answer;

    const used = (until: number) => sum(target.meter_ids.map((id) => energyBetween(id, start, until, meters, now, MINUTE / 2)));
    const power = sum(target.meter_ids.map((id) => powerAt(id, now, meters, now)));
    const energy = used(now);
    const forecast = (energy + (power * remaining) / 3600) * 4;
    answer.current_kw = round(power);
    answer.forecast_kw = round(forecast);
    for (let t = start; t < now; t += MINUTE / 2) answer.trajectory.push({ seconds: (t - start) / 1000, kw: round(used(t) * 4) });
    answer.trajectory.push({ seconds: Math.floor((now - start) / 1000), kw: round(energy * 4) });

    if (limit !== null) {
        answer.level = forecast >= limit * 0.95 ? 'CRITICAL' : forecast >= limit * 0.9 ? 'WARNING' : null;
        const left = limit / 4 - energy;
        answer.limit_used_up = left < 0;
        if (left >= 0 && remaining > 0) {
            const allowed = left / (remaining / 3600);
            answer.allowed_kw = round(allowed);
            answer.shed_kw = round(Math.max(0, power - allowed));
        }
    }

    const below: DemoMeter[] = [];
    const visit = (ids: number[]) => {
        const next = meters.filter((m) => m.is_active && m.parent_meter_id !== null && ids.includes(m.parent_meter_id) && !below.includes(m));
        below.push(...next);
        if (next.length > 0) visit(next.map((m) => m.id));
    };
    visit(target.meter_ids);
    answer.has_submeters = below.length > 0;
    answer.rising = below
        .filter((m) => !isSilent(m.id, meters) && !meters.some((c) => c.parent_meter_id === m.id))
        .map((m) => {
            const current = powerAt(m.id, now, meters, now);
            return {
                meter_id: m.id, name: m.name, location: m.location, unmetered: false,
                rise_kw: round(current - powerAt(m.id, now - 5 * MINUTE, meters, now)), current_kw: round(current),
            };
        })
        .filter((load) => load.rise_kw >= Math.max(2, 0.01 * (limit ?? 0)))
        .sort((a, b) => b.rise_kw - a.rise_kw)
        .slice(0, 5);
    return answer;
}

export function powerGuardHistory(target: DemoTarget, meters: DemoMeter[], now: number, params: URLSearchParams) {
    const from = Date.parse(params.get('date_from') ?? '') || now - 24 * HOUR;
    const to = Math.min(Date.parse(params.get('date_to') ?? '') || now, now);
    const quarters: { start: string; avg_kw: number }[] = [];
    for (let t = from; t + QUARTER <= to; t += QUARTER) {
        const kwh = sum(target.meter_ids.map((id) => energyBetween(id, t, t + QUARTER, meters, now, 5 * MINUTE)));
        quarters.push({ start: new Date(t).toISOString(), avg_kw: round(kwh * 4) });
    }
    const peak = quarters.reduce<{ start: string; avg_kw: number } | null>((best, q) => (best && best.avg_kw >= q.avg_kw ? best : q), null);
    const limit = target.limit_kw;
    return {
        limit_kw: limit,
        quarters: quarters.length,
        missing_quarters: 0,
        peak_kw: peak?.avg_kw ?? null,
        peak_start: peak?.start ?? null,
        over_limit: limit === null ? [] : quarters.filter((q) => q.avg_kw > limit).reverse()
            .map((q) => ({ ...q, excess_kw: round(q.avg_kw - limit) })),
    };
}

/** The chosen meter, or the connection from the settings, as SettingsRepository.get_site_connection. */
export function powerGuardTarget(
    params: URLSearchParams, meters: DemoMeter[],
    site: { site_meter_ids: number[]; site_contracted_power_kw: number | null },
): DemoTarget | null {
    const id = params.get('meter_id');
    if (id !== null) {
        const meter = meters.find((m) => m.id === Number(id));
        return meter ? { name: meter.name, meter_ids: [meter.id], limit_kw: meter.contracted_power_kw } : null;
    }
    const chosen = meters.filter((m) => m.is_active && (site.site_meter_ids.length > 0
        ? site.site_meter_ids.includes(m.id) : m.parent_meter_id === null));
    if (chosen.length === 0) return null;
    return {
        name: 'Przyłącze', meter_ids: chosen.map((m) => m.id),
        limit_kw: site.site_contracted_power_kw ?? (chosen.length === 1 ? chosen[0].contracted_power_kw : null),
    };
}
