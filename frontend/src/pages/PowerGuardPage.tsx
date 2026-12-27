import React, { useCallback, useEffect, useState } from 'react';
import { AlertTriangle, CheckCircle2, Gauge, History, Info, TrendingUp, WifiOff } from 'lucide-react';
import { CartesianGrid, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { API_BASE } from '../config';

const REFRESH_MS = 5000;
const HISTORY_REFRESH_MS = 60000;
// The same limit as for the other live views: older values must not pass for current ones
const DATA_TIMEOUT_MS = 20000;
const QUARTER_SECONDS = 900;
const SHORT_LIST = 8;
const METER_KEY = 'em_power_guard_meter';

interface Meter {
    id: number;
    name: string;
    location: string;
    is_active?: boolean;
}

export interface PowerGuardLive {
    name: string;
    measured_by: string[];
    limit_kw: number | null;
    window_start: string;
    seconds_remaining: number;
    silent_meters: string[];
    incomplete: boolean;
    current_kw: number | null;
    forecast_kw: number | null;
    level: 'WARNING' | 'CRITICAL' | null;
    allowed_kw: number | null;
    shed_kw: number | null;
    limit_used_up: boolean;
    trajectory: { seconds: number; kw: number }[];
    has_submeters: boolean;
    rising: { meter_id: number; name: string; location: string | null; rise_kw: number; current_kw: number | null; unmetered: boolean }[];
}

interface PowerGuardHistory {
    limit_kw: number | null;
    quarters: number;
    missing_quarters: number;
    peak_kw: number | null;
    peak_start: string | null;
    over_limit: { start: string; avg_kw: number; excess_kw: number }[];
}

interface PowerGuardPageProps {
    token: string;
    meters: Meter[];
    onUnauthorized: () => void;
}

const kw = (value: number, digits = 0) =>
    value.toLocaleString('pl-PL', { minimumFractionDigits: digits, maximumFractionDigits: digits });
const clock = (seconds: number) => `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`;
const hour = (date: Date) => date.toLocaleTimeString('pl-PL', { hour: '2-digit', minute: '2-digit' });
const quarter = (start: string) => {
    const from = new Date(start);
    return `${hour(from)}–${hour(new Date(from.getTime() + QUARTER_SECONDS * 1000))}`;
};
const day = (start: string) =>
    new Date(start).toLocaleDateString('pl-PL', { weekday: 'short', day: '2-digit', month: '2-digit' });

/** What the screen says first: how the quarter will close and what to do about it. */
export function verdict(live: PowerGuardLive) {
    const { limit_kw: limit, forecast_kw: forecast, current_kw: current } = live;
    if (live.silent_meters.length > 0 || forecast === null || current === null) {
        return {
            tone: 'none' as const, title: 'Brak prognozy',
            advice: `Nie odpowiada: ${live.silent_meters.join(', ')}. Bez tych odczytów prognoza byłaby zaniżona.`,
        };
    }
    if (limit === null) {
        return {
            tone: 'none' as const, title: 'Nie wpisano mocy umownej',
            advice: 'Wpisz moc umowną przyłącza w Ustawienia, zakładka Ogólne. Wtedy strażnik porówna z nią prognozę.',
        };
    }
    if (live.limit_used_up) {
        return {
            tone: 'bad' as const, title: 'Moc umowna przekroczona',
            advice: 'Energia na ten kwadrans jest już zużyta. Ograniczenie poboru zmniejszy przekroczenie, ale go nie cofnie.',
        };
    }
    const allowed = live.allowed_kw;
    if (forecast > limit) {
        return {
            tone: 'bad' as const, title: 'Zanosi się na przekroczenie',
            advice: allowed !== null && live.shed_kw
                ? `Zmniejsz pobór o ${kw(Math.ceil(live.shed_kw))} kW, czyli poniżej ${kw(Math.floor(allowed))} kW, i utrzymaj go do końca kwadransa.`
                : 'Kwadrans właśnie się kończy.',
        };
    }
    const room = allowed !== null && allowed > current
        ? `Do końca kwadransa możesz pobierać średnio do ${kw(Math.floor(allowed))} kW.` : '';
    if (live.level) return { tone: 'near' as const, title: 'Blisko mocy umownej', advice: room };
    return { tone: 'good' as const, title: 'W granicach mocy umownej', advice: room };
}

const TONES = {
    good: { card: 'border-emerald-100 bg-emerald-50 text-emerald-700', icon: CheckCircle2 },
    near: { card: 'border-amber-200 bg-amber-50 text-amber-800', icon: AlertTriangle },
    bad: { card: 'border-rose-200 bg-rose-50 text-rose-700', icon: AlertTriangle },
    none: { card: 'border-slate-200 bg-slate-50 text-slate-600', icon: Info },
};

const cardCls = 'bg-white rounded-[2.5rem] border border-slate-100 shadow-sm p-8';
const captionCls = 'text-[10px] font-black uppercase tracking-widest text-slate-500';

const CardTitle: React.FC<{ icon: React.ElementType; children: React.ReactNode }> = ({ icon: Icon, children }) => (
    <h2 className="flex items-center gap-2 text-sm font-black tracking-tight text-slate-900">
        <Icon size={15} className="text-slate-400" /> {children}
    </h2>
);

const Figure: React.FC<{ label: string; value: string; unit?: string }> = ({ label, value, unit }) => (
    <div>
        <p className={captionCls}>{label}</p>
        <p className="mt-1 text-2xl font-black font-mono tracking-tighter tabular-nums text-slate-900">
            {value}{unit && <span className="ml-1 text-xs font-bold text-slate-400">{unit}</span>}
        </p>
    </div>
);

const QuarterChart: React.FC<{ live: PowerGuardLive }> = ({ live }) => {
    const last = live.trajectory[live.trajectory.length - 1];
    if (!last || live.forecast_kw === null) return null;
    const data: { seconds: number; used?: number; forecast?: number }[] =
        live.trajectory.map((p) => ({ seconds: p.seconds, used: p.kw }));
    data[data.length - 1].forecast = last.kw;
    data.push({ seconds: QUARTER_SECONDS, forecast: live.forecast_kw });
    // Round values on the axis, with some room above the highest line
    const top = Math.max(live.forecast_kw, live.limit_kw ?? 0) * 1.05 || 1;
    const power = 10 ** Math.floor(Math.log10(top / 4));
    const step = [1, 2, 5, 10].map((n) => n * power).find((s) => top / s <= 5) ?? top;
    const ticks = Array.from({ length: Math.ceil(top / step) + 1 }, (_, i) => i * step);
    const start = new Date(live.window_start).getTime();
    const time = (seconds: number) => hour(new Date(start + seconds * 1000));

    return (
        <>
            <div className="flex flex-wrap gap-x-5 gap-y-1 mt-3 text-xs font-semibold text-slate-600">
                <span className="flex items-center gap-2"><span className="w-5 border-t-2 border-blue-500" />Zużyte do tej pory</span>
                <span className="flex items-center gap-2"><span className="w-5 border-t-2 border-dashed border-blue-500" />Prognoza przy obecnym poborze</span>
                {live.limit_kw !== null && <span className="flex items-center gap-2"><span className="w-5 border-t-2 border-rose-600" />Moc umowna</span>}
            </div>
            <div className="mt-4 h-64" role="img"
                aria-label={`Prognoza średniej mocy kwadransa: ${kw(live.forecast_kw)} kW${live.limit_kw === null ? '' : `, moc umowna: ${kw(live.limit_kw)} kW`}`}>
                <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={data} margin={{ top: 8, right: 16, bottom: 0, left: 0 }}>
                        <CartesianGrid stroke="#f1f5f9" vertical={false} />
                        <XAxis dataKey="seconds" type="number" domain={[0, QUARTER_SECONDS]} ticks={[0, 300, 600, 900]} tickFormatter={time}
                            tick={{ fontSize: 11, fontWeight: 600, fill: '#64748b' }} axisLine={{ stroke: '#e2e8f0' }} tickLine={false} />
                        <YAxis domain={[0, ticks[ticks.length - 1]]} ticks={ticks} tickFormatter={(v: number) => kw(v, step < 1 ? 1 : 0)} width={48}
                            tick={{ fontSize: 11, fontWeight: 600, fill: '#64748b' }} axisLine={false} tickLine={false} />
                        <Tooltip labelFormatter={(s: number) => time(s)}
                            formatter={(value: number, name: string) => [`${kw(value)} kW`, name]}
                            contentStyle={{ borderRadius: '0.75rem', border: '1px solid #e2e8f0', fontSize: 12, fontWeight: 600 }} />
                        {live.limit_kw !== null && <ReferenceLine y={live.limit_kw} stroke="#e11d48" strokeWidth={2} />}
                        <Line dataKey="used" name="Zużyte do tej pory" type="linear" stroke="#3b82f6" strokeWidth={2} dot={false} isAnimationActive={false} />
                        <Line dataKey="forecast" name="Prognoza" type="linear" stroke="#3b82f6" strokeWidth={2} strokeDasharray="6 5" dot={false} isAnimationActive={false} />
                    </LineChart>
                </ResponsiveContainer>
            </div>
            <p className="mt-3 text-xs text-slate-500">Zużyta energia przeliczona na średnią moc całego kwadransa, w kW.</p>
        </>
    );
};

const PowerGuardPage: React.FC<PowerGuardPageProps> = ({ token, meters, onUnauthorized }) => {
    const [meterId, setMeterId] = useState(() => localStorage.getItem(METER_KEY) ?? '');
    const [live, setLive] = useState<PowerGuardLive | null>(null);
    const [endsAt, setEndsAt] = useState(0);
    const [now, setNow] = useState(Date.now());
    const [liveError, setLiveError] = useState<string | null>(null);
    const [month, setMonth] = useState(0); // months back
    const [history, setHistory] = useState<PowerGuardHistory | null>(null);
    const [historyError, setHistoryError] = useState(false);
    const [showAll, setShowAll] = useState(false);

    const active = meters.filter((m) => m.is_active !== false);
    const monthStart = new Date(new Date(now).getFullYear(), new Date(now).getMonth() - month, 1);
    const monthKey = monthStart.getTime();

    const choose = useCallback((id: string) => {
        if (id) localStorage.setItem(METER_KEY, id); else localStorage.removeItem(METER_KEY);
        setMeterId(id);
        setShowAll(false);
    }, []);

    const query = useCallback(async <T,>(url: string, signal: AbortSignal): Promise<T> => {
        const res = await fetch(url, { headers: { Authorization: `Bearer ${token}` }, signal });
        if (res.status === 401) onUnauthorized();
        if (!res.ok) throw new Error(String(res.status));
        return res.json();
    }, [token, onUnauthorized]);

    useEffect(() => {
        const timer = setInterval(() => setNow(Date.now()), 1000);
        return () => clearInterval(timer);
    }, []);

    useEffect(() => {
        const ctrl = new AbortController();
        let timer: ReturnType<typeof setTimeout>;
        let received = Date.now();
        setLive(null);
        setLiveError(null);
        const params = new URLSearchParams(meterId ? { meter_id: meterId } : {});
        const load = async () => {
            const request = new AbortController();
            const stop = () => request.abort();
            ctrl.signal.addEventListener('abort', stop);
            const timeout = setTimeout(stop, DATA_TIMEOUT_MS);
            try {
                const data = await query<PowerGuardLive>(`${API_BASE}/power-guard/live?${params}`, request.signal);
                if (ctrl.signal.aborted) return;
                received = Date.now();
                setLive(data);
                setEndsAt(received + data.seconds_remaining * 1000);
                setLiveError(null);
            } catch (err) {
                if (ctrl.signal.aborted) return;
                if (err instanceof Error && err.message === '404') {
                    // The chosen meter was deleted: go back to the connection
                    if (meterId) { choose(''); return; }
                    setLive(null);
                    setLiveError('Żaden aktywny licznik nie mierzy przyłącza. Dodaj licznik w Ustawienia, zakładka Liczniki.');
                } else if (Date.now() - received >= DATA_TIMEOUT_MS) {
                    setLive(null);
                    setLiveError('Brak połączenia z aplikacją. Ponawiam próbę co kilka sekund.');
                }
            } finally {
                clearTimeout(timeout);
                ctrl.signal.removeEventListener('abort', stop);
            }
            timer = setTimeout(load, REFRESH_MS);
        };
        load();
        return () => { ctrl.abort(); clearTimeout(timer); };
    }, [meterId, query, choose]);

    useEffect(() => {
        const ctrl = new AbortController();
        setHistory(null);
        setHistoryError(false);
        const from = new Date(monthKey);
        const params = new URLSearchParams({
            date_from: from.toISOString(),
            date_to: new Date(from.getFullYear(), from.getMonth() + 1, 1).toISOString(),
            ...(meterId ? { meter_id: meterId } : {}),
        });
        const load = () => query<PowerGuardHistory>(`${API_BASE}/power-guard/history?${params}`, ctrl.signal)
            .then((data) => { setHistory(data); setHistoryError(false); })
            .catch(() => { if (!ctrl.signal.aborted) setHistoryError(true); });
        load();
        const timer = setInterval(load, HISTORY_REFRESH_MS);
        return () => { ctrl.abort(); clearInterval(timer); };
    }, [meterId, monthKey, query]);

    const secondsLeft = Math.min(QUARTER_SECONDS, Math.max(0, Math.round((endsAt - now) / 1000)));
    const summary = live && verdict(live);
    const tone = summary && TONES[summary.tone];
    const listed = history && (showAll ? history.over_limit : history.over_limit.slice(0, SHORT_LIST));

    return (
        <div className="space-y-6 animate-in fade-in slide-in-from-bottom-2 duration-500">
            <div className="flex flex-wrap items-center justify-between gap-4">
                <div className="flex items-center gap-4">
                    <div className="w-1.5 h-6 bg-blue-600 rounded-full" />
                    <h1 className="text-[11px] font-black uppercase tracking-[0.4em] text-slate-500">Strażnik mocy</h1>
                </div>
                <label className="flex items-center gap-3 text-xs font-bold text-slate-500">
                    Pilnuj
                    <select value={meterId} onChange={(e) => choose(e.target.value)}
                        className="bg-slate-50 border border-slate-200 rounded-xl px-4 py-2 text-sm font-semibold text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-400">
                        <option value="">Całe przyłącze</option>
                        {active.map((m) => <option key={m.id} value={m.id}>{m.location ? `${m.name} (${m.location})` : m.name}</option>)}
                    </select>
                </label>
            </div>

            {liveError && (
                <div role="alert" className="flex items-center gap-3 bg-rose-50 border border-rose-200 text-rose-700 text-sm font-semibold rounded-2xl px-6 py-4">
                    <WifiOff size={16} className="shrink-0" /> {liveError}
                </div>
            )}
            {!live && !liveError && <p className="py-20 text-center text-sm text-slate-500">Wczytuję bieżący kwadrans…</p>}

            {live && summary && tone && (
                <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
                    <section className={`lg:col-span-5 flex flex-col gap-6 ${cardCls}`}>
                        <div className="flex items-start justify-between gap-4">
                            <div>
                                <p className={captionCls}>Kwadrans {quarter(live.window_start)} zamknie się na</p>
                                <p className="mt-2 text-6xl font-black font-mono tracking-tighter tabular-nums text-slate-900 leading-none">
                                    {live.forecast_kw === null ? '–' : kw(live.forecast_kw)}
                                    <span className="ml-2 text-base font-bold tracking-normal text-slate-400">kW</span>
                                </p>
                            </div>
                            <div className="text-right">
                                <p className={captionCls}>Do końca</p>
                                <p className="mt-2 text-3xl font-black font-mono tracking-tighter tabular-nums text-slate-900 leading-none">{clock(secondsLeft)}</p>
                            </div>
                        </div>
                        <div role="status" className={`flex gap-3 rounded-2xl border px-5 py-4 ${tone.card}`}>
                            <tone.icon size={18} className="shrink-0 mt-0.5" />
                            <div>
                                <p className="font-black">{summary.title}</p>
                                {summary.advice && <p className="mt-1 text-sm font-medium">{summary.advice}</p>}
                            </div>
                        </div>
                        <div className="grid grid-cols-3 gap-4">
                            <Figure label="Pobór teraz" value={live.current_kw === null ? '–' : kw(live.current_kw)} unit="kW" />
                            <Figure label="Moc umowna" value={live.limit_kw === null ? '–' : kw(live.limit_kw)} unit="kW" />
                            <Figure label="Prognoza" value={live.limit_kw && live.forecast_kw !== null ? kw((live.forecast_kw / live.limit_kw) * 100) : '–'} unit="%" />
                        </div>
                        <p className="mt-auto text-xs text-slate-500">
                            {live.incomplete && <strong className="block mb-1 text-amber-800">W tym kwadransie brakuje części odczytów, więc prognoza jest mniej pewna.</strong>}
                            {!meterId && <span className="block mb-1">Przyłącze mierzą: {live.measured_by.join(', ')}.</span>}
                            Prognoza zakłada, że pobór się nie zmieni. Im bliżej końca kwadransa, tym jest pewniejsza. Strażnik tylko ostrzega, niczego nie wyłącza.
                        </p>
                    </section>

                    <section className={`lg:col-span-7 ${cardCls}`}>
                        <CardTitle icon={Gauge}>Przebieg kwadransa</CardTitle>
                        <QuarterChart live={live} />
                        {live.forecast_kw === null && <p className="py-16 text-center text-sm text-slate-500">Wykres wróci razem z odczytami.</p>}
                    </section>
                </div>
            )}

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
                <section className={`lg:col-span-5 ${cardCls}`}>
                    <CardTitle icon={TrendingUp}>Pobór wzrósł w ostatnich 5 minutach</CardTitle>
                    {live && live.rising.length > 0 ? (
                        <ul className="mt-4 divide-y divide-slate-100">
                            {live.rising.map((load) => (
                                <li key={load.meter_id} className="flex items-center justify-between gap-4 py-3">
                                    <div className="min-w-0">
                                        <p className="text-sm font-bold text-slate-900 truncate">{load.name}</p>
                                        <p className="text-xs text-slate-500 truncate">
                                            {load.unmetered ? 'Odbiory bez podlicznika lub bez odczytu' : load.location}
                                        </p>
                                    </div>
                                    <div className="text-right shrink-0">
                                        <p className="text-sm font-black font-mono tabular-nums text-slate-900">+{kw(load.rise_kw)} kW</p>
                                        {load.current_kw !== null && <p className="text-xs font-mono tabular-nums text-slate-500">teraz {kw(load.current_kw)} kW</p>}
                                    </div>
                                </li>
                            ))}
                        </ul>
                    ) : (
                        <p className="mt-4 text-sm text-slate-500">
                            {!live || live.forecast_kw === null ? 'Brak odczytów.'
                                : live.has_submeters ? 'Żaden odbiór nie zwiększył wyraźnie poboru.'
                                : 'Pod tym licznikiem nie ma podliczników, więc nie widać, który odbiór zwiększa pobór. Podliczniki przypisuje się w Ustawienia, zakładka Liczniki.'}
                        </p>
                    )}
                </section>

                <section className={`lg:col-span-7 ${cardCls}`}>
                    <div className="flex flex-wrap items-center justify-between gap-3">
                        <CardTitle icon={History}>Przekroczenia w miesiącu</CardTitle>
                        <select aria-label="Miesiąc" value={month} onChange={(e) => { setMonth(Number(e.target.value)); setShowAll(false); }}
                            className="bg-slate-50 border border-slate-200 rounded-xl px-3 py-1.5 text-sm font-semibold text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-400">
                            {Array.from({ length: 13 }, (_, i) => (
                                <option key={i} value={i}>
                                    {new Date(new Date(now).getFullYear(), new Date(now).getMonth() - i, 1).toLocaleDateString('pl-PL', { month: 'long', year: 'numeric' })}
                                </option>
                            ))}
                        </select>
                    </div>
                    {historyError && <p role="alert" className="mt-4 text-sm font-semibold text-rose-700">Nie udało się wczytać historii.</p>}
                    {!history && !historyError && <p className="mt-4 text-sm text-slate-500">Wczytuję…</p>}
                    {history && listed && (
                        <>
                            <div className="grid grid-cols-2 gap-4 mt-5">
                                <Figure label="Kwadranse ponad limit" value={history.limit_kw === null ? '–' : kw(history.over_limit.length)} />
                                <div>
                                    <Figure label="Najwyższy kwadrans" value={history.peak_kw === null ? '–' : kw(history.peak_kw)} unit="kW" />
                                    {history.peak_start && <p className="text-xs text-slate-500">{day(history.peak_start)}, {quarter(history.peak_start)}</p>}
                                </div>
                            </div>
                            {listed.length > 0 ? (
                                <table className="w-full mt-5 text-sm">
                                    <thead>
                                        <tr className="text-xs text-slate-500 border-b border-slate-100">
                                            <th className="text-left font-semibold py-2">Dzień</th>
                                            <th className="text-left font-semibold py-2">Kwadrans</th>
                                            <th className="text-right font-semibold py-2">Średnia moc</th>
                                            <th className="text-right font-semibold py-2">Ponad limit</th>
                                        </tr>
                                    </thead>
                                    <tbody className="divide-y divide-slate-50 tabular-nums">
                                        {listed.map((q) => (
                                            <tr key={q.start}>
                                                <td className="py-2 text-slate-700">{day(q.start)}</td>
                                                <td className="py-2 text-slate-700">{quarter(q.start)}</td>
                                                <td className="py-2 text-right font-semibold text-slate-900">{kw(q.avg_kw, 1)} kW</td>
                                                <td className="py-2 text-right font-semibold text-slate-900">+{kw(q.excess_kw, 1)} kW</td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            ) : (
                                <p className="mt-5 text-sm text-slate-500">
                                    {history.quarters === 0 ? 'Brak danych z tego miesiąca.'
                                        : history.limit_kw === null ? 'Bez wpisanej mocy umownej nie da się wskazać przekroczeń.'
                                        : 'W zapisanych kwadransach nie było przekroczeń.'}
                                </p>
                            )}
                            {history.over_limit.length > SHORT_LIST && (
                                <button onClick={() => setShowAll(!showAll)} className="mt-3 text-sm font-bold text-blue-600 hover:text-blue-800">
                                    {showAll ? 'Pokaż mniej' : `Pokaż wszystkie (${history.over_limit.length})`}
                                </button>
                            )}
                            {history.quarters > 0 && (
                                <p className="mt-5 text-xs text-slate-500">
                                    {history.missing_quarters > 0 && <>Brak danych z {kw(history.missing_quarters)} kwadransów, przekroczeń z tego czasu tu nie widać. </>}
                                    Średnie pochodzą z liczników energii{history.limit_kw !== null && <> i są porównane z obecnie ustawioną mocą umowną</>}. Rozstrzyga licznik operatora.
                                </p>
                            )}
                        </>
                    )}
                </section>
            </div>
        </div>
    );
};

export default PowerGuardPage;
