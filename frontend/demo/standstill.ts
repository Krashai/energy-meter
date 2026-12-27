// The standstill report of the demo: the same rules as src/web/standstill.py, on the made-up plant.
import { DemoMeter, HOUR, energyBetween, isSilent, powerAt } from './plant';

type Kind = 'standstill' | 'production';
interface Schedule { start_weekday: number; start_time: string; end_weekday: number; end_time: string }
interface Window { date: string; start: number; end: number }

const HISTORY = 12;
const COMPARED = 8;

const round = (x: number, digits: number) => Number(x.toFixed(digits));
const pad = (n: number) => String(n).padStart(2, '0');
const isoDay = (d: Date) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const median = (values: number[]) => {
    const v = [...values].sort((a, b) => a - b);
    return v.length < 2 ? null : (v[Math.floor((v.length - 1) / 2)] + v[Math.ceil((v.length - 1) / 2)]) / 2;
};

export function createStandstill() {
    let schedule: Schedule = { start_weekday: 4, start_time: '22:00', end_weekday: 0, end_time: '06:00' };
    const marks = new Map<string, Kind>();

    /** The standstill starting in the week of the day, `shift` weeks later. */
    const windowOf = (day: Date, shift = 0): Window => {
        const at = (days: number, time: string) => {
            const [h, m] = time.split(':').map(Number);
            return new Date(day.getFullYear(), day.getMonth(), day.getDate() - ((day.getDay() + 6) % 7) + shift * 7 + days, h, m);
        };
        let length = (schedule.end_weekday - schedule.start_weekday + 7) % 7;
        if (length === 0 && schedule.end_time <= schedule.start_time) length = 7;
        const start = at(schedule.start_weekday, schedule.start_time);
        return { date: isoDay(start), start: start.getTime(), end: at(schedule.start_weekday + length, schedule.end_time).getTime() };
    };

    const lastCompleted = (now: number) => {
        let shift = 0;
        while (windowOf(new Date(now), shift).end > now) shift -= 1;
        return windowOf(new Date(now), shift);
    };

    const report = (meters: DemoMeter[], price: number, now: number, weekend: string | null) => {
        const last = lastCompleted(now);
        const shown = weekend ? windowOf(new Date(`${weekend}T12:00`)) : last;
        if (!(shown.end <= now)) return null;
        const day = new Date(shown.start);
        const windows = Array.from({ length: HISTORY + 1 }, (_, i) => windowOf(day, i - HISTORY));
        const active = meters.filter((m) => m.is_active);
        const measured = active.filter((m) => m.id <= 12 || !isSilent(m.id, meters));
        const main = measured.filter((m) => m.parent_meter_id == null);
        const plantKw = (t: number) => main.reduce((sum, m) => sum + powerAt(m.id, t, meters, now), 0);

        const energy = new Map(measured.map((m) => [m.id, windows.map((w) => energyBetween(m.id, w.start, w.end, meters, now))]));
        const plantKwh = windows.map((_, i) => main.reduce((sum, m) => sum + energy.get(m.id)![i], 0));
        const hours = windows.map((w) => (w.end - w.start) / HOUR);

        // Simpler than the real recognition: a Saturday shift shows against the Sunday
        const kinds = windows.map((w): Kind => {
            const saturday = new Date(w.start);
            saturday.setDate(saturday.getDate() + ((6 - saturday.getDay() + 7) % 7));
            saturday.setHours(10, 0, 0, 0);
            const worked = plantKw(saturday.getTime()) > 1.4 * plantKw(saturday.getTime() + 24 * HOUR);
            return marks.get(w.date) ?? (worked ? 'production' : 'standstill');
        });
        const compared = windows.map((_, i) => i).filter((i) => i < HISTORY && kinds[i] === 'standstill').slice(-COMPARED);

        const usage = (kwh: number[] | undefined) => {
            const avg = kwh ? kwh[HISTORY] / hours[HISTORY] : null;
            const typical = kwh ? median(compared.map((i) => kwh[i] / hours[i])) : null;
            const judged = kinds[HISTORY] === 'standstill';
            const diff = avg != null && typical != null && judged ? avg - typical : null;
            return {
                kwh: avg == null ? null : round(kwh![HISTORY], 1),
                cost: avg == null ? null : round(kwh![HISTORY] * price, 2),
                avg_kw: avg == null ? null : round(avg, 2),
                typical_kw: typical == null ? null : round(typical, 2),
                diff_kw: diff == null ? null : round(diff, 2),
                diff_cost: diff == null ? null : round(diff * hours[HISTORY] * price, 2),
                yearly_cost: avg == null || !judged ? null : round(avg * hours[HISTORY] * 52 * price, 0),
                status: diff == null ? 'unknown' : Math.abs(diff) < Math.max(1, 0.2 * typical!) ? 'usual' : diff > 0 ? 'higher' : 'lower',
            };
        };

        const weekendAt = (i: number) => ({
            date: windows[i].date,
            start: new Date(windows[i].start).toISOString(),
            end: new Date(windows[i].end).toISOString(),
            kind: kinds[i],
            marked: marks.has(windows[i].date),
            avg_kw: main.length ? round(plantKwh[i] / hours[i], 2) : null,
            kwh: main.length ? round(plantKwh[i], 1) : null,
        });

        return {
            schedule, price_kwh: price, currency: 'PLN',
            weekend: weekendAt(HISTORY),
            older: windows[HISTORY - 1].date,
            newer: shown.date === last.date ? null : windowOf(day, 1).date,
            compared: compared.length,
            main_meters: main.map((m) => m.name),
            missing_meters: active.filter((m) => m.parent_meter_id == null && !main.includes(m)).map((m) => m.name),
            plant: usage(main.length ? plantKwh : undefined),
            meters: active.map((m) => ({
                id: m.id, name: m.name, location: m.location, parent_meter_id: m.parent_meter_id,
                has_submeters: meters.some((x) => x.is_active && x.parent_meter_id === m.id),
                complete: energy.has(m.id),
                ...usage(energy.get(m.id)),
            })),
            history: windows.map((_, i) => weekendAt(i)),
            hourly: Array.from({ length: Math.ceil(hours[HISTORY]) }, (_, h) => {
                const kw = (w: Window) => main.reduce((sum, m) => sum + energyBetween(m.id, w.start + h * HOUR, w.start + (h + 1) * HOUR, meters, now), 0);
                const typical = median(compared.map((i) => kw(windows[i])));
                return {
                    time: new Date(shown.start + h * HOUR).toISOString(),
                    kw: main.length ? round(kw(shown), 2) : null,
                    typical_kw: typical == null || !main.length ? null : round(typical, 2),
                };
            }),
        };
    };

    return {
        report,
        setSchedule: (s: Schedule) => { schedule = { ...s }; },
        mark: (day: string, kind: Kind | null) => {
            const { date } = windowOf(new Date(`${day}T12:00`));
            if (kind) marks.set(date, kind); else marks.delete(date);
        },
    };
}
