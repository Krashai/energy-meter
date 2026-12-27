// @vitest-environment jsdom
// The navbar shows only the main pages; the other ones are in the "Więcej" menu.
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { createElement } from 'react';
import { act, cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import App from '../App';

const MORE = ['Strażnik', 'Rozliczenia', 'Postoje', 'Rozruch', 'Dziennik', 'Topografia'];

beforeEach(() => {
    vi.stubGlobal('ResizeObserver', class { observe() {} unobserve() {} disconnect() {} });
    vi.stubGlobal('fetch', vi.fn(async (url: string) =>
        new Response(url.endsWith('/settings') ? '{"energy_price_kwh":1}' : '[]', { headers: { 'Content-Type': 'application/json' } })));
    localStorage.setItem('em_token', 'test');
});
afterEach(() => { cleanup(); vi.unstubAllGlobals(); localStorage.clear(); });

const open = async (path = '/') => {
    render(createElement(MemoryRouter, { initialEntries: [path] }, createElement(App)));
    await act(async () => {});
    return within(screen.getByRole('navigation'));
};
const links = (nav: Awaited<ReturnType<typeof open>>) =>
    nav.getAllByRole('link').map((link: HTMLElement) => link.textContent);

it('keeps the advanced pages in the menu until it is opened', async () => {
    const nav = await open();
    expect(links(nav)).toEqual(['Panel Główny', 'Raporty']);

    fireEvent.click(nav.getByRole('button', { name: 'Więcej' }));
    expect(links(nav)).toEqual(['Panel Główny', 'Raporty', ...MORE]);
});

it('opens the chosen page and closes the menu', async () => {
    const nav = await open();
    fireEvent.click(nav.getByRole('button', { name: 'Więcej' }));
    fireEvent.click(nav.getByRole('link', { name: 'Dziennik' }));
    await act(async () => {});
    expect(links(nav)).toEqual(['Panel Główny', 'Raporty']);

    fireEvent.click(nav.getByRole('button', { name: 'Więcej' }));
    expect(nav.getByRole('link', { name: 'Dziennik' }).getAttribute('aria-current')).toBe('page');
});

it('closes on Escape and on a press outside, also where the page stops the event', async () => {
    const nav = await open();
    const more = nav.getByRole('button', { name: 'Więcej' });

    fireEvent.click(more);
    fireEvent.keyDown(document.body, { key: 'Escape' });
    expect(more.getAttribute('aria-expanded')).toBe('false');
    expect(document.activeElement).toBe(more);

    fireEvent.click(more);
    const main = screen.getByRole('main');
    main.addEventListener('pointerdown', e => e.stopPropagation());
    fireEvent.pointerDown(main);
    expect(more.getAttribute('aria-expanded')).toBe('false');
});
