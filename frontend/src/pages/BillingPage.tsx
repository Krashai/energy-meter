import React, { useEffect, useState } from 'react';
import { addMonths, format, startOfMonth } from 'date-fns';
import { pl } from 'date-fns/locale';
import { AlertTriangle, ChevronLeft, ChevronRight } from 'lucide-react';
import { API_BASE } from '../config';

interface Statement {
    in_progress: boolean;
    has_data: boolean;
    quarters: number;
    incomplete_quarters: number;
    energy_kwh: number;
    rate_pln_per_kwh: number;
    cost_pln: number;
    contracted_power_kw: number | null;
    peak_kw: number | null;
    peak_time: string | null;
    excess: { quarters: number; max_kw: number; charged_kw: number } | null;
    inductive_kvarh: number | null;
    capacitive_kvarh: number | null;
    tg_phi: number | null;
    tg_phi_limit: number;
    inductive_excess_kvarh: number | null;
    standstill: { count: number; production_count: number; energy_kwh: number; cost_pln: number; share_pct: number | null };
    meters: { meter_id: number; name: string; energy_kwh: number | null }[];
}

interface BillingPageProps {
    token: string;
    onUnauthorized: () => void;
}

const number = (value: number, digits = 0) =>
    value.toLocaleString('pl-PL', { minimumFractionDigits: digits, maximumFractionDigits: digits, useGrouping: true });
const amount = (value: number | null, unit: string, digits = 0) =>
    (value === null ? 'brak danych' : `${number(value, digits)} ${unit}`);

// Billing follows the clock of the plant, whatever the clock of the browser says
const plantTime = (moment: number, options: Intl.DateTimeFormatOptions) =>
    new Date(moment).toLocaleString('pl-PL', { timeZone: 'Europe/Warsaw', ...options });
const quarterOf = (iso: string) => {
    const start = Date.parse(iso);
    const clock: Intl.DateTimeFormatOptions = { hour: '2-digit', minute: '2-digit' };
    const day = plantTime(start, { day: 'numeric', month: 'long' });
    return `${day}, ${plantTime(start, clock)}–${plantTime(start + 15 * 60_000, clock)}`;
};

const Section: React.FC<{ title: string; children: React.ReactNode }> = ({ title, children }) => (
    <section className="bg-white rounded-3xl border border-slate-100 shadow-sm px-8 py-6">
        <h2 className="text-sm font-black text-slate-900 mb-2">{title}</h2>
        <dl className="divide-y divide-slate-100">{children}</dl>
    </section>
);

const Row: React.FC<{ label: string; value: string; note?: string; alert?: boolean }> = ({ label, value, note, alert }) => (
    <div className="flex items-baseline justify-between gap-6 py-3">
        <dt className="text-sm text-slate-700">
            {label}
            {note && <span className="block text-xs text-slate-500 mt-0.5">{note}</span>}
        </dt>
        <dd className={`text-base font-bold tabular-nums whitespace-nowrap ${alert ? 'text-rose-600' : 'text-slate-900'}`}>
            {alert && <AlertTriangle size={14} className="inline mr-1.5 -mt-0.5" aria-label="Przekroczenie" />}
            {value}
        </dd>
    </div>
);

const Notice: React.FC<{ children: React.ReactNode }> = ({ children }) => (
    <p className="bg-amber-50 border border-amber-100 text-amber-900 text-sm rounded-2xl px-6 py-4">{children}</p>
);

const BillingPage: React.FC<BillingPageProps> = ({ token, onUnauthorized }) => {
    // The invoice that waits for a check is usually the one for last month
    const [month, setMonth] = useState(() => addMonths(startOfMonth(new Date()), -1));
    const [statement, setStatement] = useState<Statement | null>(null);
    const [error, setError] = useState<string | null>(null);
    const key = format(month, 'yyyy-MM');

    useEffect(() => {
        const request = new AbortController();
        setStatement(null);
        setError(null);
        fetch(`${API_BASE}/reports/monthly?month=${key}`, {
            headers: { 'Authorization': `Bearer ${token}` },
            signal: request.signal,
        })
            .then(async (response) => {
                if (response.status === 401) { onUnauthorized(); return; }
                if (!response.ok) throw new Error();
                setStatement(await response.json());
            })
            .catch(() => { if (!request.signal.aborted) setError('Nie udało się pobrać zestawienia. Spróbuj ponownie za chwilę.'); });
        return () => request.abort();
    }, [key, token]);

    const arrow = 'w-10 h-10 rounded-xl border border-slate-200 flex items-center justify-center text-slate-600 hover:bg-slate-50 transition-all disabled:opacity-30';
    const s = statement;
    const silent = s?.meters.filter(m => m.energy_kwh === null) ?? [];
    const power = s?.contracted_power_kw ?? null;

    return (
        <div className="max-w-3xl mx-auto space-y-6 animate-in fade-in slide-in-from-bottom-2 duration-500">
            <div className="flex items-center gap-4">
                <div className="w-1.5 h-6 bg-blue-600 rounded-full" />
                <h1 className="text-[11px] font-black uppercase tracking-[0.4em] text-slate-400">Rozliczenie miesiąca</h1>
            </div>

            <div className="flex items-center gap-4">
                <button className={arrow} aria-label="Poprzedni miesiąc" onClick={() => setMonth(m => addMonths(m, -1))}><ChevronLeft size={18} /></button>
                <p className="text-2xl font-black tracking-tight text-slate-900 min-w-[14rem] text-center" aria-live="polite">
                    {format(month, 'LLLL yyyy', { locale: pl })}
                </p>
                <button className={arrow} aria-label="Następny miesiąc" disabled={addMonths(month, 1) > new Date()} onClick={() => setMonth(m => addMonths(m, 1))}><ChevronRight size={18} /></button>
            </div>

            {error && <p role="alert" className="bg-rose-50 border border-rose-100 text-rose-700 text-sm rounded-2xl px-6 py-4">{error}</p>}
            {!s && !error && <p className="text-sm text-slate-500">Liczę zestawienie…</p>}
            {s && !s.has_data && <Notice>Brak odczytów liczników z tego miesiąca.</Notice>}

            {s && s.has_data && (
                <>
                    {s.in_progress && <Notice>Miesiąc jeszcze trwa. Wartości obejmują czas do ostatniego pełnego kwadransa.</Notice>}
                    {s.incomplete_quarters > 0 && (
                        <Notice>
                            Brakuje części odczytów: {number(s.incomplete_quarters)} z {number(s.quarters)} kwadransów.
                            Zużycie z przerw rozkładam po równo, więc prawdziwy szczyt mocy mógł być wyższy.
                        </Notice>
                    )}

                    {silent.length > 0 && (
                        <Notice>
                            Bez odczytów w tym miesiącu: {silent.map(m => m.name).join(', ')}. Zestawienie ich nie obejmuje.
                            Liczniki przyłącza wybierzesz w Ustawienia &gt; Ogólne.
                        </Notice>
                    )}

                    <Section title="Energia czynna">
                        <Row label="Zużycie" value={amount(s.energy_kwh, 'kWh')} />
                        <Row label="Koszt energii" value={amount(s.cost_pln, 'zł', 2)}
                            note={`Przy obecnej stawce ${number(s.rate_pln_per_kwh, 2)} zł/kWh, bez opłat stałych i kar`} />
                    </Section>

                    <Section title="Moc">
                        <Row label="Moc umowna przyłącza" value={power === null ? 'nie wpisano' : amount(power, 'kW')}
                            note={power === null ? 'Wpisz ją w Ustawienia > Ogólne, żeby zobaczyć przekroczenia' : undefined} />
                        <Row label="Szczyt miesiąca" value={amount(s.peak_kw, 'kW', 1)}
                            alert={!!s.excess && s.excess.quarters > 0}
                            note={[
                                s.peak_time && `Średnia z kwadransa: ${quarterOf(s.peak_time)}`,
                                power !== null && s.peak_kw !== null && `${number((s.peak_kw / power) * 100)}% mocy umownej`,
                            ].filter(Boolean).join(' · ')} />
                        {s.excess && <Row label="Kwadranse powyżej mocy umownej" value={number(s.excess.quarters)} />}
                        {s.excess && s.excess.quarters > 0 && (
                            <>
                                <Row label="Największe przekroczenie" value={amount(s.excess.max_kw, 'kW', 1)} />
                                <Row label="Suma 10 największych przekroczeń" value={amount(s.excess.charged_kw, 'kW', 1)}
                                    note="Po jednym z każdej godziny. Dystrybutor mnoży ją przez składnik stały stawki sieciowej" />
                            </>
                        )}
                    </Section>

                    <Section title="Energia bierna">
                        <Row label="Indukcyjna" value={amount(s.inductive_kvarh, 'kvarh')} />
                        <Row label="tg φ" value={s.tg_phi === null ? 'brak danych' : number(s.tg_phi, 2)}
                            alert={(s.inductive_excess_kvarh ?? 0) > 0}
                            note={`Bez opłat do ${number(s.tg_phi_limit, 1)}, chyba że umowa podaje mniej`} />
                        {(s.inductive_excess_kvarh ?? 0) > 0 && (
                            <Row label={`Nadwyżka ponad tg φ ${number(s.tg_phi_limit, 1)}`} value={amount(s.inductive_excess_kvarh, 'kvarh')} />
                        )}
                        <Row label="Pojemnościowa" value={amount(s.capacitive_kvarh, 'kvarh')} note="Płatna w całości" />
                    </Section>

                    <Section title="Postoje">
                        <Row label="Zużycie w postojach" value={amount(s.standstill.energy_kwh, 'kWh')}
                            note={`Postoje w tym miesiącu: ${s.standstill.count}. Weekendy z produkcją, niewliczone: ${s.standstill.production_count}`} />
                        <Row label="Udział w zużyciu miesiąca" value={s.standstill.share_pct === null ? 'brak danych' : `${number(s.standstill.share_pct, 1)}%`} />
                        <Row label="Koszt postojów" value={amount(s.standstill.cost_pln, 'zł', 2)} />
                    </Section>

                    <Section title="Policzone z liczników">
                        {s.meters.map(m => <Row key={m.meter_id} label={m.name} value={amount(m.energy_kwh, 'kWh')} />)}
                    </Section>
                </>
            )}
        </div>
    );
};

export default BillingPage;
