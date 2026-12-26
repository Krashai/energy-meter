// @vitest-environment jsdom
// The open topology page ignored a new hierarchy and a deleted meter until it was reloaded.
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { createElement } from 'react';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import App from '../App';

// The real graph needs a layout engine, which jsdom does not have.
vi.mock('reactflow', async () => {
    const { createElement: h, useState } = await import('react');
    const useItems = (initial: unknown[]) => { const [v, set] = useState(initial); return [v, set, () => {}]; };
    return {
        default: ({ nodes, edges, onNodeClick }: any) => h('div', { 'data-testid': 'graph', 'data-edges': edges.length },
            nodes.map((n: any) => h('button', { key: n.id, onClick: (e: unknown) => onNodeClick(e, n) }, n.data.name))),
        Background: () => null, Controls: () => null, MiniMap: () => null, Handle: () => null,
        Position: {}, useNodesState: useItems, useEdgesState: useItems,
    };
});

const meter = (id: number, name: string) => ({
    id, name, ip_address: `10.0.0.${id}`, location: '', contracted_power_kw: 100,
    modbus_unit_id: 1, modbus_port: 502, parent_meter_id: null as number | null,
});
let meters = [meter(7, 'Hala A'), meter(8, 'Hala B')];

const json = (body: unknown) => new Response(JSON.stringify(body), { headers: { 'Content-Type': 'application/json' } });

beforeEach(() => {
    meters = [meter(7, 'Hala A'), meter(8, 'Hala B')];
    vi.stubGlobal('alert', () => {});
    vi.stubGlobal('confirm', () => true);
    vi.stubGlobal('ResizeObserver', class { observe() {} unobserve() {} disconnect() {} });
    vi.stubGlobal('fetch', vi.fn(async (url: string, options?: RequestInit) => {
        const id = Number(url.split('/').pop());
        if (options?.method === 'PUT') {
            meters = meters.map(m => (m.id === id ? { ...m, ...JSON.parse(options.body as string) } : m));
            return json({});
        }
        if (options?.method === 'DELETE') {
            meters = meters.filter(m => m.id !== id);
            return new Response(null, { status: 204 });
        }
        if (url.endsWith('/auth/me')) return json({ id: 1, username: 'admin', full_name: 'Admin', role: 'admin' });
        if (url.endsWith('/settings')) return json({ energy_price_kwh: 0.85 });
        if (url.endsWith('/topology/unassigned')) return json({ unassigned_count: 0 });
        if (url.endsWith('/topology/live')) return new Response(new ReadableStream());
        if (url.endsWith('/topology/tree') || url.endsWith('/meters')) return json(meters);
        return json([]);
    }));
    localStorage.setItem('em_token', 'test');
});
afterEach(() => { cleanup(); vi.unstubAllGlobals(); localStorage.clear(); });

const openMeterSettings = async () => {
    render(createElement(MemoryRouter, { initialEntries: ['/topology'] }, createElement(App)));
    await waitFor(() => expect(screen.getByTestId('graph').children.length).toBe(2));
    fireEvent.click(screen.getByText('Ustawienia'));
    fireEvent.click(screen.getByText('Liczniki'));
    return (await screen.findByText('10.0.0.8')).closest('tr')!.querySelectorAll('button');
};

it('draws the hierarchy saved in the settings', async () => {
    const [edit] = await openMeterSettings();
    expect(screen.getByTestId('graph').dataset.edges).toBe('0');
    fireEvent.click(edit);
    const parent = screen.getByText('Brak (korzeń / transformator)').closest('select')!;
    fireEvent.change(parent, { target: { value: '7' } });
    fireEvent.click(screen.getByText('Zapisz zmiany'));
    await waitFor(() => expect(screen.getByTestId('graph').dataset.edges).toBe('1'));
});

it('removes a deleted meter', async () => {
    const [, remove] = await openMeterSettings();
    fireEvent.click(remove);
    await waitFor(() => expect(screen.getByTestId('graph').children.length).toBe(1));
});
