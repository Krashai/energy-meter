import React, { useState, useEffect } from 'react';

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

const LogsPage: React.FC<LogsPageProps> = ({ token, onUnauthorized }) => {
    const [events, setEvents] = useState<SystemEvent[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    const fetchEvents = async () => {
        setLoading(true);
        try {
            const response = await fetch('/events?limit=100', {
                headers: { 'Authorization': `Bearer ${token}` }
            });
            if (response.status === 401) {
                onUnauthorized();
                return;
            }
            if (!response.ok) throw new Error("Błąd podczas pobierania logów");
            const data = await response.json();
            setEvents(data);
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

    const getSeverityBadge = (severity: string) => {
        switch (severity) {
            case 'CRITICAL': return 'bg-danger';
            case 'WARNING': return 'bg-warning text-dark';
            case 'INFO': return 'bg-info text-dark';
            default: return 'bg-secondary';
        }
    };

    const translateSeverity = (severity: string) => {
        switch (severity) {
            case 'CRITICAL': return 'KRYTYCZNY';
            case 'WARNING': return 'OSTRZEŻENIE';
            case 'INFO': return 'INFORMACJA';
            default: return severity;
        }
    };

    const translateEventType = (type: string) => {
        switch (type) {
            case 'SYSTEM_STARTUP': return 'Start Systemu';
            case 'COMM_LOST': return 'Utrata Połączenia';
            case 'COMM_RESTORED': return 'Przywrócenie Połączenia';
            case 'DB_MAINTENANCE': return 'Konserwacja Bazy';
            case 'ALARM_TRIGGERED': return 'Alarm Przekroczenia Mocy';
            case 'ALARM_CLEARED': return 'Koniec Alarmu';
            case 'CONFIG_CHANGED': return 'Zmiana Konfiguracji';
            default: return type;
        }
    };

    const formatDuration = (seconds?: number) => {
        if (!seconds) return '-';
        if (seconds < 60) return `${seconds}s`;
        const minutes = Math.floor(seconds / 60);
        const remainingSeconds = seconds % 60;
        return remainingSeconds > 0 ? `${minutes} min ${remainingSeconds}s` : `${minutes} min`;
    };

    return (
        <div>
            <div className="d-flex justify-content-between align-items-center mb-4">
                <h4 className="fw-bold mb-0">Dziennik Zdarzeń Systemowych</h4>
                <button className="btn btn-outline-primary btn-sm" onClick={fetchEvents} disabled={loading}>
                    {loading ? 'Odświeżanie...' : '🔄 Odśwież teraz'}
                </button>
            </div>

            {error && <div className="alert alert-danger">{error}</div>}

            <div className="card shadow-sm border-0">
                <div className="card-body p-0">
                    <div className="table-responsive">
                        <table className="table table-hover mb-0 align-middle">
                            <thead className="table-light">
                                <tr>
                                    <th>Czas</th>
                                    <th>Poziom</th>
                                    <th>Typ</th>
                                    <th>Źródło</th>
                                    <th>Opis</th>
                                    <th>Czas trwania</th>
                                </tr>
                            </thead>
                            <tbody>
                                {events.length === 0 && !loading && (
                                    <tr>
                                        <td colSpan={6} className="text-center py-5 text-muted">
                                            Brak zarejestrowanych zdarzeń.
                                        </td>
                                    </tr>
                                )}
                                {events.map((event, idx) => (
                                    <tr key={`${event.time}-${event.event_type}-${idx}`}>
                                        <td className="font-monospace small">
                                            {new Date(event.time).toLocaleString('pl-PL')}
                                        </td>
                                        <td>
                                            <span className={`badge ${getSeverityBadge(event.severity)}`}>
                                                {translateSeverity(event.severity)}
                                            </span>
                                        </td>
                                        <td className="small fw-bold">{translateEventType(event.event_type)}</td>
                                        <td>
                                            {event.source_type === 'SYSTEM' ? (
                                                <span className="text-primary fw-bold">⚙️ SYSTEM</span>
                                            ) : (
                                                <span>🔌 {event.meter_name || `Licznik #${event.source_id}`}</span>
                                            )}
                                        </td>
                                        <td className="small">{event.message}</td>
                                        <td className="text-center">{formatDuration(event.duration_sec)}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
            <div className="mt-3 text-muted xsmall">
                Wyświetlane jest 100 ostatnich zdarzeń. Dane odświeżane są automatycznie co 60 sekund.
            </div>
        </div>
    );
};

export default LogsPage;
