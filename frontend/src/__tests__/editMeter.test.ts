// @vitest-environment jsdom
// Editing any field of a switched-off meter silently switched it back on.
import { afterEach, expect, it, vi } from 'vitest';
import { createElement } from 'react';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import App from '../App';

const METER = {
    id: 7, name: 'Hala A', ip_address: '10.0.0.7', location: '', contracted_power_kw: 100,
    modbus_unit_id: 1, modbus_port: 502,
};
const RESPONSES: Record<string, unknown> = {
    '/auth/me': { id: 1, username: 'admin', full_name: 'Admin', role: 'admin' },
    '/meters': [METER],
    '/groups': [],
    '/settings': { energy_price_kwh: 0.85 },
};

afterEach(() => { cleanup(); vi.unstubAllGlobals(); localStorage.clear(); });

it('does not touch is_active when a meter is edited', async () => {
    const fetchMock = vi.fn(async (url: string, _options?: RequestInit) => {
        const key = Object.keys(RESPONSES).find(path => url.endsWith(path));
        return new Response(JSON.stringify(key ? RESPONSES[key] : []), {
            headers: { 'Content-Type': 'application/json' },
        });
    });
    vi.stubGlobal('fetch', fetchMock);
    vi.stubGlobal('alert', () => {});
    vi.stubGlobal('ResizeObserver', class { observe() {} unobserve() {} disconnect() {} });
    localStorage.setItem('em_token', 'test');

    render(createElement(MemoryRouter, null, createElement(App)));
    fireEvent.click(await screen.findByText('Ustawienia'));
    fireEvent.click(screen.getByText('Liczniki'));
    const row = (await screen.findByText('10.0.0.7')).closest('tr')!;
    fireEvent.click(row.querySelectorAll('button')[0]);
    fireEvent.click(screen.getByText(/Zapisz zmiany|Zaktualizuj|Zapisz/i));

    const put = () => fetchMock.mock.calls.find(([, options]) => options?.method === 'PUT');
    await waitFor(() => expect(put()).toBeDefined());
    const body = JSON.parse(put()![1]!.body as string);
    expect(body.name).toBe('Hala A');
    expect('is_active' in body).toBe(false);
});
