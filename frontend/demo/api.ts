// Stands in for the backend in the demo: answers the same requests as src/web/api.py from
// the made-up plant. Changes live in the memory of the page and vanish on reload.
import {
    DemoMeter, GROUPS, HOUR, METERS, MINUTE, SILENT_FOR,
    energyBetween, isSilent, powerAt, thdCurrent, thdVoltage,
} from './plant';
import { powerGuardHistory, powerGuardLive, powerGuardTarget } from './powerGuard';
import { createStandstill } from './standstill';
import { startupReport } from './startup';

const LIVE_INTERVAL_MS = 5000;
const BUCKET_MS: Record<string, number> = { '15m': 15 * MINUTE, '1h': HOUR, '1d': 24 * HOUR, '1w': 168 * HOUR };
// TimescaleDB starts weekly buckets on Mondays; 1970-01-05 was the first one
const WEEK_ORIGIN = 4 * 24 * HOUR;

const round = (x: number, digits: number) => Number(x.toFixed(digits));
const json = (body: unknown, status = 200) =>
    new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });
const noContent = () => new Response(null, { status: 204 });
const error = (status: number, detail: string) => json({ detail }, status);

interface ReportRequest {
    meter_ids: number[];
    date_from: string;
    date_to: string;
    granularity: string;
    rate_pln_per_kwh: number;
}

export function createDemoApi(clock: () => number = Date.now) {
    let meters: DemoMeter[] = METERS.map((m) => ({ ...m }));
    let groups = GROUPS.map((g) => ({ ...g }));
    const settings = {
        energy_price_kwh: 0.92,
        currency: 'PLN',
        thd_alarm_threshold_pct: 8.0,
        energy_guard_correlation_window_sec: 120,
        site_contracted_power_kw: 550 as number | null,
        site_meter_ids: [] as number[],
    };

    const standstill = createStandstill();

    const listMeters = () => {
        const now = clock();
        return meters.map((m) => (isSilent(m.id, meters)
            ? { ...m, last_seen: METERS.some((d) => d.id === m.id) ? new Date(now - SILENT_FOR).toISOString() : null, last_error: 'Brak odpowiedzi (demo)' }
            : { ...m, last_seen: new Date(now).toISOString(), last_error: null }));
    };

    const rootOf = (id: number): number => {
        let current = id;
        for (let i = 0; i < meters.length; i++) {
            const parent = meters.find((m) => m.id === current)?.parent_meter_id;
            if (parent == null) break;
            current = parent;
        }
        return current;
    };

    const liveSnapshot = () => {
        const now = clock();
        const hourStart = Math.floor(now / HOUR) * HOUR;
        const active = meters.filter((m) => m.is_active);
        const events = active.map((m) => {
            const silent = isSilent(m.id, meters);
            const power = silent ? 0 : powerAt(m.id, now, meters, now);
            const hourKwh = energyBetween(m.id, hourStart, now, meters, now, MINUTE);
            const u = thdVoltage(m.id, now, meters);
            const i = thdCurrent(m.id, now);
            const phases = (x: number) => (silent ? [null, null, null] : [round(x * 0.98, 2), round(x, 2), round(x * 1.02, 2)]);
            const [u1, u2, u3] = phases(u);
            const [i1, i2, i3] = phases(i);
            return {
                meter_id: m.id,
                power_kw: round(power, 2),
                is_stale: silent,
                current_hour_kwh: round(hourKwh, 2),
                current_hour_pct: round((hourKwh / m.contracted_power_kw) * 100, 1),
                thd_voltage_l1: u1, thd_voltage_l2: u2, thd_voltage_l3: u3,
                thd_current_l1: i1, thd_current_l2: i2, thd_current_l3: i3,
                timestamp: new Date(now).toISOString(),
                harmonic_alarmed: false,
                is_culprit: false,
                harmonic_current_a: null as number | null,
                thd_voltage_avg: null as number | null,
            };
        });

        for (const root of events.filter((e) => rootOf(e.meter_id) === e.meter_id && !e.is_stale)) {
            const amps = (e: typeof root) => round(((e.power_kw * 1000) / (Math.sqrt(3) * 400 * 0.95)) * ((e.thd_current_l2 ?? 0) / 100), 2);
            root.harmonic_current_a = amps(root);
            if ((root.thd_voltage_l2 ?? 0) <= settings.thd_alarm_threshold_pct) continue;
            root.harmonic_alarmed = true;
            root.thd_voltage_avg = root.thd_voltage_l2;
            const below = events.filter((e) => e !== root && !e.is_stale && rootOf(e.meter_id) === root.meter_id);
            below.forEach((e) => { e.harmonic_current_a = amps(e); });
            const loads = below.filter((e) => !meters.some((m) => m.parent_meter_id === e.meter_id));
            loads.sort((a, b) => b.harmonic_current_a! - a.harmonic_current_a!);
            if (loads[0]) loads[0].is_culprit = true;
        }
        return events;
    };

    const liveStream = (signal?: AbortSignal | null) => {
        const encoder = new TextEncoder();
        let timer: ReturnType<typeof setInterval>;
        const body = new ReadableStream<Uint8Array>({
            start(controller) {
                const send = () => controller.enqueue(encoder.encode(`data: ${JSON.stringify(liveSnapshot())}\n\n`));
                send();
                timer = setInterval(send, LIVE_INTERVAL_MS);
                signal?.addEventListener('abort', () => {
                    clearInterval(timer);
                    controller.error(new DOMException('Aborted', 'AbortError'));
                });
            },
            cancel() { clearInterval(timer); },
        });
        return new Response(body, { headers: { 'Content-Type': 'text/event-stream' } });
    };

    const report = (request: ReportRequest) => {
        const now = clock();
        const from = Date.parse(request.date_from);
        const to = Date.parse(request.date_to);
        if (!(from < to)) return error(422, 'date_from must be before date_to');
        if (to - from > 366 * 24 * HOUR) return error(422, 'Date range cannot exceed 366 days');
        const chosen = meters.filter((m) => request.meter_ids.includes(m.id));
        if (chosen.length === 0) return error(404, 'No data found for selected meters.');

        const size = BUCKET_MS[request.granularity] ?? HOUR;
        const origin = request.granularity === '1w' ? WEEK_ORIGIN : 0;
        const data = [];
        let total = 0;
        let highest = 0;
        for (let bucket = Math.floor((from - origin) / size) * size + origin; bucket < Math.min(to, now); bucket += size) {
            const start = Math.max(bucket, from);
            const end = Math.min(bucket + size, to, now);
            let energy = 0;
            let peak = 0;
            for (const m of chosen) {
                energy += energyBetween(m.id, start, end, meters, now);
                let meterPeak = 0;
                for (let t = start; t < end; t += 15 * MINUTE) meterPeak = Math.max(meterPeak, powerAt(m.id, t, meters, now) * 1.06);
                peak += meterPeak;
            }
            total += energy;
            highest = Math.max(highest, peak);
            data.push({
                time: new Date(bucket).toISOString(),
                active_energy_kwh: round(energy, 3),
                cost_pln: round(energy * request.rate_pln_per_kwh, 2),
                avg_power_kw: round(energy / (size / HOUR), 2),
                max_power_kw: round(peak, 2),
            });
        }
        return json({
            device_name: chosen.map((m) => (m.location ? `${m.name} (${m.location})` : m.name)).join(', '),
            period_start: request.date_from,
            period_end: request.date_to,
            total_energy_kwh: round(total, 2),
            total_cost_pln: round(total * request.rate_pln_per_kwh, 2),
            max_power_kw: round(highest, 2),
            data,
        });
    };

    // Same rules as src/billing.py: quarters of the main meters together, one excess an hour
    const monthly = (month: string) => {
        const now = clock();
        const [year, number] = month.split('-').map(Number);
        const start = new Date(year, number - 1, 1).getTime();
        const end = new Date(year, number, 1).getTime();
        const main = meters.filter((m) => (settings.site_meter_ids.length
            ? settings.site_meter_ids.includes(m.id) : m.is_active && m.parent_meter_id == null));
        const quarter = 15 * MINUTE;
        const quarters = Math.max(0, Math.floor((Math.min(end, now) - start) / quarter));
        const atRest = (t: number) => {
            const d = new Date(t);
            return [0, 6].includes(d.getDay()) || (d.getDay() === 5 && d.getHours() >= 22) || (d.getDay() === 1 && d.getHours() < 6);
        };
        const perMeter = main.map(() => 0);
        const power: number[] = [];
        let standstill = 0;
        let weekends = 0;
        for (let q = 0; q < quarters; q++) {
            const t = start + q * quarter;
            const kw = main.map((m) => powerAt(m.id, t + quarter / 2, meters, now));
            kw.forEach((x, i) => { perMeter[i] += x / 4; });
            power.push(kw.reduce((a, b) => a + b, 0));
            if (atRest(t)) {
                standstill += power[q] / 4;
                if (q === 0 || !atRest(t - quarter)) weekends++;
            }
        }
        const energy = power.reduce((a, b) => a + b, 0) / 4;
        const hasData = quarters > 0 && main.length > 0;
        const peak = hasData ? power.indexOf(power.reduce((a, b) => Math.max(a, b))) : null;
        const limit = settings.site_contracted_power_kw ?? (main.length === 1 ? main[0].contracted_power_kw : null);
        const over = power.map((x) => Math.max(0, x - (limit ?? 0)));
        const hourly = over.filter((_, i) => i % 4 === 0).map((_, h) => Math.max(...over.slice(4 * h, 4 * h + 4))).sort((a, b) => b - a);
        const inductive = energy * 0.43;
        return json({
            month,
            period_start: new Date(start).toISOString(),
            period_end: new Date(end).toISOString(),
            in_progress: now < end,
            has_data: hasData,
            quarters,
            incomplete_quarters: 0,
            energy_kwh: round(energy, 2),
            rate_pln_per_kwh: settings.energy_price_kwh,
            cost_pln: round(energy * settings.energy_price_kwh, 2),
            contracted_power_kw: limit,
            peak_kw: peak === null ? null : round(power[peak], 2),
            peak_time: peak === null ? null : new Date(start + peak * quarter).toISOString(),
            excess: limit === null || !hasData ? null : {
                quarters: over.filter((x) => x > 0).length,
                max_kw: round(hourly[0], 2),
                charged_kw: round(hourly.slice(0, 10).reduce((a, b) => a + b, 0), 2),
            },
            inductive_kvarh: hasData ? round(inductive, 2) : null,
            capacitive_kvarh: hasData ? round(energy * 0.004, 2) : null,
            tg_phi: energy > 0 ? 0.43 : null,
            tg_phi_limit: 0.4,
            inductive_excess_kvarh: hasData ? round(inductive - 0.4 * energy, 2) : null,
            standstill: {
                count: weekends,
                production_count: 0,
                energy_kwh: round(standstill, 2),
                cost_pln: round(standstill * settings.energy_price_kwh, 2),
                share_pct: energy > 0 ? round((100 * standstill) / energy, 1) : null,
            },
            meters: main.map((m, i) => ({ meter_id: m.id, name: m.name, energy_kwh: round(perMeter[i], 2) })),
        });
    };

    const csv = async (request: ReportRequest) => {
        const generated = report(request);
        if (!generated.ok) return generated;
        const body = await generated.json();
        const number = (x: number, digits: number) => x.toFixed(digits).replace('.', ',');
        const time = (iso: string) => new Date(iso).toISOString().slice(0, 16).replace('T', ' ');
        const rows: string[][] = [
            ['RAPORT ZUŻYCIA ENERGII ELEKTRYCZNEJ — DANE DEMONSTRACYJNE'],
            ['Źródło:', body.device_name],
            ['Okres od (UTC):', time(body.period_start)],
            ['Okres do (UTC):', time(body.period_end)],
            ['Stawka (PLN/kWh):', number(request.rate_pln_per_kwh, 4)],
            [],
            ['PODSUMOWANIE OKRESU'],
            ['Całkowite zużycie (kWh):', number(body.total_energy_kwh, 2)],
            ['Całkowity koszt (PLN):', number(body.total_cost_pln, 2)],
            ['Maksymalna moc (kW):', number(body.max_power_kw, 2)],
            [],
            ['Data i godzina (UTC)', 'Zużycie w interwale (kWh)', 'Koszt w interwale (PLN)', 'Średnia moc (kW)', 'Moc maksymalna (kW)'],
            ...body.data.map((d: any) => [
                time(d.time), number(d.active_energy_kwh, 3), number(d.cost_pln, 2), number(d.avg_power_kw, 2), number(d.max_power_kw, 2),
            ]),
        ];
        return new Response('\ufeff' + rows.map((r) => r.join(';')).join('\r\n'), { headers: { 'Content-Type': 'text/csv; charset=utf-8' } });
    };

    const events = () => {
        const now = clock();
        const event = (minutesAgo: number, meterId: number | null, type: string, severity: string, message: string, duration?: number) => ({
            time: new Date(now - minutesAgo * MINUTE).toISOString(),
            source_type: meterId ? 'METER' : 'SYSTEM',
            source_id: meterId,
            meter_name: METERS.find((m) => m.id === meterId)?.name ?? null,
            event_type: type, severity, message, duration_sec: duration ?? null,
        });
        return [
            event(SILENT_FOR / MINUTE, 12, 'COMM_LOST', 'CRITICAL', 'Licznik przestał odpowiadać'),
            event(190, 7, 'COMM_RESTORED', 'INFO', 'Licznik znów odpowiada', 340),
            event(196, 7, 'COMM_LOST', 'CRITICAL', 'Licznik przestał odpowiadać'),
            event(11 * 60, null, 'DB_MAINTENANCE', 'INFO', 'Usunięto stare odczyty mocy'),
            event(26 * 60, 9, 'COMM_RESTORED', 'INFO', 'Licznik znów odpowiada', 75),
            event(26 * 60 + 2, 9, 'COMM_LOST', 'WARNING', 'Krótka przerwa w komunikacji'),
            event(50 * 60, null, 'SYSTEM_STARTUP', 'INFO', 'System uruchomiony'),
        ];
    };

    /** Answers one request. The path is without the base path of the app. */
    return async function handle(path: string, init: RequestInit = {}): Promise<Response> {
        const method = (init.method ?? 'GET').toUpperCase();
        const route = `${method} ${path.split('?')[0].replace(/\/weekends\/[^/]+$/, '/weekends/:date').replace(/\/\d+$/, '/:id')}`;
        const id = Number(path.match(/\/(\d+)$/)?.[1]);
        const body = () => JSON.parse(String(init.body));
        const nextId = (items: { id: number }[]) => Math.max(0, ...items.map((x) => x.id)) + 1;

        switch (route) {
            case 'POST /auth/login':
                return json({ access_token: 'demo', token_type: 'bearer' });
            case 'GET /auth/me':
                return json({ id: 1, username: 'demo', full_name: 'Konto demonstracyjne', role: 'admin', is_active: true });
            case 'GET /meters':
                return json(listMeters());
            case 'POST /meters': {
                const added = { ...body(), id: Math.max(nextId(meters), METERS.length + 1) };
                meters = [...meters, added];
                return json(added, 201);
            }
            case 'PUT /meters/:id': {
                if (!meters.some((m) => m.id === id)) return error(404, `Meter with ID ${id} not found.`);
                meters = meters.map((m) => (m.id === id ? { ...m, ...body() } : m));
                return json(meters.find((m) => m.id === id));
            }
            case 'DELETE /meters/:id':
                meters = meters.filter((m) => m.id !== id)
                    .map((m) => (m.parent_meter_id === id ? { ...m, parent_meter_id: null } : m));
                groups = groups.map((g) => ({ ...g, meter_ids: g.meter_ids.filter((x) => x !== id) }));
                return noContent();
            case 'POST /meters/test':
                return json({ status: 'error', message: 'Wersja demonstracyjna nie łączy się z licznikami.' });
            case 'GET /groups':
                return json(groups);
            case 'POST /groups': {
                const added = { ...body(), id: nextId(groups) };
                groups = [...groups, added];
                return json(added, 201);
            }
            case 'DELETE /groups/:id':
                groups = groups.filter((g) => g.id !== id);
                return noContent();
            case 'GET /settings':
                return json(settings);
            case 'PUT /settings':
                Object.assign(settings, body());
                return noContent();
            case 'GET /events':
                return json(events());
            case 'GET /power-guard/live':
            case 'GET /power-guard/history': {
                const params = new URLSearchParams(path.split('?')[1]);
                const target = powerGuardTarget(params, meters, settings);
                if (!target) return error(404, 'Meter not found.');
                return json(route.endsWith('live')
                    ? powerGuardLive(target, meters, clock())
                    : powerGuardHistory(target, meters, clock(), params));
            }
            case 'GET /topology/tree':
                return json(meters.filter((m) => m.is_active));
            case 'GET /topology/unassigned': {
                const parents = new Set(meters.map((m) => m.parent_meter_id));
                return json({ unassigned_count: meters.filter((m) => m.is_active && m.parent_meter_id == null && !parents.has(m.id)).length });
            }
            case 'GET /topology/live':
                return liveStream(init.signal);
            case 'GET /reports/startup':
                return json(startupReport(new URLSearchParams(path.split('?')[1]).get('month') ?? '', meters, clock()));
            case 'POST /reports/generate':
                return report(body());
            case 'GET /reports/monthly': {
                const month = new URLSearchParams(path.split('?')[1]).get('month') ?? '';
                return monthly(/^\d{4}-\d{2}$/.test(month) ? month : new Date(clock()).toISOString().slice(0, 7));
            }
            case 'POST /reports/export':
                return csv(body());
            case 'GET /reports/standstill': {
                const found = standstill.report(meters, settings.energy_price_kwh, clock(), new URLSearchParams(path.split('?')[1]).get('weekend'));
                return found ? json(found) : error(422, 'No completed standstill in that week.');
            }
            case 'PUT /reports/standstill/schedule':
                standstill.setSchedule(body());
                return noContent();
            case 'PUT /reports/standstill/weekends/:date':
                standstill.mark(path.split('/').pop()!, body().kind);
                return noContent();
            default:
                console.error(`Demo: no answer for ${route}, add it in demo/api.ts`);
                return error(404, 'Tej funkcji nie ma w wersji demonstracyjnej.');
        }
    };
}
