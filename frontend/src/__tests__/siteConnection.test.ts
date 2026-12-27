// @vitest-environment jsdom
// The contracted power and the meters of the whole site are saved together.
import { afterEach, expect, it, vi } from 'vitest';
import { createElement } from 'react';
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import App from '../App';

const RESPONSES: Record<string, unknown> = {
    '/auth/me': { id: 1, username: 'admin', full_name: 'Admin', role: 'admin' },
    '/settings': { energy_price_kwh: 1.23, site_contracted_power_kw: 400, site_meter_ids: [1] },
    '/meters': [
        { id: 1, name: 'TR-1', ip_address: '10.0.0.1', location: '', contracted_power_kw: 1 },
        { id: 2, name: 'TR-2', ip_address: '10.0.0.2', location: '', contracted_power_kw: 1 },
    ],
};

afterEach(() => { cleanup(); vi.unstubAllGlobals(); localStorage.clear(); });

it('saves the contracted power and the chosen meters', async () => {
    const saved: unknown[] = [];
    vi.stubGlobal('alert', vi.fn());
    vi.stubGlobal('ResizeObserver', class { observe() {} unobserve() {} disconnect() {} });
    vi.stubGlobal('fetch', vi.fn(async (url: string, init?: RequestInit) => {
        if (init?.method === 'PUT') {
            saved.push(JSON.parse(String(init.body)));
            return new Response(null, { status: 204 });
        }
        const key = Object.keys(RESPONSES).find(path => url.endsWith(path));
        return new Response(JSON.stringify(key ? RESPONSES[key] : []), { headers: { 'Content-Type': 'application/json' } });
    }));
    localStorage.setItem('em_token', 'test');

    render(createElement(MemoryRouter, null, createElement(App)));
    await act(() => new Promise(resolve => setTimeout(resolve, 50)));
    fireEvent.click(screen.getByText('Ustawienia'));
    const power = screen.getByLabelText('Moc umowna przyłącza (kW)') as HTMLInputElement;
    expect(power.value).toBe('400');
    expect((screen.getByRole('checkbox', { name: 'TR-1' }) as HTMLInputElement).checked).toBe(true);

    fireEvent.change(power, { target: { value: '650' } });
    fireEvent.click(screen.getByRole('checkbox', { name: 'TR-2' }));
    fireEvent.click(screen.getByText('Zapisz przyłącze'));
    await act(async () => {});

    expect(saved).toEqual([{ site_contracted_power_kw: 650, site_meter_ids: [1, 2] }]);
});
