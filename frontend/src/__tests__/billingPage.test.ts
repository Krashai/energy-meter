// @vitest-environment jsdom
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { createElement } from 'react';
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';
import BillingPage from '../pages/BillingPage';

const STATEMENT = {
    in_progress: false, has_data: true, quarters: 2880, incomplete_quarters: 0,
    energy_kwh: 123456.4, rate_pln_per_kwh: 0.85, cost_pln: 104937.94,
    contracted_power_kw: 400, peak_kw: 412.3, peak_time: '2026-11-12T09:15:00Z',
    excess: { quarters: 3, max_kw: 12.3, charged_kw: 20.5 },
    inductive_kvarh: 60000, capacitive_kvarh: 120, tg_phi: 0.486, tg_phi_limit: 0.4, inductive_excess_kvarh: 10617.4,
    standstill: { count: 4, production_count: 1, energy_kwh: 9000, cost_pln: 7650, share_pct: 7.3 },
    meters: [{ meter_id: 1, name: 'TR-1', energy_kwh: 123456.4 }],
};
let asked: string[];
let answer: () => Response;

beforeEach(() => {
    vi.useFakeTimers({ now: new Date('2026-12-27T10:00:00'), toFake: ['Date'] });
    asked = [];
    answer = () => new Response(JSON.stringify(STATEMENT));
    vi.stubGlobal('fetch', vi.fn(async (url: string) => { asked.push(url); return answer(); }));
});
afterEach(() => { cleanup(); vi.unstubAllGlobals(); vi.useRealTimers(); });

const show = async (onUnauthorized = () => {}) => {
    const { container } = render(createElement(BillingPage, { token: 't', onUnauthorized }));
    await act(async () => {});
    return () => container.textContent!.replace(/\s/g, ' ');
};

it('opens with last month and shows what the invoice lists', async () => {
    const text = await show();
    expect(asked).toEqual(['/reports/monthly?month=2026-11']);
    expect(text()).toContain('listopad 2026');
    for (const part of ['123 456 kWh', '104 937,94 zł', '412,3 kW', '12 listopada, 10:15–10:30', '103% mocy umownej', '20,5 kW', '0,49', '10 617 kvarh', '7,3%']) {
        expect(text()).toContain(part);
    }
});

it('goes to the current month and no further', async () => {
    await show();
    fireEvent.click(screen.getByLabelText('Następny miesiąc'));
    await act(async () => {});
    expect(asked.at(-1)).toContain('month=2026-12');
    expect((screen.getByLabelText('Następny miesiąc') as HTMLButtonElement).disabled).toBe(true);
});

it('says what is missing instead of showing zeros', async () => {
    answer = () => new Response(JSON.stringify({
        ...STATEMENT, contracted_power_kw: null, excess: null, inductive_kvarh: null, tg_phi: null,
        inductive_excess_kvarh: null, incomplete_quarters: 12,
        meters: [...STATEMENT.meters, { meter_id: 2, name: 'TR-2', energy_kwh: null }],
    }));
    const text = await show();
    expect(text()).toContain('nie wpisano');
    expect(text()).toContain('Bez odczytów w tym miesiącu: TR-2.');
    expect(text()).toContain('12 z 2880 kwadransów'.replace('2880', (2880).toLocaleString('pl-PL', { useGrouping: true }).replace(/\s/g, ' ')));
    expect(text()).toContain('tg φBez opłat do 0,4, chyba że umowa podaje mniejbrak danych');
});

it('reports a month without readings, a failure and an expired login', async () => {
    answer = () => new Response(JSON.stringify({ ...STATEMENT, has_data: false }));
    expect((await show())()).toContain('Brak odczytów');
    cleanup();
    answer = () => new Response('{}', { status: 500 });
    expect((await show())()).toContain('Nie udało się pobrać zestawienia');
    cleanup();
    answer = () => new Response('{}', { status: 401 });
    const onUnauthorized = vi.fn();
    await show(onUnauthorized);
    expect(onUnauthorized).toHaveBeenCalled();
});
