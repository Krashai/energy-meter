import { readFileSync, readdirSync } from 'node:fs';
import { describe, expect, it, vi } from 'vitest';
import { createDemoApi } from './api';

const NOW = Date.parse('2026-06-10T10:20:00Z');
const api = () => createDemoApi(() => NOW);
const post = (body: unknown) => ({ method: 'POST', body: JSON.stringify(body) });

async function firstLiveEvents(handle: ReturnType<typeof createDemoApi>) {
    const reader = (await handle('/topology/live')).body!.getReader();
    const { value } = await reader.read();
    await reader.cancel();
    return JSON.parse(new TextDecoder().decode(value).slice('data: '.length)) as any[];
}

describe('demo backend', () => {
    it('knows every address that the interface asks for', async () => {
        vi.spyOn(console, 'error').mockImplementation(() => {}); // wrong methods are tried on purpose
        const sources = (readdirSync('src', { recursive: true }) as string[])
            .filter((f) => /\.tsx?$/.test(f) && !f.includes('__tests__'))
            .map((f) => readFileSync(`src/${f}`, 'utf8')).join('\n');
        const paths = new Set([...sources.matchAll(/\$\{API_BASE\}(\/[^`]*)`/g)].map((m) => m[1].replace(/\$\{\w+\}/g, '1')));
        expect(paths.size).toBeGreaterThan(10);

        const body = JSON.stringify({ meter_ids: [1], date_from: '2026-06-10T08:00:00Z', date_to: '2026-06-10T10:00:00Z', granularity: '1h', rate_pln_per_kwh: 1 });
        for (const path of paths) {
            const answers = await Promise.all(['GET', 'POST', 'PUT', 'DELETE'].map((method) => {
                return api()(path, { method, body: method === 'GET' ? undefined : body });
            }));
            expect(answers.some((r) => r.ok), path).toBe(true);
            await Promise.all(answers.map((r) => r.body?.cancel()));
        }
    });

    it('shows a transformer that carries at least the power of the meters below it', async () => {
        const events = new Map((await firstLiveEvents(api())).map((e) => [e.meter_id, e]));
        const below = [9, 10, 11].reduce((sum, id) => sum + events.get(id).power_kw, 0);
        expect(events.get(2).power_kw).toBeGreaterThan(below);
        expect(events.get(2).power_kw).toBeLessThan(400);
        expect(events.get(12).is_stale).toBe(true);
    });

    it('raises the harmonics alarm until the threshold is set above the distortion', async () => {
        const handle = api();
        const before = await firstLiveEvents(handle);
        expect(before.filter((e) => e.harmonic_alarmed).map((e) => e.meter_id)).toEqual([2]);
        expect(before.filter((e) => e.is_culprit).map((e) => e.meter_id)).toEqual([10]);

        await handle('/settings', { method: 'PUT', body: JSON.stringify({ thd_alarm_threshold_pct: 12 }) });
        expect((await firstLiveEvents(handle)).some((e) => e.harmonic_alarmed || e.is_culprit)).toBe(false);
    });

    it('reports nothing for the future and the same energy at every granularity', async () => {
        const total = async (granularity: string) => {
            const res = await api()('/reports/generate', post({
                meter_ids: [1], date_from: '2026-06-09T00:00:00Z', date_to: '2026-06-12T00:00:00Z', granularity, rate_pln_per_kwh: 1,
            }));
            const report = await res.json();
            expect(report.data.every((d: any) => Date.parse(d.time) < NOW)).toBe(true);
            return report.total_energy_kwh;
        };
        const quarters = await total('15m');
        expect(await total('1h')).toBeCloseTo(quarters, 0);
        expect(await total('1w')).toBeCloseTo(quarters, 0);
    });

    it('settles a month with the energy that the report shows for the main meters', async () => {
        const statement = await (await api()('/reports/monthly?month=2026-05')).json();
        const report = await (await api()('/reports/generate', post({
            meter_ids: [1, 2], date_from: statement.period_start, date_to: statement.period_end, granularity: '1d', rate_pln_per_kwh: 1,
        }))).json();
        expect(statement.energy_kwh).toBeCloseTo(report.total_energy_kwh, 0);
        expect(statement.meters.map((m: any) => m.name)).toEqual(['TR-1', 'TR-2']);
        expect(statement.standstill.count).toBe(5);
        expect(statement.in_progress).toBe(false);
    });

    it('shows startups whose loads add up to the peak and an order that lowers it', async () => {
        const report = await (await api()('/reports/startup?month=2026-06')).json();
        expect(report.startups).toHaveLength(2); // Mondays 1 and 8 June
        for (const s of report.startups) {
            expect(s.meters.reduce((sum: number, m: any) => sum + m.at_peak_kw, 0)).toBeCloseTo(s.peak_kw, 5);
        }
        expect(report.verdict).toBe('start_in_turn');
        expect(report.plan.peak_after_kw).toBeLessThan(report.plan.peak_before_kw);
        expect((await (await api()('/reports/startup?month=2026-07')).json()).verdict).toBe('no_data');
    });

    it('survives meters that are each other\'s parent', async () => {
        const handle = api();
        await handle('/meters/1', { method: 'PUT', body: JSON.stringify({ parent_meter_id: 3 }) });
        expect(await firstLiveEvents(handle)).toHaveLength(12);
    });

    it('guards the connection, and one meter when asked', async () => {
        const read = async (path: string) => (await api()(path)).json();
        const site = await read('/power-guard/live?');
        const one = await read('/power-guard/live?meter_id=1');
        expect(site.measured_by).toEqual(['TR-1', 'TR-2']);
        expect(site.limit_kw).toBe(550);
        expect(one.limit_kw).toBe(630);
        expect(site.forecast_kw).toBeGreaterThan(one.forecast_kw);
        expect(site.seconds_remaining).toBe(600);
        expect((await read('/power-guard/live?meter_id=12')).silent_meters).toEqual(['Oświetlenie placu']);
        expect((await api()('/power-guard/live?meter_id=99')).status).toBe(404);
        const month = await read('/power-guard/history?date_from=2026-06-01T00:00:00Z&date_to=2026-07-01T00:00:00Z');
        expect(month.quarters).toBe(9 * 96 + 41);
        expect(month.over_limit.every((q: any) => q.avg_kw > 550)).toBe(true);
    });

    it('shows a standstill with something left on, and leaves out the weekend with production', async () => {
        const handle = createDemoApi(() => Date.parse('2026-12-26T12:00:00Z'));
        const report = await (await handle('/reports/standstill')).json();
        expect(report.weekend.date).toBe('2026-12-18');
        expect(report.meters.filter((m: any) => m.status === 'higher').map((m: any) => m.name)).toContain('Linia pakowania');
        const worked = report.history.filter((w: any) => w.kind === 'production');
        expect(worked.length).toBeGreaterThan(0);

        await handle(`/reports/standstill/weekends/${worked[0].date}`, { method: 'PUT', body: JSON.stringify({ kind: 'standstill' }) });
        const marked = await (await handle(`/reports/standstill?weekend=${worked[0].date}`)).json();
        expect(marked.weekend).toMatchObject({ kind: 'standstill', marked: true });
        expect((await handle('/reports/standstill?weekend=2027-01-01')).status).toBe(422);
    });
});
