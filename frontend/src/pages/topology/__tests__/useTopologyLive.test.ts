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

    await waitFor(() => expect(result.current.liveData.get(2)?.power_kw).toBe(51));
    expect(result.current.liveData.has(1)).toBe(false);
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
    expect(result.current.liveData.get(1)?.power_kw).toBe(5);
});

// A real stream fails when its request is aborted; close() ends it as a stopped server does.
const abortableStream = (signal: AbortSignal, message: object[]) => {
    let close = () => {};
    const response = new Response(new ReadableStream({
        start(controller) {
            controller.enqueue(new TextEncoder().encode(`data: ${JSON.stringify(message)}\n\n`));
            close = () => controller.close();
            signal.addEventListener('abort', () => controller.error(new DOMException('aborted', 'AbortError')));
        },
    }));
    return { response, close: () => close() };
};
const reading = [{ meter_id: 1, power_kw: 99, is_stale: false }];

it('does not show the last values as live after the stream ends, and recovers', async () => {
    vi.useFakeTimers();
    let close = () => {};
    vi.stubGlobal('fetch', vi.fn(async (_url: string, { signal }: { signal: AbortSignal }) => {
        const s = abortableStream(signal, reading);
        close = s.close;
        return s.response;
    }));
    const { result } = renderHook(() => useTopologyLive('t', onUnauthorized));
    await act(() => vi.advanceTimersByTimeAsync(100));
    expect(result.current.liveData.size).toBe(1);
    expect(result.current.connectionLost).toBe(false);

    await act(async () => { close(); await vi.advanceTimersByTimeAsync(100); });
    expect(result.current.liveData.size).toBe(0);
    expect(result.current.connectionLost).toBe(true);

    await act(() => vi.advanceTimersByTimeAsync(5000));
    expect(result.current.liveData.size).toBe(1);
    expect(result.current.connectionLost).toBe(false);
});

it('notices an open stream that stopped sending data, e.g. without a database', async () => {
    vi.useFakeTimers();
    const fetchMock = vi.fn(async (_url: string, { signal }: { signal: AbortSignal }) =>
        abortableStream(signal, reading).response);
    vi.stubGlobal('fetch', fetchMock);
    const { result } = renderHook(() => useTopologyLive('t', onUnauthorized));
    await act(() => vi.advanceTimersByTimeAsync(15000));
    expect(result.current.connectionLost).toBe(false);

    await act(() => vi.advanceTimersByTimeAsync(6000));
    expect(result.current.liveData.size).toBe(0);
    expect(result.current.connectionLost).toBe(true);

    await act(() => vi.advanceTimersByTimeAsync(5000)); // retried
    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(result.current.connectionLost).toBe(false);
});
