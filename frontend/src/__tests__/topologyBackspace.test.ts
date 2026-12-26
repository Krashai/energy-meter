// @vitest-environment jsdom
// Backspace took the selected meter off the diagram until the page was reloaded.
import { afterEach, expect, it, vi } from 'vitest';
import { createElement } from 'react';
import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import TopologyPage from '../pages/TopologyPage';

const RESPONSES: Record<string, unknown> = {
    '/topology/tree': [{ id: 7, name: 'Hala A', contracted_power_kw: 100, parent_meter_id: null }],
    '/topology/unassigned': { unassigned_count: 0 },
    '/settings': {},
    '/reports/generate': { data: [] },
};

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

// This one runs the real graph library, because the key is handled there.
it('keeps the selected meter on the diagram', async () => {
    vi.stubGlobal('ResizeObserver', class { observe() {} unobserve() {} disconnect() {} });
    vi.stubGlobal('fetch', vi.fn(async (url: string) => {
        const key = Object.keys(RESPONSES).find(path => url.endsWith(path));
        return key
            ? new Response(JSON.stringify(RESPONSES[key]), { headers: { 'Content-Type': 'application/json' } })
            : new Response(new ReadableStream());
    }));
    render(createElement(TopologyPage, { token: 't', currentRate: 0.85, configVersion: 0, onUnauthorized: () => {} }));

    const node = (await screen.findByTestId('meter-node-Hala A')).closest('.react-flow__node')!;
    fireEvent.keyDown(node, { key: 'Enter' }); // selects it, like a mouse press in a browser
    fireEvent.keyUp(node, { key: 'Enter' });
    await waitFor(() => expect(node.classList.contains('selected')).toBe(true));
    await act(async () => { fireEvent.keyDown(node, { key: 'Backspace', code: 'Backspace' }); });
    await act(() => new Promise(resolve => setTimeout(resolve, 100)));

    expect(screen.queryByTestId('meter-node-Hala A')).not.toBeNull();
});
