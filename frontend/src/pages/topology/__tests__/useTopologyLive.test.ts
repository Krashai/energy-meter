// @vitest-environment jsdom
import { afterEach, expect, it, vi } from 'vitest';
import { act, cleanup, renderHook, waitFor } from '@testing-library/react';
import { useTopologyLive } from '../useTopologyLive';

afterEach(() => { cleanup(); vi.unstubAllGlobals(); vi.useRealTimers(); });

const onUnauthorized = () => {};

// The stream stays open, as the real one does.
const stream = (...messages: object[][]) => new Response(new ReadableStream({
    start(controller) {
        messages.forEach(m => controller.enqueue(new TextEncoder().encode(`data: ${JSON.stringify(m)}\n\n`)));
    },
}));

it('drops the last power of a meter that went silent', async () => {
    const live = [{ meter_id: 1, power_kw: 80, is_stale: false }, { meter_id: 2, power_kw: 50, is_stale: false }];
    const silent = [{ meter_id: 1, power_kw: 0, is_stale: true }, { meter_id: 2, power_kw: 51, is_stale: false }];
    vi.stubGlobal('fetch', vi.fn(async () => stream(live, silent)));

    const { result } = renderHook(() => useTopologyLive('t', onUnauthorized));

    await waitFor(() => expect(result.current.get(2)?.power_kw).toBe(51));
    expect(result.current.has(1)).toBe(false);
});

it('reconnects after an error response, e.g. while the backend restarts', async () => {
    vi.useFakeTimers();
    const fetchMock = vi.fn()
        .mockResolvedValueOnce(new Response('starting', { status: 502 }))
        .mockResolvedValue(stream([{ meter_id: 1, power_kw: 5, is_stale: false }]));
    vi.stubGlobal('fetch', fetchMock);

    const { result } = renderHook(() => useTopologyLive('t', onUnauthorized));
    await act(() => vi.advanceTimersByTimeAsync(5000));

    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(result.current.get(1)?.power_kw).toBe(5);
});
