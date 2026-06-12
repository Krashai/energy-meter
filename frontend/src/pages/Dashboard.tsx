import React, { useState, useRef, useEffect } from 'react';
import { ComposedChart, Line, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { BarChart2, Download, Zap, TrendingUp, Clock, ChevronDown, LayoutDashboard, Layers, Radio, X } from 'lucide-react';
import EnergyOverview from './EnergyOverview';
import { API_BASE } from '../config';

interface Meter {
    id: number;
    name: string;
    ip_address: string;
    location: string;
    contracted_power_kw: number;
    last_seen?: string;
    last_error?: string;
}

interface MeterGroup {
    id: number;
    name: string;
    meter_ids: number[];
}

interface ReportDataPoint {
    time: string;
    active_energy_kwh: number;
    cost_pln: number;
    avg_power_kw: number;
    max_power_kw: number;
}

interface ReportResponse {
    device_name: string;
    total_energy_kwh: number;
    total_cost_pln: number;
    max_power_kw: number;
    data: ReportDataPoint[];
}

interface DashboardProps {
    token: string;
    meters: Meter[];
    groups: MeterGroup[];
    currentRate: number;
    thdThreshold: number;
    onUnauthorized: () => void;
}

const inputCls = 'w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-2.5 text-sm font-medium text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-400 transition-all';
const labelCls = 'block text-[10px] font-black uppercase tracking-widest text-slate-400 mb-2';

function getMeterStatus(meter: Meter): 'online' | 'partial' | 'offline' {
    if (meter.last_error) return 'offline';
    if (!meter.last_seen) return 'offline';
    const diff = (Date.now() - new Date(meter.last_seen).getTime()) / 60000;
    if (diff < 2) return 'online';
    if (diff < 15) return 'partial';
    return 'offline';
}

const STATUS_DOT: Record<string, string> = {
    online:  'bg-emerald-500',
    partial: 'bg-amber-400',
    offline: 'bg-slate-300',
};

// ── Custom source picker ──────────────────────────────────────────────────────

interface SourcePickerProps {
    value: string;
    onChange: (v: string) => void;
    meters: Meter[];
    groups: MeterGroup[];
}

function getLabel(value: string, meters: Meter[], groups: MeterGroup[]): string {
    if (!value) return 'Widok ogólny';
    const [type, idStr] = value.split(':');
    const id = parseInt(idStr);
    if (type === 'group') return groups.find(g => g.id === id)?.name ?? 'Grupa';
    if (type === 'meter') {
        const m = meters.find(m => m.id === id);
        return m ? m.name : 'Licznik';
    }
    return 'Widok ogólny';
}

const SourcePicker: React.FC<SourcePickerProps> = ({ value, onChange, meters, groups }) => {
    const [open, setOpen] = useState(false);
    const ref = useRef<HTMLDivElement>(null);

    useEffect(() => {
        const handler = (e: MouseEvent) => {
            if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
        };
        document.addEventListener('mousedown', handler);
        return () => document.removeEventListener('mousedown', handler);
    }, []);

    const select = (v: string) => { onChange(v); setOpen(false); };

    const label = getLabel(value, meters, groups);
    const isActive = value !== '';

    return (
        <div ref={ref} className="relative flex-1 min-w-[220px]">
            <p className={labelCls}>Źródło danych</p>

            {/* Trigger */}
            <button
                type="button"
                onClick={() => setOpen(o => !o)}
                className={`w-full flex items-center gap-3 px-4 py-2.5 rounded-xl border text-sm font-black uppercase tracking-wide transition-all text-left ${
                    isActive
                        ? 'bg-slate-900 text-white border-slate-900 shadow-sm'
                        : 'bg-slate-50 text-slate-500 border-slate-200 hover:border-slate-400 hover:text-slate-700'
                }`}
            >
                {isActive
                    ? <Radio size={13} className="shrink-0 opacity-70" />
                    : <LayoutDashboard size={13} className="shrink-0" />
                }
                <span className="flex-1 truncate">{label}</span>
                {isActive
                    ? (
                        <span
                            role="button"
                            onClick={e => { e.stopPropagation(); select(''); }}
                            className="shrink-0 w-5 h-5 rounded-full bg-white/20 hover:bg-white/30 flex items-center justify-center transition-colors"
                        >
                            <X size={10} />
                        </span>
                    )
                    : <ChevronDown size={13} className={`shrink-0 transition-transform duration-200 ${open ? 'rotate-180' : ''}`} />
                }
            </button>

            {/* Dropdown panel */}
            {open && (
                <div className="absolute top-full left-0 mt-2 z-50 bg-white rounded-2xl border border-slate-100 shadow-[0_8px_30px_rgba(0,0,0,0.08)] overflow-hidden min-w-[280px] max-h-80 overflow-y-auto">
                    {/* Dashboard option */}
                    <button
                        onClick={() => select('')}
                        className={`w-full flex items-center gap-3 px-4 py-3 text-left transition-colors hover:bg-slate-50 ${!value ? 'bg-slate-50' : ''}`}
                    >
                        <div className="w-6 h-6 rounded-lg bg-slate-100 flex items-center justify-center shrink-0">
                            <LayoutDashboard size={11} className="text-slate-500" />
                        </div>
                        <div>
                            <p className="text-[11px] font-black uppercase tracking-widest text-slate-700">Widok ogólny</p>
                            <p className="text-[10px] text-slate-400">Dashboard — wszystkie transformatory</p>
                        </div>
                        {!value && <div className="ml-auto w-1.5 h-1.5 rounded-full bg-blue-500" />}
                    </button>

                    {/* Groups */}
                    {groups.length > 0 && (
                        <>
                            <div className="px-4 py-2 border-t border-slate-50">
                                <p className="text-[9px] font-black uppercase tracking-widest text-slate-300 flex items-center gap-1.5">
                                    <Layers size={9} /> Grupy liczników
                                </p>
                            </div>
                            {groups.map(g => {
                                const active = value === `group:${g.id}`;
                                return (
                                    <button
                                        key={g.id}
                                        onClick={() => select(`group:${g.id}`)}
                                        className={`w-full flex items-center gap-3 px-4 py-2.5 text-left transition-colors hover:bg-slate-50 ${active ? 'bg-slate-50' : ''}`}
                                    >
                                        <div className="w-6 h-6 rounded-lg bg-blue-50 flex items-center justify-center shrink-0">
                                            <Layers size={11} className="text-blue-500" />
                                        </div>
                                        <p className="text-[11px] font-black uppercase tracking-widest text-slate-700 truncate">{g.name}</p>
                                        {active && <div className="ml-auto w-1.5 h-1.5 rounded-full bg-blue-500 shrink-0" />}
                                    </button>
                                );
                            })}
                        </>
                    )}

                    {/* Individual meters */}
                    {meters.length > 0 && (
                        <>
                            <div className="px-4 py-2 border-t border-slate-50">
                                <p className="text-[9px] font-black uppercase tracking-widest text-slate-300 flex items-center gap-1.5">
                                    <Radio size={9} /> Pojedyncze liczniki
                                </p>
                            </div>
                            {meters.map(m => {
                                const status = getMeterStatus(m);
                                const active = value === `meter:${m.id}`;
                                return (
                                    <button
                                        key={m.id}
                                        onClick={() => select(`meter:${m.id}`)}
                                        className={`w-full flex items-center gap-3 px-4 py-2.5 text-left transition-colors hover:bg-slate-50 ${active ? 'bg-slate-50' : ''}`}
                                    >
                                        <span className={`w-2 h-2 rounded-full shrink-0 ${STATUS_DOT[status]}`} />
                                        <div className="flex-1 min-w-0">
                                            <p className="text-[11px] font-black uppercase tracking-widest text-slate-700 truncate">{m.name}</p>
                                            {m.location && <p className="text-[10px] text-slate-400 truncate">{m.location}</p>}
                                        </div>
                                        {active && <div className="ml-auto w-1.5 h-1.5 rounded-full bg-blue-500 shrink-0" />}
                                    </button>
                                );
                            })}
                        </>
                    )}
                </div>
            )}
        </div>
    );
};

// ── Dashboard ─────────────────────────────────────────────────────────────────

const Dashboard: React.FC<DashboardProps> = ({ token, meters, groups, currentRate, thdThreshold, onUnauthorized }) => {
    const [selectedSource, setSelectedSource] = useState<string>('');
    const [dateFrom, setDateFrom] = useState<string>(() => {
        const d = new Date(Date.now() - 24 * 60 * 60 * 1000);
        d.setMinutes(d.getMinutes() - d.getTimezoneOffset());
        return d.toISOString().slice(0, 16);
    });
    const [dateTo, setDateTo] = useState<string>(() => {
        const d = new Date();
        d.setMinutes(d.getMinutes() - d.getTimezoneOffset());
        return d.toISOString().slice(0, 16);
    });
    const [granularity, setGranularity] = useState<string>('1h');
    const [report, setReport] = useState<ReportResponse | null>(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const handleSourceChange = (v: string) => { setSelectedSource(v); setReport(null); };

    const generateReport = async () => {
        if (!selectedSource) return;
        setLoading(true);
        setError(null);
        setReport(null);

        try {
            let idsToSend: number[] = [];
            const [type, idStr] = selectedSource.split(':');
            const id = parseInt(idStr);

            if (type === 'meter') {
                idsToSend = [id];
            } else if (type === 'group') {
                const group = groups.find(g => g.id === id);
                if (group) idsToSend = group.meter_ids;
            }

            const response = await fetch(`${API_BASE}/reports/generate`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
                body: JSON.stringify({
                    meter_ids: idsToSend,
                    date_from: new Date(dateFrom).toISOString(),
                    date_to: new Date(dateTo).toISOString(),
                    granularity,
                    rate_pln_per_kwh: currentRate,
                }),
            });

            if (response.status === 401) { onUnauthorized(); return; }
            if (!response.ok) {
                const err = await response.json();
                throw new Error(err.detail || response.statusText);
            }
            setReport(await response.json());
        } catch (err: any) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="space-y-6 animate-in fade-in slide-in-from-bottom-2 duration-500">
            {/* Filter bar */}
            <div className="bg-white rounded-[2.5rem] border border-slate-100 shadow-sm p-8">
                <div className="flex flex-wrap gap-4 items-end">
                    <SourcePicker
                        value={selectedSource}
                        onChange={handleSourceChange}
                        meters={meters}
                        groups={groups}
                    />

                    {selectedSource && (
                        <>
                            <div className="min-w-[180px]">
                                <label className={labelCls}>Od</label>
                                <input type="datetime-local" className={inputCls} value={dateFrom} onChange={e => setDateFrom(e.target.value)} />
                            </div>
                            <div className="min-w-[180px]">
                                <label className={labelCls}>Do</label>
                                <input type="datetime-local" className={inputCls} value={dateTo} onChange={e => setDateTo(e.target.value)} />
                            </div>
                            <div className="min-w-[120px]">
                                <label className={labelCls}>Krok</label>
                                <select className={inputCls} value={granularity} onChange={e => setGranularity(e.target.value)}>
                                    <option value="15m">15 minut</option>
                                    <option value="1h">1 godzina</option>
                                    <option value="1d">1 dzień</option>
                                </select>
                            </div>
                            <button
                                onClick={generateReport}
                                disabled={loading}
                                className="flex items-center gap-2 bg-slate-900 text-white font-black text-[11px] uppercase tracking-widest px-6 py-2.5 rounded-xl hover:bg-slate-700 transition-all active:scale-95 disabled:opacity-40 whitespace-nowrap"
                            >
                                <Download size={12} />
                                {loading ? 'Pobieranie...' : 'Pobierz raport'}
                            </button>
                        </>
                    )}
                </div>
            </div>

            {!selectedSource && (
                <EnergyOverview
                    token={token}
                    meters={meters}
                    thdThreshold={thdThreshold}
                    onUnauthorized={onUnauthorized}
                />
            )}

            {selectedSource && error && (
                <div className="bg-rose-50 border border-rose-100 text-rose-600 text-[11px] font-black uppercase tracking-widest rounded-2xl px-6 py-4">
                    {error}
                </div>
            )}

            {selectedSource && report && (
                <div className="space-y-6 animate-in fade-in slide-in-from-bottom-2 duration-500">
                    {/* KPI Cards */}
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                        <div className="bg-white rounded-[2.5rem] border border-slate-100 shadow-sm p-8 hover:shadow-[0_20px_50px_-12px_rgba(0,0,0,0.05)] transition-all duration-500">
                            <div className="flex items-center gap-3 mb-6">
                                <div className="w-10 h-10 bg-blue-50 border border-blue-100 rounded-2xl flex items-center justify-center">
                                    <Zap size={16} className="text-blue-600" strokeWidth={2.5} />
                                </div>
                            </div>
                            <p className="text-[9px] font-black uppercase tracking-widest text-slate-400 mb-1">Całkowita Energia</p>
                            <div className="flex items-end gap-2 leading-none">
                                <span className="text-5xl font-black font-mono tracking-tighter tabular-nums text-slate-900">{report.total_energy_kwh.toFixed(1)}</span>
                                <span className="text-[10px] font-bold uppercase text-slate-300 mb-1">kWh</span>
                            </div>
                            <p className="text-[10px] font-black uppercase tracking-widest text-slate-300 mt-3">{report.device_name}</p>
                        </div>

                        <div className="bg-white rounded-[2.5rem] border border-slate-100 shadow-sm p-8 hover:shadow-[0_20px_50px_-12px_rgba(0,0,0,0.05)] transition-all duration-500">
                            <div className="flex items-center gap-3 mb-6">
                                <div className="w-10 h-10 bg-emerald-50 border border-emerald-100 rounded-2xl flex items-center justify-center">
                                    <BarChart2 size={16} className="text-emerald-600" strokeWidth={2.5} />
                                </div>
                            </div>
                            <p className="text-[9px] font-black uppercase tracking-widest text-slate-400 mb-1">Całkowity Koszt</p>
                            <div className="flex items-end gap-2 leading-none">
                                <span className="text-5xl font-black font-mono tracking-tighter tabular-nums text-slate-900">{report.total_cost_pln.toFixed(2)}</span>
                                <span className="text-[10px] font-bold uppercase text-slate-300 mb-1">PLN</span>
                            </div>
                            <p className="text-[10px] font-black uppercase tracking-widest text-slate-300 mt-3">Stawka {currentRate} PLN/kWh</p>
                        </div>

                        <div className="bg-white rounded-[2.5rem] border border-slate-100 shadow-sm p-8 hover:shadow-[0_20px_50px_-12px_rgba(0,0,0,0.05)] transition-all duration-500">
                            <div className="flex items-center gap-3 mb-6">
                                <div className="w-10 h-10 bg-amber-50 border border-amber-100 rounded-2xl flex items-center justify-center">
                                    <TrendingUp size={16} className="text-amber-500" strokeWidth={2.5} />
                                </div>
                            </div>
                            <p className="text-[9px] font-black uppercase tracking-widest text-slate-400 mb-1">Moc Szczytowa</p>
                            <div className="flex items-end gap-2 leading-none">
                                <span className="text-5xl font-black font-mono tracking-tighter tabular-nums text-slate-900">{report.max_power_kw.toFixed(1)}</span>
                                <span className="text-[10px] font-bold uppercase text-slate-300 mb-1">kW</span>
                            </div>
                            <p className="text-[10px] font-black uppercase tracking-widest text-slate-300 mt-3">Maksimum w okresie</p>
                        </div>
                    </div>

                    {/* Chart */}
                    <div className="bg-white rounded-[2.5rem] border border-slate-100 shadow-sm p-8">
                        <div className="flex items-center gap-4 mb-8">
                            <div className="w-1.5 h-6 bg-blue-600 rounded-full" />
                            <div className="flex items-center gap-2">
                                <Clock size={14} className="text-slate-400" />
                                <span className="text-[11px] font-black uppercase tracking-[0.4em] text-slate-400">Profil Zużycia Energii i Mocy</span>
                            </div>
                        </div>
                        <div style={{ height: '420px' }}>
                            <ResponsiveContainer width="100%" height="100%">
                                <ComposedChart data={report.data}>
                                    <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                                    <XAxis
                                        dataKey="time"
                                        tickFormatter={t => new Date(t).toLocaleTimeString('pl-PL', { hour: '2-digit', minute: '2-digit' })}
                                        minTickGap={30}
                                        tick={{ fontSize: 11, fontWeight: 700, fill: '#94a3b8' }}
                                        axisLine={{ stroke: '#f1f5f9' }}
                                        tickLine={false}
                                    />
                                    <YAxis yAxisId="left" tick={{ fontSize: 11, fontWeight: 700, fill: '#94a3b8' }} axisLine={false} tickLine={false} label={{ value: 'kW', angle: -90, position: 'insideLeft', offset: 10, style: { fontSize: 10, fontWeight: 900, fill: '#cbd5e1', textTransform: 'uppercase' } }} />
                                    <YAxis yAxisId="right" orientation="right" tick={{ fontSize: 11, fontWeight: 700, fill: '#94a3b8' }} axisLine={false} tickLine={false} label={{ value: 'kWh', angle: 90, position: 'insideRight', offset: 10, style: { fontSize: 10, fontWeight: 900, fill: '#cbd5e1', textTransform: 'uppercase' } }} />
                                    <Tooltip
                                        labelFormatter={t => new Date(t).toLocaleString('pl-PL')}
                                        contentStyle={{ borderRadius: '1rem', border: '1px solid #f1f5f9', boxShadow: '0 4px 24px rgba(0,0,0,0.06)', fontSize: 11, fontWeight: 700 }}
                                    />
                                    <Legend wrapperStyle={{ fontSize: 10, fontWeight: 900, textTransform: 'uppercase', letterSpacing: '0.1em' }} />
                                    <Bar yAxisId="right" dataKey="active_energy_kwh" name="Energia (kWh)" fill="#10b981" opacity={0.15} barSize={16} radius={[4, 4, 0, 0]} />
                                    <Line yAxisId="left" type="monotone" dataKey="avg_power_kw" name="Moc Średnia (kW)" stroke="#3b82f6" strokeWidth={2} dot={false} />
                                    <Line yAxisId="left" type="monotone" dataKey="max_power_kw" name="Moc Maks. (kW)" stroke="#f59e0b" strokeWidth={2} dot={false} strokeDasharray="4 2" />
                                </ComposedChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
};

export default Dashboard;
