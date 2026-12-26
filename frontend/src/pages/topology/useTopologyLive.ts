import { useEffect, useRef, useCallback, useState, startTransition } from 'react';
import { API_BASE } from '../../config';

export interface LiveEvent {
    meter_id: number;
    power_kw: number;
    is_stale: boolean;
    current_hour_kwh: number;
    current_hour_pct: number;
    thd_voltage_l1: number | null;
    thd_voltage_l2: number | null;
    thd_voltage_l3: number | null;
    thd_current_l1: number | null;
    thd_current_l2: number | null;
    thd_current_l3: number | null;
    timestamp: string;
    // EnergyGuard harmonic analysis
    harmonic_alarmed: boolean;
    is_culprit: boolean;
    harmonic_current_a: number | null;
    thd_voltage_avg: number | null;
}

const RECONNECT_BASE_MS = 2000;
const RECONNECT_MAX_MS = 30000;

export function useTopologyLive(token: string, onUnauthorized: () => void): Map<number, LiveEvent> {
    const [liveData, setLiveData] = useState<Map<number, LiveEvent>>(new Map());
    const abortRef = useRef<AbortController | null>(null);
    const retryTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
    const retryDelay = useRef(RECONNECT_BASE_MS);

    const connect = useCallback(async () => {
        if (abortRef.current) abortRef.current.abort();
        const ctrl = new AbortController();
        abortRef.current = ctrl;

        try {
            const res = await fetch(`${API_BASE}/topology/live`, {
                headers: { Authorization: `Bearer ${token}` },
                signal: ctrl.signal,
            });

            if (res.status === 401) { onUnauthorized(); return; }
            if (!res.ok || !res.body) throw new Error(`HTTP ${res.status}`); // retried below

            retryDelay.current = RECONNECT_BASE_MS;

            const reader = res.body.getReader();
            const decoder = new TextDecoder();
            let buf = '';

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;
                buf += decoder.decode(value, { stream: true });

                const lines = buf.split('\n');
                buf = lines.pop() ?? '';

                for (const line of lines) {
                    if (!line.startsWith('data: ')) continue;
                    try {
                        const events: LiveEvent[] = JSON.parse(line.slice(6));
                        startTransition(() => {
                            setLiveData((prev) => {
                                const next = new Map(prev);
                                // A silent meter has no live data: show "no data", not its last power
                                events.forEach((e) => {
                                    if (e.is_stale) next.delete(e.meter_id);
                                    else next.set(e.meter_id, e);
                                });
                                return next;
                            });
                        });
                    } catch {
                        // malformed JSON — skip
                    }
                }
            }
        } catch (err: unknown) {
            if (err instanceof Error && err.name === 'AbortError') return;
        }

        // Reconnect with exponential backoff (only if not manually aborted)
        if (!ctrl.signal.aborted) {
            retryDelay.current = Math.min(retryDelay.current * 2, RECONNECT_MAX_MS);
            retryTimer.current = setTimeout(connect, retryDelay.current);
        }
    }, [token, onUnauthorized]);

    useEffect(() => {
        connect();
        return () => {
            abortRef.current?.abort();
            if (retryTimer.current) clearTimeout(retryTimer.current);
        };
    }, [connect]);

    return liveData;
}
