// @vitest-environment jsdom
// After two quick clicks a late answer showed the chart of the first meter under the name of
// the second.
import { afterEach, expect, it, vi } from 'vitest';
import { createElement } from 'react';
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';
import TopologyPage from '../pages/TopologyPage';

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
vi.mock('recharts', async () => {
    const { createElement: h } = await import('react');
    const none = () => null;
    return {
        ResponsiveContainer: ({ children }: any) => h('div', null, children),
        LineChart: ({ data }: any) => h('div', { 'data-testid': 'chart' }, data.map((d: any) => d.kw).join()),
        Line: none, XAxis: none, YAxis: none, Tooltip: none, CartesianGrid: none,
    };
});

const RESPONSES: Record<string, unknown> = {
    '/topology/tree': [
        { id: 7, name: 'Hala A', contracted_power_kw: 100, parent_meter_id: null },
        { id: 8, name: 'Hala B', contracted_power_kw: 100, parent_meter_id: null },
    ],
    '/topology/unassigned': { unassigned_count: 0 },
    '/settings': {},
};
const json = (body: unknown) => new Response(JSON.stringify(body), { headers: { 'Content-Type': 'application/json' } });

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

it('shows the chart of the meter selected last', async () => {
    const answer: Record<number, () => void> = {};
    vi.stubGlobal('fetch', vi.fn(async (url: string, options?: RequestInit) => {
        if (url.endsWith('/reports/generate')) {
            const id = JSON.parse(options!.body as string).meter_ids[0];
            return new Promise<Response>(resolve => {
                answer[id] = () => resolve(json({ data: [{ time: '2026-12-26T20:00:00Z', avg_power_kw: id * 10 }] }));
            });
        }
        const key = Object.keys(RESPONSES).find(path => url.endsWith(path));
        return key ? json(RESPONSES[key]) : new Response(new ReadableStream());
    }));
    render(createElement(TopologyPage, { token: 't', currentRate: 0.85, configVersion: 0, onUnauthorized: () => {} }));

    fireEvent.click(await screen.findByText('Hala A'));
    fireEvent.click(screen.getByText('Hala B'));
    await act(async () => { answer[8](); });
    await act(async () => { answer[7](); });

    expect((await screen.findByTestId('chart')).textContent).toBe('80');
});
