import React, { useState, useEffect } from 'react';
import { RefreshCw, AlertTriangle, Info, Zap } from 'lucide-react';
import { API_BASE } from '../config';

interface SystemEvent {
    time: string;
    source_type: string;
    source_id?: number;
    meter_name?: string;
    event_type: string;
    severity: 'INFO' | 'WARNING' | 'CRITICAL';
    message: string;
    duration_sec?: number;
}

interface LogsPageProps {
    token: string;
    onUnauthorized: () => void;
}

const SEVERITY_CONFIG = {
    CRITICAL: {
        rowCls: 'bg-rose-50/60 border-l-[3px] border-l-rose-400',
        badge: 'bg-rose-500 text-white',
        icon: <Zap size={10} className="shrink-0" />,
        label: 'Krytyczny',
    },
    WARNING: {
        rowCls: 'bg-amber-50/50 border-l-[3px] border-l-amber-400',
        badge: 'bg-amber-400 text-white',
        icon: <AlertTriangle size={10} className="shrink-0" />,
        label: 'Ostrzeżenie',
    },
    INFO: {
        rowCls: 'border-l-[3px] border-l-transparent',
        badge: 'bg-slate-100 text-slate-500',
        icon: <Info size={10} className="shrink-0" />,
        label: 'Info',
    },
} as const;

const EVENT_TYPE_LABELS: Record<string, string> = {
    SYSTEM_STARTUP:  'Start systemu',
    COMM_LOST:       'Utrata połączenia',
    COMM_RESTORED:   'Przywrócenie połączenia',
    DB_MAINTENANCE:  'Konserwacja bazy',
    ALARM_TRIGGERED: 'Alarm mocy',
    ALARM_CLEARED:   'Koniec alarmu',
    CONFIG_CHANGED:  'Zmiana konfiguracji',
};

function formatDuration(seconds?: number) {
    if (!seconds) return null;
    if (seconds < 60) return `${seconds}s`;
    const m = Math.floor(seconds / 60);
    const s = seconds % 60;
    return s > 0 ? `${m}m ${s}s` : `${m}m`;
}

function formatTime(iso: string) {
    const d = new Date(iso);
    const date = d.toLocaleDateString('pl-PL', { day: '2-digit', month: '2-digit', year: '2-digit' });
    const time = d.toLocaleTimeString('pl-PL', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    return { date, time };
}

const SEVERITY_ORDER = ['CRITICAL', 'WARNING', 'INFO'] as const;

const LogsPage: React.FC<LogsPageProps> = ({ token, onUnauthorized }) => {
    const [events, setEvents] = useState<SystemEvent[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [filter, setFilter] = useState<'ALL' | 'CRITICAL' | 'WARNING' | 'INFO'>('ALL');

    const fetchEvents = async () => {
        setLoading(true);
        try {
            const res = await fetch(`${API_BASE}/events?limit=100`, {
                headers: { Authorization: `Bearer ${token}` },
            });
            if (res.status === 401) { onUnauthorized(); return; }
            if (!res.ok) throw new Error('Błąd podczas pobierania logów');
            setEvents(await res.json());
            setError(null);
        } catch (err: any) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchEvents();
        const interval = setInterval(fetchEvents, 60000);
        return () => clearInterval(interval);
    }, []);

    const counts = {
        CRITICAL: events.filter(e => e.severity === 'CRITICAL').length,
        WARNING:  events.filter(e => e.severity === 'WARNING').length,
        INFO:     events.filter(e => e.severity === 'INFO').length,
    };

    const visible = filter === 'ALL' ? events : events.filter(e => e.severity === filter);

    return (
        <div className="space-y-6 animate-in fade-in slide-in-from-bottom-2 duration-500">

            {/* Header row */}
            <div className="flex items-center justify-between">
                <div className="flex items-center gap-4">
                    <div className="w-1.5 h-6 bg-blue-600 rounded-full" />
                    <span className="text-[11px] font-black uppercase tracking-[0.4em] text-slate-400">Dziennik Zdarzeń</span>
                </div>
                <button
                    onClick={fetchEvents}
                    disabled={loading}
                    className="flex items-center gap-2 px-4 py-2 rounded-xl border border-slate-200 bg-white text-[11px] font-black uppercase tracking-widest text-slate-500 hover:border-slate-400 hover:text-slate-700 transition-all disabled:opacity-40"
                >
                    <RefreshCw size={12} className={loading ? 'animate-spin' : ''} />
                    {loading ? 'Odświeżanie...' : 'Odśwież'}
                </button>
            </div>

            {/* Severity KPI + filter pills */}
            <div className="flex items-center gap-3 flex-wrap">
                {/* All */}
                <button
                    onClick={() => setFilter('ALL')}
                    className={`px-4 py-2 rounded-xl text-[11px] font-black uppercase tracking-widest border transition-all ${
                        filter === 'ALL'
                            ? 'bg-slate-900 text-white border-slate-900'
                            : 'bg-white text-slate-400 border-slate-200 hover:border-slate-400'
                    }`}
                >
                    Wszystkie <span className="ml-1 opacity-60">{events.length}</span>
                </button>

                {SEVERITY_ORDER.map(sev => {
                    const cfg = SEVERITY_CONFIG[sev];
                    const count = counts[sev];
                    const active = filter === sev;
                    return (
                        <button
                            key={sev}
                            onClick={() => setFilter(sev)}
                            className={`flex items-center gap-1.5 px-4 py-2 rounded-xl text-[11px] font-black uppercase tracking-widest border transition-all ${
                                active
                                    ? `${cfg.badge} border-transparent`
                                    : 'bg-white text-slate-400 border-slate-200 hover:border-slate-400'
                            }`}
                        >
                            {cfg.icon}
                            {cfg.label}
                            <span className={`ml-0.5 ${active ? 'opacity-70' : ''}`}>{count}</span>
                        </button>
                    );
                })}
            </div>

            {error && (
                <div className="bg-rose-50 border border-rose-100 text-rose-600 text-[11px] font-black uppercase tracking-widest rounded-2xl px-6 py-4">
                    {error}
                </div>
            )}

            {/* Log list */}
            <div className="bg-white rounded-[2.5rem] border border-slate-100 shadow-sm overflow-hidden">
                {/* Table header */}
                <div className="grid grid-cols-[180px_1fr] border-b border-slate-50 px-6 py-3">
                    <span className="text-[9px] font-black uppercase tracking-widest text-slate-300">Czas</span>
                    <span className="text-[9px] font-black uppercase tracking-widest text-slate-300">Zdarzenie</span>
                </div>

                {/* Rows */}
                <div className="divide-y divide-slate-50">
                    {visible.length === 0 && !loading && (
                        <div className="py-20 text-center text-[11px] font-black uppercase tracking-widest text-slate-300">
                            Brak zdarzeń do wyświetlenia
                        </div>
                    )}

                    {visible.map((event, idx) => {
                        const cfg = SEVERITY_CONFIG[event.severity] ?? SEVERITY_CONFIG.INFO;
                        const { date, time } = formatTime(event.time);
                        const duration = formatDuration(event.duration_sec);

                        return (
                            <div
                                key={`${event.time}-${event.event_type}-${idx}`}
                                className={`grid grid-cols-[180px_1fr] px-6 py-4 ${cfg.rowCls} transition-colors hover:brightness-[0.97]`}
                            >
                                {/* Timestamp */}
                                <div className="flex flex-col justify-center gap-0.5 pr-4">
                                    <span className="font-mono text-[13px] font-bold text-slate-700 leading-none">{time}</span>
                                    <span className="font-mono text-[10px] text-slate-400">{date}</span>
                                </div>

                                {/* Content */}
                                <div className="flex flex-col gap-1.5 min-w-0">
                                    {/* Top row: badge + event type + source + duration */}
                                    <div className="flex items-center gap-2 flex-wrap">
                                        <span className={`flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[9px] font-black uppercase tracking-widest ${cfg.badge}`}>
                                            {cfg.icon}
                                            {cfg.label}
                                        </span>

                                        <span className="text-[12px] font-black text-slate-800 uppercase tracking-wide">
                                            {EVENT_TYPE_LABELS[event.event_type] ?? event.event_type}
                                        </span>

                                        <span className="text-[10px] font-black uppercase tracking-widest text-slate-400">
                                            {event.source_type === 'SYSTEM'
                                                ? '· System'
                                                : `· ${event.meter_name ?? `Licznik #${event.source_id}`}`}
                                        </span>

                                        {duration && (
                                            <span className="ml-auto font-mono text-[10px] text-slate-400 shrink-0">
                                                {duration}
                                            </span>
                                        )}
                                    </div>

                                    {/* Message */}
                                    <p className="text-[12px] text-slate-500 leading-snug truncate">{event.message}</p>
                                </div>
                            </div>
                        );
                    })}
                </div>
            </div>

            <p className="text-[10px] font-black uppercase tracking-widest text-slate-300 text-center">
                100 ostatnich zdarzeń · Odświeżanie co 60 sekund
            </p>
        </div>
    );
};

export default LogsPage;
