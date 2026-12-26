// @vitest-environment jsdom
// The 30-second refresh replaced a price that was being typed with the saved one.
import { afterEach, expect, it, vi } from 'vitest';
import { createElement } from 'react';
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import App from '../App';

const RESPONSES: Record<string, unknown> = {
    '/auth/me': { id: 1, username: 'admin', full_name: 'Admin', role: 'admin' },
    '/settings': { energy_price_kwh: 1.23 },
};

afterEach(() => { cleanup(); vi.unstubAllGlobals(); vi.useRealTimers(); localStorage.clear(); });

it('keeps the typed price when the data refreshes', async () => {
    vi.useFakeTimers();
    const fetchMock = vi.fn(async (url: string) => {
        const key = Object.keys(RESPONSES).find(path => url.endsWith(path));
        return new Response(JSON.stringify(key ? RESPONSES[key] : []), {
            headers: { 'Content-Type': 'application/json' },
        });
    });
    vi.stubGlobal('fetch', fetchMock);
    vi.stubGlobal('ResizeObserver', class { observe() {} unobserve() {} disconnect() {} });
    localStorage.setItem('em_token', 'test');

    render(createElement(MemoryRouter, null, createElement(App)));
    await act(() => vi.advanceTimersByTimeAsync(100));
    fireEvent.click(screen.getByText('Ustawienia'));
    const price = screen.getByDisplayValue('1.23');
    fireEvent.change(price, { target: { value: '7.77' } });

    const before = fetchMock.mock.calls.length;
    await act(() => vi.advanceTimersByTimeAsync(31000));

    expect(fetchMock.mock.calls.length).toBeGreaterThan(before);
    expect((price as HTMLInputElement).value).toBe('7.77');
});
