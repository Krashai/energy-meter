// @vitest-environment jsdom
// Clicking a meter asked for a report with price 0, which the API rejects with a 422,
// so the chart of the last hour was always empty.
import { afterEach, expect, it, vi } from 'vitest';
import { createElement } from 'react';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import TopologyPage from '../pages/TopologyPage';

// The real graph needs a layout engine, which jsdom does not have.
vi.mock('reactflow', async () => {
    const { createElement: h, useState } = await import('react');
    const useItems = (initial: unknown[]) => { const [v, set] = useState(initial); return [v, set, () => {}]; };
    return {
        default: ({ nodes, onNodeClick }: any) => h('div', null, nodes.map((n: any) =>
            h('button', { key: n.id, onClick: (e: unknown) => onNodeClick(e, n) }, n.data.name))),
        Background: () => null, Controls: () => null, MiniMap: () => null, Handle: () => null,
        Position: {}, useNodesState: useItems, useEdgesState: useItems,
    };
});

const RESPONSES: Record<string, unknown> = {
    '/topology/tree': [{ id: 7, name: 'Hala A', contracted_power_kw: 100, parent_meter_id: null }],
    '/topology/unassigned': { unassigned_count: 0 },
    '/settings': {},
    '/reports/generate': { data: [] },
};

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

it('asks for the history with the real energy price', async () => {
    const fetchMock = vi.fn(async (url: string, _options?: RequestInit) => {
        const key = Object.keys(RESPONSES).find(path => url.endsWith(path));
        return key
            ? new Response(JSON.stringify(RESPONSES[key]), { headers: { 'Content-Type': 'application/json' } })
            : new Response(new ReadableStream());
    });
    vi.stubGlobal('fetch', fetchMock);
    vi.stubGlobal('ResizeObserver', class { observe() {} unobserve() {} disconnect() {} });

    render(createElement(TopologyPage, { token: 't', currentRate: 0.85, configVersion: 0, onUnauthorized: () => {} }));
    fireEvent.click(await screen.findByText('Hala A'));

    await waitFor(() => expect(fetchMock.mock.calls.some(([url]) => url.endsWith('/reports/generate'))).toBe(true));
    const [, options] = fetchMock.mock.calls.find(([url]) => url.endsWith('/reports/generate'))!;
    expect(JSON.parse(options!.body as string).rate_pln_per_kwh).toBe(0.85);
});
