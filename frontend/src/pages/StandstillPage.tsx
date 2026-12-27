import React, { useCallback, useEffect, useState } from 'react';
import { AlertTriangle, ArrowDown, ChevronLeft, ChevronRight, Clock, Factory } from 'lucide-react';
import {
    Bar, BarChart, CartesianGrid, Cell, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts';
import { API_BASE } from '../config';

type Kind = 'standstill' | 'production';
type Status = 'higher' | 'lower' | 'usual' | 'unknown';

interface Schedule {
    start_weekday: number;
    start_time: string;
    end_weekday: number;
    end_time: string;
}

interface Weekend {
    date: string;
    start: string;
    end: string;
    kind: Kind;
    marked: boolean;
    avg_kw: number | null;
    kwh: number | null;
}

interface Usage {
    kwh: number | null;
    cost: number | null;
    avg_kw: number | null;
    typical_kw: number | null;
    diff_kw: number | null;
    diff_cost: number | null;
    yearly_cost: number | null;
    status: Status;
}

interface MeterUsage extends Usage {
    id: number;
    name: string;
    location: string | null;
    has_submeters: boolean;
    complete: boolean;
}

interface Report {
    schedule: Schedule;
    price_kwh: number;
    currency: string;
    weekend: Weekend;
    older: string | null;
    newer: string | null;
    compared: number;
    main_meters: string[];
    missing_meters: string[];
    plant: Usage;
    meters: MeterUsage[];
    history: Weekend[];
    hourly: { time: string; kw: number | null; typical_kw: number | null }[];
}

interface StandstillPageProps {
    token: string;
    isAdmin: boolean;
    onUnauthorized: () => void;
}

const DAYS = ['poniedziałek', 'wtorek', 'środa', 'czwartek', 'piątek', 'sobota', 'niedziela'];
const PLANT_TZ = 'Europe/Warsaw'; // the plant's time, whatever the computer is set to

const BLUE = '#2563eb';
const USUAL = '#94a3b8';
const PRODUCTION = '#d97706';

const labelCls = 'block text-[11px] font-black uppercase tracking-widest text-slate-500';
const cardCls = 'bg-white rounded-3xl border border-slate-100 shadow-sm p-6';
const inputCls = 'bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-sm font-medium text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-400';
const buttonCls = 'px-4 py-2 rounded-xl text-xs font-bold border border-slate-200 bg-slate-50 text-slate-600 hover:border-slate-400 hover:text-slate-800 transition-all disabled:opacity-40 disabled:pointer-events-none';

const number = (x: number, digits = 0) =>
    x.toLocaleString('pl-PL', { minimumFractionDigits: digits, maximumFractionDigits: digits, useGrouping: 'always' as any });
const show = (x: number | null, unit: string, digits = 0) => (x == null ? '—' : `${number(x, digits)} ${unit}`);
const signed = (x: number, digits = 0) => `${x > 0 ? '+' : x < 0 ? '−' : ''}${number(Math.abs(x), digits)}`;
const money = (currency: string) => (currency === 'PLN' ? 'zł' : currency);
const at = (iso: string, options: Intl.DateTimeFormatOptions) =>
    new Date(iso).toLocaleString('pl-PL', { timeZone: PLANT_TZ, ...options });
const moment = (iso: string) => at(iso, { weekday: 'short', day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' });
const shortDay = (iso: string) => at(iso, { day: 'numeric', month: 'numeric' });
const hourLabel = (iso: string) => at(iso, { weekday: 'short', hour: '2-digit', minute: '2-digit' });

/** What was left on first, then the biggest users. */
const byImportance = (a: MeterUsage, b: MeterUsage) =>
    Number(b.status === 'higher') - Number(a.status === 'higher')
    || (a.status === 'higher' ? b.diff_kw! - a.diff_kw! : 0)
    || (b.avg_kw ?? -1) - (a.avg_kw ?? -1);

const Difference: React.FC<{ usage: Usage; complete?: boolean }> = ({ usage, complete = true }) => {
    if (usage.diff_kw == null) return <span className="text-slate-500">{complete ? '—' : 'niepełne dane'}</span>;
    const text = `${signed(usage.diff_kw, 1)} kW`;
    if (usage.status === 'higher') {
        return <span className="inline-flex items-center gap-1.5 font-bold text-rose-700"><AlertTriangle size={14} aria-label="więcej niż zwykle" />{text}</span>;
    }
    if (usage.status === 'lower') {
        return <span className="inline-flex items-center gap-1.5 font-bold text-emerald-700"><ArrowDown size={14} aria-label="mniej niż zwykle" />{text}</span>;
    }
    return <span className="text-slate-500">bez zmian</span>;
};

const Tile: React.FC<{ label: string; value: string; note?: React.ReactNode }> = ({ label, value, note }) => (
    <div className={cardCls}>
        <span className={labelCls}>{label}</span>
        <p className="mt-2 text-3xl font-black tracking-tight text-slate-900">{value}</p>
        {note && <p className="mt-1 text-sm text-slate-500">{note}</p>}
    </div>
);

const TooltipBox: React.FC<{ title: string; lines: string[] }> = ({ title, lines }) => (
    <div className="bg-white border border-slate-200 rounded-xl shadow-lg px-4 py-3 text-sm">
        <p className="font-bold text-slate-900">{title}</p>
        {lines.map((line) => <p key={line} className="text-slate-600">{line}</p>)}
    </div>
);

const ScheduleForm: React.FC<{ schedule: Schedule; onSave: (s: Schedule) => void; busy: boolean }> = ({ schedule, onSave, busy }) => {
    const [draft, setDraft] = useState(schedule);
    const dayPicker = (key: 'start_weekday' | 'end_weekday', label: string) => (
        <select aria-label={label} className={inputCls} value={draft[key]} onChange={(e) => setDraft({ ...draft, [key]: Number(e.target.value) })}>
            {DAYS.map((day, i) => <option key={day} value={i}>{day}</option>)}
        </select>
    );
    const timePicker = (key: 'start_time' | 'end_time', label: string) => (
        <input type="time" required aria-label={label} className={inputCls} value={draft[key]} onChange={(e) => setDraft({ ...draft, [key]: e.target.value })} />
    );
    return (
        <form className={`${cardCls} flex flex-wrap items-center gap-3 text-sm text-slate-600`} onSubmit={(e) => { e.preventDefault(); onSave(draft); }}>
            <span>Postój trwa od</span>
            {dayPicker('start_weekday', 'Dzień początku')}
            {timePicker('start_time', 'Godzina początku')}
            <span>do</span>
            {dayPicker('end_weekday', 'Dzień końca')}
            {timePicker('end_time', 'Godzina końca')}
            <button type="submit" disabled={busy} className="px-4 py-2 rounded-xl text-xs font-bold bg-slate-900 text-white hover:bg-slate-700 disabled:opacity-40">Zapisz godziny</button>
            <span className="text-slate-500">Zmiana przelicza też minione weekendy.</span>
        </form>
    );
};

const StandstillPage: React.FC<StandstillPageProps> = ({ token, isAdmin, onUnauthorized }) => {
    const [weekend, setWeekend] = useState<string | null>(null); // null: the last completed one
    const [report, setReport] = useState<Report | null>(null);
    const [version, setVersion] = useState(0);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [editingHours, setEditingHours] = useState(false);

    const request = useCallback(async (address: string, init: RequestInit = {}) => {
        const response = await fetch(address, { ...init, headers: { ...init.headers, Authorization: `Bearer ${token}` } });
        if (response.status === 401) onUnauthorized();
        return response;
    }, [token, onUnauthorized]);

    useEffect(() => {
        const abort = new AbortController();
        setLoading(true);
        const address = `${API_BASE}/reports/standstill`;
        request(weekend ? `${address}?weekend=${weekend}` : address, { signal: abort.signal })
            .then(async (response) => {
                if (!response.ok) throw new Error();
                const loaded = await response.json();
                if (abort.signal.aborted) return;
                setReport(loaded);
                setError(null);
                setLoading(false);
            })
            .catch(() => {
                if (abort.signal.aborted) return;
                setError('Nie udało się pobrać raportu.');
                setLoading(false);
            });
        return () => abort.abort();
    }, [weekend, version, request]);

    const save = async (address: string, body: unknown, failure: string) => {
        setSaving(true);
        try {
            const response = await request(address, {
                method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
            });
            if (!response.ok) throw new Error();
            setError(null);
            setVersion((v) => v + 1);
            return true;
        } catch {
            setError(failure);
            return false;
        } finally {
            setSaving(false);
        }
    };
    const saveHours = async (schedule: Schedule) => {
        if (await save(`${API_BASE}/reports/standstill/schedule`, schedule, 'Nie zapisano godzin. Postój musi trwać od 1 godziny do 6 dni.')) setEditingHours(false);
    };
    const mark = (kind: Kind | null) => {
        const day = report!.weekend.date;
        return save(`${API_BASE}/reports/standstill/weekends/${day}`, { kind }, 'Nie udało się zapisać oznaczenia.');
    };

    const alarm = error && (
        <div role="alert" className="bg-rose-50 border border-rose-100 text-rose-700 text-sm font-bold rounded-2xl px-6 py-4">{error}</div>
    );
    if (!report) return alarm || <p className="text-sm text-slate-500">Wczytywanie raportu…</p>;

    const { plant, currency } = report;
    const shown = report.weekend;
    const zl = money(currency);
    const isProduction = shown.kind === 'production';
    const meters = [...report.meters].sort(byImportance);

    let verdict: string;
    if (plant.kwh == null) verdict = 'Brak wystarczających pomiarów z tego weekendu.';
    else if (isProduction) verdict = 'Zakład pracował, więc ten weekend nie jest oceniany ani brany do porównań.';
    else if (plant.diff_kw == null) verdict = 'Za mało wcześniejszych postojów, żeby ocenić, czy to dużo. Potrzebne są co najmniej 2.';
    else if (plant.status === 'usual') verdict = 'Zużycie całego zakładu takie jak zwykle.';
    else if (plant.status === 'higher') verdict = `Zakład pobierał o ${number(plant.diff_kw, 1)} kW więcej niż zwykle. Kosztowało to dodatkowo ${number(plant.diff_cost!)} ${zl}.`;
    else verdict = `Zakład pobierał o ${number(-plant.diff_kw, 1)} kW mniej niż zwykle. Oszczędność: ${number(-plant.diff_cost!)} ${zl}.`;

    // A meter with others below it only repeats what they show
    const leftOn = meters.filter((m) => m.status === 'higher' && !m.has_submeters);

    const select = (day: string) => setWeekend(day);

    return (
        <div className="space-y-6" aria-busy={loading}>
            <div className="flex flex-wrap items-center gap-4">
                <div>
                    <h1 className="text-2xl font-black tracking-tight text-slate-900">{isProduction ? 'Weekend z produkcją' : 'Postój'}</h1>
                    <p className="text-sm text-slate-600">{moment(shown.start)} – {moment(shown.end)}</p>
                </div>
                <div className="flex gap-2">
                    <button className={buttonCls} disabled={!report.older || loading} onClick={() => select(report.older!)} aria-label="Wcześniejszy weekend"><ChevronLeft size={16} /></button>
                    <button className={buttonCls} disabled={!report.newer || loading} onClick={() => select(report.newer!)} aria-label="Późniejszy weekend"><ChevronRight size={16} /></button>
                </div>
                {isAdmin && (
                    <div className="ml-auto flex flex-wrap gap-2">
                        <button className={`${buttonCls} inline-flex items-center gap-2`} disabled={saving || loading} onClick={() => mark(isProduction ? 'standstill' : 'production')}>
                            <Factory size={14} />{isProduction ? 'To był postój' : 'Była produkcja'}
                        </button>
                        {shown.marked && <button className={buttonCls} disabled={saving || loading} onClick={() => mark(null)}>Rozpoznaj automatycznie</button>}
                        <button className={`${buttonCls} inline-flex items-center gap-2`} aria-expanded={editingHours} onClick={() => setEditingHours(!editingHours)}>
                            <Clock size={14} />Godziny postoju
                        </button>
                    </div>
                )}
            </div>

            {alarm}
            {editingHours && <ScheduleForm schedule={report.schedule} onSave={saveHours} busy={saving} />}

            <div className={`space-y-6 transition-opacity ${loading ? 'opacity-50' : ''}`}>
                <div>
                    <p className="text-lg font-bold text-slate-900">{verdict}</p>
                    {leftOn.length > 0 && (
                        <p className="mt-1 text-base text-slate-700">
                            Więcej niż zwykle: {leftOn.slice(0, 4).map((m) => `${m.name} (${signed(m.diff_kw!, 1)} kW)`).join(', ')}
                            {leftOn.length > 4 && ` i jeszcze ${leftOn.length - 4}`}.
                        </p>
                    )}
                    <p className="mt-1 text-sm text-slate-500">
                        {shown.marked ? 'Oznaczone ręcznie. ' : isProduction ? 'Rozpoznane po zużyciu; jeśli to pomyłka, zmień oznaczenie. ' : ''}
                        {report.main_meters.length > 0 && `Cały zakład to suma liczników bez nadrzędnego: ${report.main_meters.join(', ')}. `}
                        {report.missing_meters.length > 0 && <strong className="text-amber-700">Bez {report.missing_meters.join(', ')}: niepełne dane. </strong>}
                    </p>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
                    <Tile label="Zużycie" value={show(plant.kwh, 'kWh')} />
                    <Tile label="Koszt" value={show(plant.cost, zl)} note={`przy ${number(report.price_kwh, 2)} ${zl}/kWh`} />
                    <Tile label="Średnia moc" value={show(plant.avg_kw, 'kW', 1)} note={plant.typical_kw != null ? `zwykle ${number(plant.typical_kw, 1)} kW` : undefined} />
                    <Tile label="Rocznie" value={show(plant.yearly_cost, zl)} note="szacunek: 52 takie postoje" />
                </div>

                <section className={cardCls}>
                    <h2 className="text-base font-black text-slate-900">Liczniki</h2>
                    <p className="text-sm text-slate-500">
                        {report.compared >= 2 ? `„Zwykle” to mediana z ${report.compared} poprzednich postojów bez produkcji. ` : ''}
                        Ostrzeżenie pojawia się od 1 kW i 20% różnicy.
                    </p>
                    <div className="overflow-x-auto mt-4">
                        <table className="w-full text-sm">
                            <thead>
                                <tr className="border-b border-slate-200 text-slate-500">
                                    <th className="text-left font-bold py-2 pr-4 pl-2">Licznik</th>
                                    {['Średnia moc', 'Zwykle', 'Różnica', 'Zużycie', 'Koszt', 'Rocznie'].map((h) => (
                                        <th key={h} className="text-right font-bold py-2 px-4 whitespace-nowrap">{h}</th>
                                    ))}
                                </tr>
                            </thead>
                            <tbody className="tabular-nums">
                                {meters.map((m) => (
                                    <tr key={m.id} className={`border-b border-slate-100 ${m.status === 'higher' ? 'bg-rose-50/60' : ''}`}>
                                        <td className="py-3 pr-4 pl-2">
                                            <span className="font-bold text-slate-900">{m.name}</span>
                                            <span className="block text-slate-500">
                                                {[m.location, m.has_submeters && 'obejmuje podliczniki'].filter(Boolean).join(' · ')}
                                            </span>
                                        </td>
                                        <td className="text-right px-4 whitespace-nowrap font-bold text-slate-900">{show(m.avg_kw, 'kW', 1)}</td>
                                        <td className="text-right px-4 whitespace-nowrap text-slate-600">{show(m.typical_kw, 'kW', 1)}</td>
                                        <td className="text-right px-4 whitespace-nowrap"><Difference usage={m} complete={m.complete} /></td>
                                        <td className="text-right px-4 whitespace-nowrap text-slate-600">{show(m.kwh, 'kWh')}</td>
                                        <td className="text-right px-4 whitespace-nowrap text-slate-600">{show(m.cost, zl)}</td>
                                        <td className="text-right px-4 whitespace-nowrap text-slate-600">{show(m.yearly_cost, zl)}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                        {meters.length === 0 && <p className="py-6 text-sm text-slate-500">Nie ma jeszcze liczników. Dodasz je w Ustawieniach.</p>}
                    </div>
                </section>

                <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
                    <section className={cardCls}>
                        <h2 className="text-base font-black text-slate-900">Średnia moc w kolejne weekendy</h2>
                        <p className="flex flex-wrap gap-x-4 text-sm text-slate-500">
                            <Key color={BLUE}>pokazany</Key><Key color="#cbd5e1">postój</Key><Key color={PRODUCTION}>z produkcją</Key>
                            <span>Kliknij słupek, żeby otworzyć weekend.</span>
                        </p>
                        <div className="h-64 mt-4">
                            <ResponsiveContainer width="100%" height="100%">
                                <BarChart data={report.history} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}
                                    onClick={(state: any) => state?.activePayload?.[0] && select(state.activePayload[0].payload.date)}>
                                    <CartesianGrid vertical={false} stroke="#f1f5f9" />
                                    <XAxis dataKey="start" tickFormatter={shortDay} tick={{ fontSize: 12, fill: '#64748b' }} axisLine={false} tickLine={false} />
                                    <YAxis unit=" kW" width={64} tick={{ fontSize: 12, fill: '#64748b' }} axisLine={false} tickLine={false} />
                                    <Tooltip cursor={{ fill: '#f8fafc' }} content={({ active, payload }) => {
                                        const w = active && (payload?.[0]?.payload as Weekend | undefined);
                                        return w ? <TooltipBox title={`Od ${moment(w.start)}`} lines={[
                                            show(w.avg_kw, 'kW', 1), show(w.kwh, 'kWh'), w.kind === 'production' ? 'weekend z produkcją' : 'postój']} /> : null;
                                    }} />
                                    <Bar dataKey="avg_kw" radius={[4, 4, 0, 0]} maxBarSize={28} isAnimationActive={false} className="cursor-pointer">
                                        {report.history.map((w) => (
                                            <Cell key={w.date} fill={w.date === shown.date ? BLUE : w.kind === 'production' ? PRODUCTION : '#cbd5e1'} />
                                        ))}
                                    </Bar>
                                </BarChart>
                            </ResponsiveContainer>
                        </div>
                    </section>

                    <section className={cardCls}>
                        <h2 className="text-base font-black text-slate-900">Moc zakładu godzina po godzinie</h2>
                        <p className="flex flex-wrap gap-x-4 text-sm text-slate-500"><Key color={BLUE}>ten weekend</Key><Key color={USUAL}>zwykle</Key></p>
                        <div className="h-64 mt-4">
                            <ResponsiveContainer width="100%" height="100%">
                                <LineChart data={report.hourly} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
                                    <CartesianGrid vertical={false} stroke="#f1f5f9" />
                                    <XAxis dataKey="time" tickFormatter={hourLabel} minTickGap={32} tick={{ fontSize: 12, fill: '#64748b' }} axisLine={false} tickLine={false} />
                                    <YAxis unit=" kW" width={64} tick={{ fontSize: 12, fill: '#64748b' }} axisLine={false} tickLine={false} />
                                    <Tooltip cursor={{ stroke: '#cbd5e1' }} content={({ active, payload }) => {
                                        const h = active && (payload?.[0]?.payload as Report['hourly'][number] | undefined);
                                        return h ? <TooltipBox title={hourLabel(h.time)} lines={[`ten weekend: ${show(h.kw, 'kW', 1)}`, `zwykle: ${show(h.typical_kw, 'kW', 1)}`]} /> : null;
                                    }} />
                                    <Line dataKey="typical_kw" stroke={USUAL} strokeWidth={2} strokeDasharray="5 4" dot={false} isAnimationActive={false} />
                                    <Line dataKey="kw" stroke={BLUE} strokeWidth={2} dot={false} isAnimationActive={false} />
                                </LineChart>
                            </ResponsiveContainer>
                        </div>
                    </section>
                </div>
            </div>
        </div>
    );
};

const Key: React.FC<{ color: string; children: React.ReactNode }> = ({ color, children }) => (
    <span className="inline-flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-sm" style={{ background: color }} />{children}</span>
);

export default StandstillPage;
