// @vitest-environment jsdom
// Selecting a meter made the topology page render again and again without end.
import { afterEach, expect, it, vi } from 'vitest';
import { createElement } from 'react';
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';
import TopologyPage from '../pages/TopologyPage';

let renders = 0;

// The real graph needs a layout engine, which jsdom does not have.
vi.mock('reactflow', async () => {
    const { createElement: h, useState } = await import('react');
    const useItems = (initial: unknown[]) => { const [v, set] = useState(initial); return [v, set, () => {}]; };
    return {
        default: ({ nodes, onNodeClick }: any) => {
            if (++renders > 200) throw new Error('endless rendering');
            return h('div', null, nodes.map((n: any) =>
                h('button', { key: n.id, onClick: (e: unknown) => onNodeClick(e, n) }, n.data.name)));
        },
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

it('settles after a meter is selected', async () => {
    vi.stubGlobal('fetch', vi.fn(async (url: string) => {
        const key = Object.keys(RESPONSES).find(path => url.endsWith(path));
        return key
            ? new Response(JSON.stringify(RESPONSES[key]), { headers: { 'Content-Type': 'application/json' } })
            : new Response(new ReadableStream());
    }));
    render(createElement(TopologyPage, { token: 't', currentRate: 0.85, configVersion: 0, onUnauthorized: () => {} }));
    fireEvent.click(await screen.findByText('Hala A'));
    await act(() => new Promise(resolve => setTimeout(resolve, 200)));
    expect(renders).toBeLessThan(50);
});
