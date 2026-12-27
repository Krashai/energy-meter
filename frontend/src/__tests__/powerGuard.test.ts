// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from 'vitest';
import { createElement } from 'react';
import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import PowerGuardPage, { PowerGuardLive, verdict } from '../pages/PowerGuardPage';

const LIVE: PowerGuardLive = {
    name: 'Przyłącze', measured_by: ['TR-1', 'TR-2'], limit_kw: 500, window_start: '2026-06-10T10:00:00Z', seconds_remaining: 300,
    silent_meters: [], incomplete: false, current_kw: 560, forecast_kw: 507, level: 'CRITICAL', allowed_kw: 540, shed_kw: 20,
    limit_used_up: false, trajectory: [{ seconds: 0, kw: 0 }, { seconds: 600, kw: 320 }], has_submeters: true, rising: [],
};
const HISTORY = {
    limit_kw: 500, quarters: 100, missing_quarters: 3, peak_kw: 520, peak_start: '2026-06-09T08:00:00Z',
    over_limit: Array.from({ length: 10 }, (_, i) => ({ start: `2026-06-0${(i % 9) + 1}T0${i}:00:00Z`, avg_kw: 510 + i, excess_kw: 10 + i })),
};
const METERS = [
    { id: 1, name: 'TR-1', location: 'Stacja A', is_active: true },
    { id: 2, name: 'Stary', location: '', is_active: false },
];

const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });
const answer = (live: (url: string) => Response | Promise<Response>) => {
    const fetched = vi.fn(async (url: string) => (url.includes('/history') ? json(HISTORY) : live(url)));
    vi.stubGlobal('fetch', fetched);
    return fetched;
};
const show = (onUnauthorized = () => {}) =>
    render(createElement(PowerGuardPage, { token: 't', meters: METERS, onUnauthorized }));

vi.stubGlobal('ResizeObserver', class { observe() {} unobserve() {} disconnect() {} });
afterEach(() => { cleanup(); vi.useRealTimers(); localStorage.clear(); });

describe('verdict', () => {
    it('says how much to shed before an excess', () => {
        const v = verdict(LIVE);
        expect(v.tone).toBe('bad');
        expect(v.advice).toContain('Zmniejsz pobór o 20 kW, czyli poniżej 540 kW');
    });
    it('does not promise a way back once the energy is used up', () => {
        expect(verdict({ ...LIVE, limit_used_up: true, allowed_kw: null, shed_kw: null }).title).toBe('Moc umowna przekroczona');
    });
    it('tells a close forecast from a safe one', () => {
        const close = { ...LIVE, forecast_kw: 480, allowed_kw: 600, shed_kw: 0 };
        expect(verdict(close).tone).toBe('near');
        expect(verdict({ ...close, level: null, forecast_kw: 300 }).tone).toBe('good');
    });
    it('never calls the quarter safe without readings or without a limit', () => {
        expect(verdict({ ...LIVE, silent_meters: ['TR-2'], forecast_kw: null, current_kw: null }).advice).toContain('TR-2');
        expect(verdict({ ...LIVE, limit_kw: null, level: null, allowed_kw: null }).tone).toBe('none');
    });
});

describe('Power Guard page', () => {
    it('shows the forecast, the time left and the quarters over the limit', async () => {
        answer(() => json(LIVE));
        show();
        await screen.findByText('Zanosi się na przekroczenie');
        expect(screen.getByText(/^5:00$|^4:59$/)).toBeTruthy();
        expect(screen.getByText('Przyłącze mierzą: TR-1, TR-2.')).toBeTruthy();
        await screen.findByText('+10,0 kW');
        expect(screen.getAllByRole('row')).toHaveLength(9); // the header and the first 8 of 10
        fireEvent.click(screen.getByText('Pokaż wszystkie (10)'));
        expect(screen.getAllByRole('row')).toHaveLength(11);
    });

    it('asks for the chosen meter, remembers it and leaves out inactive ones', async () => {
        const fetched = answer(() => json(LIVE));
        show();
        await screen.findByText('Zanosi się na przekroczenie');
        expect(screen.queryByText('Stary')).toBeNull();
        fireEvent.change(screen.getByLabelText('Pilnuj'), { target: { value: '1' } });
        await waitFor(() => expect(fetched.mock.calls.some(([url]) => url.endsWith('/power-guard/live?meter_id=1'))).toBe(true));
        expect(localStorage.getItem('em_power_guard_meter')).toBe('1');
    });

    it('goes back to the connection when the remembered meter was deleted', async () => {
        localStorage.setItem('em_power_guard_meter', '77');
        answer((url) => (url.includes('meter_id=77') ? json({}, 404) : json(LIVE)));
        show();
        await screen.findByText('Zanosi się na przekroczenie');
        expect(localStorage.getItem('em_power_guard_meter')).toBeNull();
    });

    it('clears the forecast after 20 s without data', async () => {
        vi.useFakeTimers();
        let down = false;
        answer(() => (down ? json({}, 502) : json(LIVE)));
        show();
        await act(() => vi.advanceTimersByTimeAsync(100));
        expect(screen.getByText('Zanosi się na przekroczenie')).toBeTruthy();
        down = true;
        await act(() => vi.advanceTimersByTimeAsync(12000));
        expect(screen.queryByText('Zanosi się na przekroczenie')).toBeTruthy();
        await act(() => vi.advanceTimersByTimeAsync(15000));
        expect(screen.queryByText('Zanosi się na przekroczenie')).toBeNull();
        expect(screen.getByRole('alert').textContent).toContain('Brak połączenia');
    });

    it('logs out when the session has expired', async () => {
        const out = vi.fn();
        answer(() => json({}, 401));
        show(out);
        await waitFor(() => expect(out).toHaveBeenCalled());
    });
});
