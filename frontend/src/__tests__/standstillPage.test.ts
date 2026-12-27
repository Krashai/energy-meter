// @vitest-environment jsdom
// The standstill page against the demo backend, which answers like the real one.
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { createElement } from 'react';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { createDemoApi } from '../../demo/api';
import { API_BASE } from '../config';
import StandstillPage from '../pages/StandstillPage';

let calls: string[];

beforeEach(() => {
    const api = createDemoApi(() => Date.parse('2026-12-26T12:00:00Z'));
    calls = [];
    vi.stubGlobal('ResizeObserver', class { observe() {} unobserve() {} disconnect() {} });
    vi.stubGlobal('fetch', vi.fn((url: string, init?: RequestInit) => {
        calls.push(`${init?.method ?? 'GET'} ${url.slice(API_BASE.length)}`);
        return api(url.slice(API_BASE.length), init);
    }));
});
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

const open = (isAdmin = true, onUnauthorized = () => {}) =>
    render(createElement(StandstillPage, { token: 't', isAdmin, onUnauthorized }));

it('names what was left on and puts it first', async () => {
    open();
    expect((await screen.findByText(/^Więcej niż zwykle:/)).textContent).toContain('Linia pakowania (+');
    const rows = within(screen.getByRole('table')).getAllByRole('row').slice(1);
    const warned = rows.map((r) => within(r).queryByLabelText('więcej niż zwykle') !== null);
    expect(warned[0]).toBe(true);
    expect(warned).toEqual([...warned].sort((a, b) => Number(b) - Number(a)));
});

it('marks the weekend as production and back', async () => {
    open();
    fireEvent.click(await screen.findByText('Była produkcja'));
    await screen.findByText('Weekend z produkcją');
    expect(screen.queryByLabelText('więcej niż zwykle')).toBeNull();
    fireEvent.click(screen.getByText('Rozpoznaj automatycznie'));
    await screen.findByRole('heading', { name: 'Postój' });
});

it('steps to earlier weekends and back, not into the future', async () => {
    open();
    expect((await screen.findByLabelText('Późniejszy weekend') as HTMLButtonElement).disabled).toBe(true);
    fireEvent.click(screen.getByLabelText('Wcześniejszy weekend'));
    await waitFor(() => expect((screen.getByLabelText('Późniejszy weekend') as HTMLButtonElement).disabled).toBe(false));
    expect(calls).toContain('GET /reports/standstill?weekend=2026-12-11');
});

it('saves changed hours and recalculates', async () => {
    open();
    fireEvent.click(await screen.findByText('Godziny postoju'));
    fireEvent.change(screen.getByLabelText('Dzień początku'), { target: { value: '5' } });
    fireEvent.click(screen.getByText('Zapisz godziny'));
    await waitFor(() => expect(screen.queryByText('Zapisz godziny')).toBeNull());
    await screen.findByText(/19 grudnia/);
});

it('gives an observer no buttons that change anything', async () => {
    open(false);
    await screen.findByRole('heading', { name: 'Postój' });
    expect(screen.queryByText('Była produkcja')).toBeNull();
    expect(screen.queryByText('Godziny postoju')).toBeNull();
});

it('logs out when the session ended and reports other failures', async () => {
    const onUnauthorized = vi.fn();
    vi.stubGlobal('fetch', vi.fn(async () => new Response('', { status: 401 })));
    open(true, onUnauthorized);
    await waitFor(() => expect(onUnauthorized).toHaveBeenCalled());
    expect((await screen.findByRole('alert')).textContent).toContain('Nie udało się pobrać raportu');
});
