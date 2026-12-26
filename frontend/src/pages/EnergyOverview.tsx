import React, { useMemo } from 'react';
import { Zap, AlertTriangle, CheckCircle2, TrendingUp } from 'lucide-react';
import { useTopologyLive, LiveEvent } from './topology/useTopologyLive';

interface Meter {
    id: number;
    name: string;
    location: string;
    contracted_power_kw: number;
    parent_meter_id?: number | null;
}

interface EnergyOverviewProps {
    token: string;
    meters: Meter[];
    thdThreshold: number;
    onUnauthorized: () => void;
}

function getQuality(live: LiveEvent | undefined, thdThreshold: number) {
    if (!live) return { label: 'Brak danych', cls: 'bg-slate-50 text-slate-400 border-slate-100', dot: 'bg-slate-300' };
    if (live.harmonic_alarmed) return { label: 'Alarm THD', cls: 'bg-rose-50 text-rose-600 border-rose-100', dot: 'bg-rose-500' };
    if (live.thd_voltage_avg != null && live.thd_voltage_avg > thdThreshold) return { label: 'Uwaga THD', cls: 'bg-amber-50 text-amber-600 border-amber-100', dot: 'bg-amber-400' };
    return { label: 'Jakość OK', cls: 'bg-emerald-50 text-emerald-600 border-emerald-100', dot: 'bg-emerald-500' };
}

function colSpan(count: number) {
    if (count === 1) return 'col-span-full';
    if (count === 2) return 'col-span-1';
    return 'col-span-1';
}

const EnergyOverview: React.FC<EnergyOverviewProps> = ({ token, meters, thdThreshold, onUnauthorized }) => {
    const { liveData, connectionLost } = useTopologyLive(token, onUnauthorized);

    const rootMeters = useMemo(() => meters.filter(m => !m.parent_meter_id), [meters]);

    const childrenByParent = useMemo(() => {
        const map = new Map<number, Meter[]>();
        meters.forEach(m => {
            if (m.parent_meter_id) {
                const list = map.get(m.parent_meter_id) ?? [];
                map.set(m.parent_meter_id, [...list, m]);
            }
        });
        return map;
    }, [meters]);

    const totalPower = useMemo(
        () => rootMeters.reduce((s, m) => s + (liveData.get(m.id)?.power_kw ?? 0), 0),
        [rootMeters, liveData],
    );

    const lastUpdate = useMemo(() => {
        let latest = '';
        liveData.forEach(e => { if (e.timestamp > latest) latest = e.timestamp; });
        return latest;
    }, [liveData]);

    if (meters.length === 0) {
        return (
            <div className="text-center py-40 bg-white rounded-[3rem] border-2 border-dashed border-slate-100">
                <div className="w-20 h-20 bg-slate-50 rounded-full flex items-center justify-center mx-auto mb-6">
                    <Zap size={32} className="text-slate-200" />
                </div>
                <p className="text-xs font-black uppercase tracking-[0.3em] text-slate-400">Brak skonfigurowanych liczników</p>
            </div>
        );
    }

    const gridCols = rootMeters.length === 1 ? 'grid-cols-1' : rootMeters.length === 2 ? 'grid-cols-2' : 'grid-cols-1 md:grid-cols-2 xl:grid-cols-3';

    return (
        <div className="space-y-8 animate-in fade-in slide-in-from-bottom-2 duration-500">
            {/* Section header */}
            <div className="flex items-center justify-between">
                <div className="flex items-center gap-4">
                    <div className="w-1.5 h-6 bg-blue-600 rounded-full" />
                    <span className="text-[11px] font-black uppercase tracking-[0.4em] text-slate-400">Aktualny Stan Zakładu</span>
                </div>
                <div className="flex items-center gap-3">
                    {lastUpdate && (
                        <span className="text-[10px] font-black uppercase tracking-widest text-slate-300">
                            {new Date(lastUpdate).toLocaleTimeString('pl-PL')}
                        </span>
                    )}
                    <div className="flex items-center gap-1.5 px-3 py-1 rounded-full border border-slate-100 bg-slate-50">
                        <span className={`w-1.5 h-1.5 rounded-full ${liveData.size > 0 ? 'bg-emerald-500 animate-pulse' : 'bg-slate-300'}`} />
                        <span className="text-[9px] font-black uppercase tracking-widest text-slate-400">{connectionLost ? 'Brak połączenia' : liveData.size > 0 ? 'Live' : 'Oczekiwanie'}</span>
                    </div>
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
                {/* P_total KPI card */}
                <div className="lg:col-span-3">
                    <div className="bg-white rounded-[2.5rem] border border-slate-100 shadow-sm p-10 h-full flex flex-col justify-between hover:shadow-[0_20px_50px_-12px_rgba(0,0,0,0.05)] transition-all duration-500">
                        <div>
                            <div className="w-10 h-10 bg-slate-900 rounded-2xl flex items-center justify-center mb-8">
                                <Zap size={16} className="text-white" strokeWidth={2.5} />
                            </div>
                            <p className="text-[9px] font-black uppercase tracking-widest text-slate-400 mb-2">Sumaryczny Pobór</p>
                            <div className="flex items-end gap-2 leading-none">
                                <span className="text-6xl font-black font-mono tracking-tighter tabular-nums text-slate-900">
                                    {liveData.size > 0 ? totalPower.toFixed(1) : '–'}
                                </span>
                                <span className="text-[10px] font-bold uppercase text-slate-300 mb-2">kW</span>
                            </div>
                        </div>
                        <div className="border-t border-slate-50 pt-4 mt-6">
                            <p className="text-[10px] font-black uppercase tracking-widest text-slate-300">
                                {rootMeters.length} transformator{rootMeters.length === 1 ? '' : rootMeters.length < 5 ? 'y' : 'ów'}
                            </p>
                        </div>
                    </div>
                </div>

                {/* Transformer cards */}
                <div className="lg:col-span-9">
                    <div className={`grid ${gridCols} gap-6`}>
                        {rootMeters.map(tr => {
                            const live = liveData.get(tr.id);
                            const loadPct = live ? Math.min((live.power_kw / tr.contracted_power_kw) * 100, 100) : 0;
                            const quality = getQuality(live, thdThreshold);

                            const loadBarColor = loadPct >= 90
                                ? 'bg-rose-500 shadow-[0_0_15px_rgba(225,29,72,0.3)]'
                                : loadPct >= 75
                                ? 'bg-amber-400'
                                : 'bg-emerald-500 shadow-[0_0_15px_rgba(16,185,129,0.2)]';

                            const children = childrenByParent.get(tr.id) ?? [];
                            const top3 = children
                                .map(c => ({ meter: c, live: liveData.get(c.id) }))
                                .filter((x): x is { meter: Meter; live: LiveEvent } => x.live !== undefined)
                                .sort((a, b) => b.live.power_kw - a.live.power_kw)
                                .slice(0, 3);

                            return (
                                <div key={tr.id} className="bg-white rounded-[2.5rem] border border-slate-100 shadow-sm hover:shadow-[0_25px_50px_rgb(0,0,0,0.06)] transition-all duration-500 overflow-hidden flex flex-col">
                                    {/* Card body */}
                                    <div className="p-8 flex-1">
                                        {/* Header */}
                                        <div className="flex items-start justify-between mb-6">
                                            <div>
                                                <h3 className="text-lg font-black tracking-tight uppercase text-slate-900 leading-none">{tr.name}</h3>
                                                {tr.location && <p className="text-[10px] font-black uppercase tracking-widest text-slate-300 mt-1">{tr.location}</p>}
                                            </div>
                                            <span className={`flex items-center gap-1.5 px-3 py-1.5 rounded-full border text-[9px] font-black uppercase tracking-widest ${quality.cls}`}>
                                                <span className={`w-1.5 h-1.5 rounded-full ${quality.dot}`} />
                                                {quality.label}
                                            </span>
                                        </div>

                                        {/* Power value */}
                                        <div className="flex items-end gap-2 leading-none mb-4">
                                            <span className="text-4xl font-black font-mono tracking-tighter tabular-nums text-slate-900">
                                                {live?.power_kw?.toFixed(1) ?? '–'}
                                            </span>
                                            <span className="text-[10px] font-bold uppercase text-slate-300 mb-1">/ {tr.contracted_power_kw} kW</span>
                                        </div>

                                        {/* Load bar */}
                                        <div className="mb-1 flex justify-between items-center">
                                            <p className="text-[9px] font-black uppercase tracking-widest text-slate-400">Obciążenie</p>
                                            <p className="text-[11px] font-black font-mono text-slate-900">{loadPct.toFixed(0)}%</p>
                                        </div>
                                        <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
                                            <div
                                                className={`h-full rounded-full transition-all duration-1000 ease-out ${loadBarColor}`}
                                                style={{ width: `${loadPct}%` }}
                                            />
                                        </div>
                                    </div>

                                    {/* TOP 3 footer */}
                                    {top3.length > 0 && (
                                        <div className="bg-slate-50 border-t border-slate-100 px-8 py-4 space-y-2">
                                            <p className="text-[9px] font-black uppercase tracking-widest text-slate-400 mb-3 flex items-center gap-2">
                                                <TrendingUp size={10} className="text-slate-300" />
                                                Top odpływy
                                            </p>
                                            {top3.map(({ meter, live: childLive }, idx) => (
                                                <div key={meter.id} className="flex items-center justify-between">
                                                    <div className="flex items-center gap-2">
                                                        <span className="text-[9px] font-black text-slate-300 w-4">#{idx + 1}</span>
                                                        <span className="text-[11px] font-black uppercase tracking-wide text-slate-600 truncate max-w-[140px]">{meter.name}</span>
                                                    </div>
                                                    <span className="text-[11px] font-black font-mono text-slate-900">{childLive.power_kw.toFixed(1)} kW</span>
                                                </div>
                                            ))}
                                        </div>
                                    )}
                                    {top3.length === 0 && children.length === 0 && (
                                        <div className="bg-slate-50 border-t border-slate-100 px-8 py-4">
                                            <p className="text-[10px] font-black uppercase tracking-widest text-slate-300">Brak podliczników</p>
                                        </div>
                                    )}
                                </div>
                            );
                        })}
                    </div>
                </div>
            </div>
        </div>
    );
};

export default EnergyOverview;
