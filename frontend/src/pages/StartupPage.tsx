import React, { useEffect, useState } from 'react';
import { AlertTriangle, ArrowRight, CheckCircle2, ChevronLeft, ChevronRight, Info } from 'lucide-react';
import { CartesianGrid, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { API_BASE } from '../config';

interface StartupLoad {
    meter_id: number;
    name: string;
    location: string | null;
    is_remainder: boolean;
    started_at: string | null;
    before_kw: number;
    at_peak_kw: number | null;
    rise_kw: number | null;
    after_kw: number | null;
}

interface Startup {
    restart: string;
    peak_time: string;
    peak_kw: number;
    before_kw: number;
    after_kw: number | null;
    is_month_peak: boolean;
    meters: StartupLoad[];
    missing_meters: string[];
    profile: { time: string; power_kw: number; planned_kw: number | null }[];
}

type Verdict = 'no_data' | 'no_startups' | 'no_comparison' | 'not_the_peak' | 'level_stays_high' | 'start_in_turn';

interface StartupReport {
    month: string;
    verdict: Verdict;
    other_peak: { time: string; power_kw: number } | null;
    startups: Startup[];
    plan: {
        moves: { meter_id: number; name: string; location: string | null; delay_minutes: number }[];
        peak_before_kw: number;
        peak_after_kw: number;
    } | null;
}

interface StartupPageProps {
    token: string;
    onUnauthorized: () => void;
}

const CURRENT = '#3b82f6';
const PLANNED = '#059669';

// The plant works by Polish time, wherever the browser is
const ZONE = 'Europe/Warsaw';
const kw = (x: number | null | undefined) =>
    x == null ? '–' : x.toLocaleString('pl-PL', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const hour = (iso: string) => new Date(iso).toLocaleTimeString('pl-PL', { timeZone: ZONE, hour: '2-digit', minute: '2-digit' });
const day = (iso: string) => new Date(iso).toLocaleDateString('pl-PL', { timeZone: ZONE, weekday: 'short', day: 'numeric', month: 'long' });

export function shiftMonth(month: string, by: number): string {
    const [year, number] = month.split('-').map(Number);
    return new Date(Date.UTC(year, number - 1 + by, 1)).toISOString().slice(0, 7);
}
const thisMonth = () => new Date().toLocaleDateString('sv-SE', { timeZone: ZONE }).slice(0, 7);
const monthName = (month: string) =>
    new Date(`${month}-15T12:00:00Z`).toLocaleDateString('pl-PL', { timeZone: ZONE, month: 'long', year: 'numeric' });

function summary(report: StartupReport, highest: Startup | undefined): { good: boolean | null; title: string; text: string } {
    const other = report.other_peak;
    const start = highest && `${day(highest.peak_time)}, ${hour(highest.peak_time)}`;
    switch (report.verdict) {
        case 'no_data':
            return { good: null, title: 'Brak danych', text: 'W tym miesiącu nie ma zapisanych odczytów energii.' };
        case 'no_startups':
            return { good: null, title: 'Brak rozruchów', text: 'W tym miesiącu nie było jeszcze rozruchu po postoju albo brakuje z niego odczytów.' };
        case 'no_comparison':
            return { good: null, title: 'Za mało danych', text: 'Są odczyty z rozruchu, ale nie ma z czym ich porównać w pozostałych dniach miesiąca.' };
        case 'not_the_peak':
            return {
                good: true,
                title: 'Rozruch nie robi szczytu miesiąca',
                text: `Najwyższy pobór był poza rozruchem: ${kw(other!.power_kw)} kW (${day(other!.time)}, ${hour(other!.time)}). Najwyższy rozruch: ${kw(highest!.peak_kw)} kW. Zmiana kolejności włączania nie obniży szczytu.`,
            };
        case 'level_stays_high':
            return {
                good: null,
                title: 'Rozruch robi szczyt miesiąca, ale kolejność mało zmieni',
                text: `Szczyt to ${kw(highest!.peak_kw)} kW (${start}), o ${kw(highest!.peak_kw - other!.power_kw)} kW więcej niż poza rozruchem. Przesunięcie pojedynczych liczników nawet o godzinę nie obniża go w zauważalny sposób.`,
            };
        case 'start_in_turn':
            return {
                good: false,
                title: 'Rozruch robi szczyt miesiąca',
                text: `Szczyt to ${kw(highest!.peak_kw)} kW (${start}), o ${kw(highest!.peak_kw - other!.power_kw)} kW więcej niż w jakimkolwiek kwadransie poza rozruchem. Włączanie po kolei obniżyłoby go do około ${kw(report.plan!.peak_after_kw)} kW.`,
            };
    }
}

const cardCls = 'bg-white rounded-[2.5rem] border border-slate-100 shadow-sm p-8';
const thCls = 'text-[10px] font-black uppercase tracking-widest text-slate-500 px-3 py-3';

const SectionTitle: React.FC<{ children: React.ReactNode }> = ({ children }) => (
    <h2 className="text-[11px] font-black uppercase tracking-widest text-slate-500 mb-4">{children}</h2>
);

const Figure: React.FC<{ label: string; value: number | null | undefined; note?: string }> = ({ label, value, note }) => (
    <div className={cardCls}>
        <p className="text-[10px] font-black uppercase tracking-widest text-slate-500 mb-2">{label}</p>
        <div className="flex items-end gap-2 leading-none">
            <span className="text-4xl font-black font-mono tracking-tighter tabular-nums text-slate-900">{kw(value)}</span>
            <span className="text-[11px] font-bold text-slate-500 mb-1">kW</span>
        </div>
        {note && <p className="text-xs text-slate-500 mt-3">{note}</p>}
    </div>
);

const StartupPage: React.FC<StartupPageProps> = ({ token, onUnauthorized }) => {
    const [month, setMonth] = useState(thisMonth);
    const [report, setReport] = useState<StartupReport | null>(null);
    const [error, setError] = useState<string | null>(null);
    const [chosen, setChosen] = useState<string | null>(null);

    useEffect(() => {
        const request = new AbortController();
        setReport(null);
        setError(null);
        setChosen(null);
        fetch(`${API_BASE}/reports/startup?month=${month}`, {
            headers: { Authorization: `Bearer ${token}` },
            signal: request.signal,
        })
            .then(async res => {
                if (res.status === 401) { onUnauthorized(); return; }
                if (!res.ok) throw new Error('Nie udało się pobrać analizy rozruchu');
                const body = await res.json();
                if (!request.signal.aborted) setReport(body);
            })
            .catch(err => { if (!request.signal.aborted) setError(err.message); });
        return () => request.abort();
    }, [month, token]);

    const highest = report?.startups.reduce<Startup | undefined>((a, b) => (a && a.peak_kw >= b.peak_kw ? a : b), undefined);
    const startup = report?.startups.find(s => s.restart === chosen) ?? highest;
    const verdict = report && summary(report, highest);
    const VerdictIcon = verdict?.good === true ? CheckCircle2 : verdict?.good === false ? AlertTriangle : Info;
    const verdictColor = verdict?.good === true ? 'text-emerald-600' : verdict?.good === false ? 'text-amber-600' : 'text-slate-500';
    const planned = report?.plan != null;
    const loads = startup?.meters.filter(m => !m.is_remainder || Math.abs(m.rise_kw ?? 0) >= 1) ?? [];
    const largestRise = Math.max(1, ...loads.map(m => m.rise_kw ?? 0));

    return (
        <div className="space-y-6 animate-in fade-in slide-in-from-bottom-2 duration-500">
            <div className="flex items-center justify-between flex-wrap gap-4">
                <div className="flex items-center gap-4">
                    <div className="w-1.5 h-6 bg-blue-600 rounded-full" />
                    <h1 className="text-[11px] font-black uppercase tracking-[0.4em] text-slate-500">Rozruch po postoju</h1>
                </div>
                <div className="flex items-center gap-2">
                    <button aria-label="Poprzedni miesiąc" onClick={() => setMonth(shiftMonth(month, -1))} className="p-2 rounded-xl border border-slate-200 text-slate-500 hover:border-slate-400 transition-all">
                        <ChevronLeft size={14} />
                    </button>
                    <span className="text-sm font-black text-slate-900 w-40 text-center">{monthName(month)}</span>
                    <button aria-label="Następny miesiąc" disabled={month >= thisMonth()} onClick={() => setMonth(shiftMonth(month, 1))} className="p-2 rounded-xl border border-slate-200 text-slate-500 hover:border-slate-400 transition-all disabled:opacity-30">
                        <ChevronRight size={14} />
                    </button>
                </div>
            </div>

            {error && <div role="alert" className="bg-rose-50 border border-rose-100 text-rose-600 text-sm font-bold rounded-2xl px-6 py-4">{error}</div>}
            {!report && !error && <p className="text-sm text-slate-500 py-20 text-center">Wczytywanie...</p>}

            {report && verdict && (
                <div className={`${cardCls} flex gap-5 items-start`}>
                    <VerdictIcon size={24} className={`${verdictColor} shrink-0 mt-0.5`} />
                    <div>
                        <p className="text-xl font-black tracking-tight text-slate-900">{verdict.title}</p>
                        <p className="text-sm text-slate-600 mt-2 max-w-3xl">{verdict.text}</p>
                    </div>
                </div>
            )}

            {report && startup && (
                <>
                    <div className={`grid grid-cols-1 gap-6 ${planned ? 'md:grid-cols-3' : 'md:grid-cols-2'}`}>
                        <Figure label="Najwyższy rozruch" value={highest!.peak_kw} note={`${day(highest!.peak_time)}, ${hour(highest!.peak_time)}`} />
                        <Figure label="Najwyżej poza rozruchem" value={report.other_peak?.power_kw} note={report.other_peak ? `${day(report.other_peak.time)}, ${hour(report.other_peak.time)}` : undefined} />
                        {report.plan && <Figure label="Szczyt przy włączaniu po kolei" value={report.plan.peak_after_kw} note={`O ${kw(report.plan.peak_before_kw - report.plan.peak_after_kw)} kW niżej, według zapisanych przebiegów`} />}
                    </div>

                    {report.plan && (
                        <div className={cardCls}>
                            <SectionTitle>Co uruchomić później niż dotąd</SectionTitle>
                            <ul className="space-y-3">
                                {report.plan.moves.map(m => (
                                    <li key={m.meter_id} className="flex items-center gap-3 text-sm text-slate-700">
                                        <ArrowRight size={14} className="text-emerald-600 shrink-0" />
                                        <span><strong className="text-slate-900">{m.name}</strong>{m.location && ` (${m.location})`}: o {m.delay_minutes} min później</span>
                                    </li>
                                ))}
                            </ul>
                            <p className="text-xs text-slate-500 mt-5 max-w-3xl">
                                Pozostałe maszyny bez zmian. Wyliczenie przesuwa zapisany przebieg licznika i sprawdza wszystkie rozruchy miesiąca. Czy maszyna może ruszyć później, zależy od produkcji. Licznik pokazuje cały obwód, a nie pojedynczą maszynę.
                            </p>
                        </div>
                    )}

                    <div className={cardCls}>
                        <div className="flex items-center gap-2 flex-wrap mb-6">
                            {report.startups.map(s => (
                                <button
                                    key={s.restart}
                                    aria-pressed={s === startup}
                                    onClick={() => setChosen(s.restart)}
                                    className={`px-4 py-2 rounded-xl text-xs font-bold border transition-all ${s === startup ? 'bg-slate-900 text-white border-slate-900' : 'bg-white text-slate-600 border-slate-200 hover:border-slate-400'}`}
                                >
                                    {day(s.restart)} · {kw(s.peak_kw)} kW
                                </button>
                            ))}
                        </div>
                        <SectionTitle>Pobór zakładu wokół rozruchu, średnia z 15 minut (kW)</SectionTitle>
                        <div className="flex items-center gap-6 flex-wrap text-xs text-slate-600 mb-4">
                            <span className="flex items-center gap-2"><span className="w-5 h-0.5" style={{ background: CURRENT }} />Jak było</span>
                            {planned && <span className="flex items-center gap-2"><span className="w-5 border-t-2 border-dashed" style={{ borderColor: PLANNED }} />Przy włączaniu po kolei</span>}
                            {report.other_peak && <span className="flex items-center gap-2"><span className="w-5 border-t border-slate-500" />Najwyżej poza rozruchem</span>}
                        </div>
                        <div style={{ height: 320 }}>
                            <ResponsiveContainer width="100%" height="100%">
                                <LineChart data={startup.profile} margin={{ top: 8, right: 16, bottom: 0, left: 0 }}>
                                    <CartesianGrid stroke="#f1f5f9" vertical={false} />
                                    <XAxis dataKey="time" tickFormatter={hour} minTickGap={40} tick={{ fontSize: 11, fill: '#64748b' }} axisLine={{ stroke: '#e2e8f0' }} tickLine={false} />
                                    <YAxis domain={[0, 'auto']} tick={{ fontSize: 11, fill: '#64748b' }} axisLine={false} tickLine={false} width={44} />
                                    <Tooltip
                                        labelFormatter={t => `${day(t as string)}, ${hour(t as string)}`}
                                        formatter={(v: number, name: string) => [`${kw(v)} kW`, name]}
                                        contentStyle={{ borderRadius: '1rem', border: '1px solid #e2e8f0', fontSize: 12 }}
                                    />
                                    {report.other_peak && <ReferenceLine y={report.other_peak.power_kw} stroke="#64748b" ifOverflow="extendDomain" />}
                                    <Line type="monotone" dataKey="power_kw" name="Jak było" stroke={CURRENT} strokeWidth={2} dot={false} isAnimationActive={false} />
                                    {planned && <Line type="monotone" dataKey="planned_kw" name="Po kolei" stroke={PLANNED} strokeWidth={2} strokeDasharray="6 4" dot={false} isAnimationActive={false} />}
                                </LineChart>
                            </ResponsiveContainer>
                        </div>
                    </div>

                    <div className={cardCls}>
                        <SectionTitle>Co złożyło się na szczyt: {day(startup.peak_time)}, {hour(startup.peak_time)}</SectionTitle>
                        <div className="overflow-x-auto">
                            <table className="w-full text-sm">
                                <thead>
                                    <tr className="border-b border-slate-100">
                                        <th className={`${thCls} text-left`}>Licznik</th>
                                        <th className={`${thCls} text-left`}>Włączenie</th>
                                        <th className={`${thCls} text-right`}>Przed rozruchem</th>
                                        <th className={`${thCls} text-right`}>W szczycie</th>
                                        <th className={`${thCls} text-right`}>Po rozruchu</th>
                                        <th className={`${thCls} text-left w-1/4`}>Wzrost</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {loads.map(m => (
                                        <tr key={m.meter_id} className="border-b border-slate-50">
                                            <td className="px-3 py-3 text-slate-900 font-bold">
                                                {m.is_remainder ? `${m.name}: poza podlicznikami` : m.name}
                                                {m.location && <span className="block text-xs font-normal text-slate-500">{m.location}</span>}
                                            </td>
                                            <td className="px-3 py-3 text-slate-600 tabular-nums">{m.started_at ? hour(m.started_at) : 'bez zmian'}</td>
                                            <td className="px-3 py-3 text-right tabular-nums text-slate-600">{kw(m.before_kw)}</td>
                                            <td className="px-3 py-3 text-right tabular-nums text-slate-900 font-bold">{kw(m.at_peak_kw)}</td>
                                            <td className="px-3 py-3 text-right tabular-nums text-slate-600">{kw(m.after_kw)}</td>
                                            <td className="px-3 py-3">
                                                <div className="flex items-center gap-3">
                                                    <div className="flex-1 h-2">
                                                        <div className="h-full rounded-r" style={{ background: CURRENT, width: `${(Math.max(0, m.rise_kw ?? 0) / largestRise) * 100}%` }} />
                                                    </div>
                                                    <span className="tabular-nums text-slate-700 w-16 text-right">{kw(m.rise_kw)}</span>
                                                </div>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                        <p className="text-xs text-slate-500 mt-4">Wartości w kW, średnie z 15 minut. Krótkich skoków przy samym włączeniu maszyny tu nie widać.</p>
                        {startup.missing_meters.length > 0 && (
                            <p className="flex items-start gap-2 text-xs text-slate-600 mt-3">
                                <AlertTriangle size={14} className="text-amber-600 shrink-0" />
                                Niepełne odczyty z tego rozruchu, wyniki mogą być niedokładne: {startup.missing_meters.join(', ')}.
                            </p>
                        )}
                    </div>
                </>
            )}
        </div>
    );
};

export default StartupPage;
