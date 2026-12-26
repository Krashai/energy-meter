// @vitest-environment jsdom
// Deleting a meter cascades to its measurements in the database, but the
// confirmation used to promise that historical data would be kept.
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

it('warns that history is deleted and does nothing when cancelled', async () => {
    const fetchMock = vi.fn(async (url: string, _options?: RequestInit) => {
        const key = Object.keys(RESPONSES).find(path => url.endsWith(path));
        return new Response(JSON.stringify(key ? RESPONSES[key] : []), {
            headers: { 'Content-Type': 'application/json' },
        });
    });
    const confirmMock = vi.fn((_message: string) => false);
    vi.stubGlobal('fetch', fetchMock);
    vi.stubGlobal('confirm', confirmMock);
    vi.stubGlobal('ResizeObserver', class { observe() {} unobserve() {} disconnect() {} });
    localStorage.setItem('em_token', 'test');

    render(createElement(MemoryRouter, null, createElement(App)));
    fireEvent.click(await screen.findByText('Ustawienia'));
    fireEvent.click(screen.getByText('Liczniki'));
    const row = (await screen.findByText('10.0.0.7')).closest('tr')!;
    const buttons = row.querySelectorAll('button');
    fireEvent.click(buttons[buttons.length - 1]);

    await waitFor(() => expect(confirmMock).toHaveBeenCalledOnce());
    expect(confirmMock.mock.calls[0][0]).toMatch(/historyczne.*trwale usunięte/);
    expect(fetchMock.mock.calls.some(([, options]) => options?.method === 'DELETE')).toBe(false);
});
