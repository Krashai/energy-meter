import React, { useState } from 'react';
import { format, startOfDay, endOfDay, subDays, startOfMonth, subMonths } from 'date-fns';
import { Download, FileSpreadsheet } from 'lucide-react';
import { API_BASE } from '../config';

interface Meter {
    id: number;
    name: string;
    ip_address: string;
    location: string;
}

interface MeterGroup {
    id: number;
    name: string;
    meter_ids: number[];
}

interface ExportPageProps {
    token: string;
    meters: Meter[];
    groups: MeterGroup[];
    currentRate: number;
    onUnauthorized: () => void;
}

const labelCls = 'block text-[10px] font-black uppercase tracking-widest text-slate-400 mb-2';
const inputCls = 'w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-2.5 text-sm font-medium text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-400 transition-all';

const ExportPage: React.FC<ExportPageProps> = ({ token, meters, groups, currentRate, onUnauthorized }) => {
    const [selectedMeters, setSelectedMeters] = useState<Set<number>>(new Set());
    const [dateFrom, setDateFrom] = useState<string>(format(startOfDay(new Date()), "yyyy-MM-dd'T'HH:mm"));
    const [dateTo, setDateTo] = useState<string>(format(endOfDay(new Date()), "yyyy-MM-dd'T'HH:mm"));
    const [granularity, setGranularity] = useState<string>('1h');
    const [isExporting, setIsExporting] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const toggleMeter = (id: number) => {
        const next = new Set(selectedMeters);
        if (next.has(id)) next.delete(id);
        else next.add(id);
        setSelectedMeters(next);
    };

    const toggleGroup = (groupMeterIds: number[]) => {
        const next = new Set(selectedMeters);
        const allSelected = groupMeterIds.every(id => next.has(id));
        if (allSelected) groupMeterIds.forEach(id => next.delete(id));
        else groupMeterIds.forEach(id => next.add(id));
        setSelectedMeters(next);
    };

    const selectAllMeters = () => {
        if (selectedMeters.size === meters.length) setSelectedMeters(new Set());
        else setSelectedMeters(new Set(meters.map(m => m.id)));
    };

    const setPreset = (type: string) => {
        const now = new Date();
        let from: Date, to: Date;
        switch (type) {
            case 'today':     from = startOfDay(now);          to = endOfDay(now);                              break;
            case 'yesterday': from = startOfDay(subDays(now, 1)); to = endOfDay(subDays(now, 1));              break;
            case 'last7':     from = startOfDay(subDays(now, 7)); to = endOfDay(now);                          break;
            case 'thisMonth': from = startOfMonth(now);         to = endOfDay(now);                            break;
            case 'prevMonth': from = startOfMonth(subMonths(now, 1)); to = endOfDay(subDays(startOfMonth(now), 1)); break;
            default: return;
        }
        setDateFrom(format(from, "yyyy-MM-dd'T'HH:mm"));
        setDateTo(format(to, "yyyy-MM-dd'T'HH:mm"));
    };

    const handleExport = async () => {
        if (selectedMeters.size === 0) return alert('Wybierz przynajmniej jeden licznik');
        setIsExporting(true);
        setError(null);
        try {
            const response = await fetch(`${API_BASE}/reports/export`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
                body: JSON.stringify({
                    meter_ids: Array.from(selectedMeters),
                    date_from: new Date(dateFrom).toISOString(),
                    date_to: new Date(dateTo).toISOString(),
                    granularity,
                    rate_pln_per_kwh: currentRate,
                }),
            });
            if (response.status === 401) { onUnauthorized(); return; }
            if (!response.ok) throw new Error('Błąd podczas generowania raportu');
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `raport_energii_${format(new Date(), 'yyyyMMdd_HHmm')}.csv`;
            document.body.appendChild(a);
            a.click();
            a.remove();
        } catch (err: any) {
            setError(err.message);
        } finally {
            setIsExporting(false);
        }
    };

    return (
        <div className="max-w-3xl mx-auto space-y-6 animate-in fade-in slide-in-from-bottom-2 duration-500">
            {/* Header */}
            <div className="flex items-center gap-4">
                <div className="w-1.5 h-6 bg-blue-600 rounded-full" />
                <span className="text-[11px] font-black uppercase tracking-[0.4em] text-slate-400">Eksport Danych CSV</span>
            </div>

            <div className="bg-white rounded-[2.5rem] border border-slate-100 shadow-sm p-8 space-y-8">
                {/* Groups quick select */}
                {groups.length > 0 && (
                    <div>
                        <label className={labelCls}>Szybki wybór grupy</label>
                        <div className="flex flex-wrap gap-2">
                            {groups.map(g => {
                                const active = g.meter_ids.every(id => selectedMeters.has(id));
                                return (
                                    <button
                                        key={g.id}
                                        onClick={() => toggleGroup(g.meter_ids)}
                                        className={`px-4 py-1.5 rounded-xl text-[11px] font-black uppercase tracking-widest border transition-all ${
                                            active
                                                ? 'bg-slate-900 text-white border-slate-900'
                                                : 'bg-slate-50 text-slate-500 border-slate-200 hover:border-slate-400'
                                        }`}
                                    >
                                        {g.name}
                                    </button>
                                );
                            })}
                        </div>
                    </div>
                )}

                {/* Meter list */}
                <div>
                    <div className="flex items-center justify-between mb-2">
                        <label className={labelCls}>Liczniki</label>
                        <button
                            onClick={selectAllMeters}
                            className="text-[10px] font-black uppercase tracking-widest text-blue-500 hover:text-blue-700 transition-colors"
                        >
                            {selectedMeters.size === meters.length ? 'Odznacz wszystkie' : 'Zaznacz wszystkie'}
                        </button>
                    </div>
                    <div className="border border-slate-100 rounded-2xl overflow-hidden divide-y divide-slate-50 max-h-52 overflow-y-auto">
                        {meters.map(m => (
                            <label
                                key={m.id}
                                className="flex items-center gap-3 px-5 py-3 cursor-pointer hover:bg-slate-50 transition-colors"
                            >
                                <input
                                    type="checkbox"
                                    checked={selectedMeters.has(m.id)}
                                    onChange={() => toggleMeter(m.id)}
                                    className="rounded border-slate-300 text-blue-600 focus:ring-blue-500/20"
                                />
                                <span className="text-sm font-black text-slate-900 uppercase tracking-wide">{m.name}</span>
                                {m.location && <span className="text-[10px] font-black uppercase tracking-widest text-slate-400">{m.location}</span>}
                                <span className="ml-auto text-[10px] font-mono text-slate-300">{m.ip_address}</span>
                            </label>
                        ))}
                    </div>
                    <p className="text-[10px] font-black uppercase tracking-widest text-slate-300 mt-2">
                        Wybrano {selectedMeters.size} z {meters.length} liczników
                    </p>
                </div>

                <div className="border-t border-slate-50" />

                {/* Date range */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div>
                        <label className={labelCls}>Data od</label>
                        <input type="datetime-local" className={inputCls} value={dateFrom} onChange={e => setDateFrom(e.target.value)} />
                    </div>
                    <div>
                        <label className={labelCls}>Data do</label>
                        <input type="datetime-local" className={inputCls} value={dateTo} onChange={e => setDateTo(e.target.value)} />
                    </div>
                    <div>
                        <label className={labelCls}>Krok</label>
                        <select className={inputCls} value={granularity} onChange={e => setGranularity(e.target.value)}>
                            <option value="15m">15 minut</option>
                            <option value="1h">1 godzina</option>
                            <option value="1d">1 dzień</option>
                        </select>
                    </div>
                </div>

                {/* Presets */}
                <div>
                    <label className={labelCls}>Szybkie zakresy</label>
                    <div className="flex flex-wrap gap-2">
                        {[
                            { key: 'today', label: 'Dzisiaj' },
                            { key: 'yesterday', label: 'Wczoraj' },
                            { key: 'last7', label: 'Ostatnie 7 dni' },
                            { key: 'thisMonth', label: 'Bieżący miesiąc' },
                            { key: 'prevMonth', label: 'Poprzedni miesiąc' },
                        ].map(({ key, label }) => (
                            <button
                                key={key}
                                onClick={() => setPreset(key)}
                                className="px-4 py-1.5 rounded-xl text-[11px] font-black uppercase tracking-widest border border-slate-200 bg-slate-50 text-slate-500 hover:border-slate-400 hover:text-slate-700 transition-all"
                            >
                                {label}
                            </button>
                        ))}
                    </div>
                </div>

                {error && (
                    <div className="bg-rose-50 border border-rose-100 text-rose-600 text-[11px] font-black uppercase tracking-widest rounded-2xl px-6 py-4">
                        {error}
                    </div>
                )}

                <button
                    onClick={handleExport}
                    disabled={isExporting || selectedMeters.size === 0}
                    className="w-full flex items-center justify-center gap-2 bg-slate-900 text-white font-black text-[11px] uppercase tracking-widest px-6 py-3.5 rounded-2xl hover:bg-slate-700 transition-all active:scale-[0.98] disabled:opacity-40"
                >
                    <Download size={14} />
                    {isExporting ? 'Generowanie CSV...' : 'Pobierz raport CSV'}
                </button>
            </div>
        </div>
    );
};

export default ExportPage;
