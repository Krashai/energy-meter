import React, { useState } from 'react';
import { format, startOfDay, endOfDay, subDays, startOfMonth, subMonths } from 'date-fns';
import { pl } from 'date-fns/locale';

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
        
        if (allSelected) {
            groupMeterIds.forEach(id => next.delete(id));
        } else {
            groupMeterIds.forEach(id => next.add(id));
        }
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
            case 'today':
                from = startOfDay(now); to = endOfDay(now);
                break;
            case 'yesterday':
                from = startOfDay(subDays(now, 1)); to = endOfDay(subDays(now, 1));
                break;
            case 'last7':
                from = startOfDay(subDays(now, 7)); to = endOfDay(now);
                break;
            case 'thisMonth':
                from = startOfMonth(now); to = endOfDay(now);
                break;
            case 'prevMonth':
                from = startOfMonth(subMonths(now, 1)); to = endOfDay(subDays(startOfMonth(now), 1));
                break;
            default:
                return;
        }

        setDateFrom(format(from, "yyyy-MM-dd'T'HH:mm"));
        setDateTo(format(to, "yyyy-MM-dd'T'HH:mm"));
    };

    const handleExport = async () => {
        if (selectedMeters.size === 0) return alert("Wybierz przynajmniej jeden licznik");
        setIsExporting(true);
        setError(null);

        try {
            const response = await fetch('/reports/export', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify({
                    meter_ids: Array.from(selectedMeters),
                    date_from: new Date(dateFrom).toISOString(),
                    date_to: new Date(dateTo).toISOString(),
                    granularity: granularity,
                    rate_pln_per_kwh: currentRate
                })
            });

            if (response.status === 401) { onUnauthorized(); return; }
            if (!response.ok) throw new Error("Błąd podczas generowania raportu");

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
        <div className="row">
            <div className="col-lg-8 mx-auto">
                <div className="card shadow-sm border-0">
                    <div className="card-header bg-white py-3 border-bottom">
                        <h5 className="mb-0 fw-bold text-primary">Eksport Danych do CSV</h5>
                    </div>
                    <div className="card-body p-4">
                        
                        {groups.length > 0 && (
                            <div className="mb-4">
                                <label className="form-label fw-bold small text-uppercase text-muted">Szybki wybór grupy</label>
                                <div className="d-flex flex-wrap gap-2">
                                    {groups.map(g => {
                                        const isFullySelected = g.meter_ids.every(id => selectedMeters.has(id));
                                        return (
                                            <button 
                                                key={g.id}
                                                className={`btn btn-sm ${isFullySelected ? 'btn-primary' : 'btn-outline-primary'}`}
                                                onClick={() => toggleGroup(g.meter_ids)}
                                            >
                                                📦 {g.name}
                                            </button>
                                        );
                                    })}
                                </div>
                            </div>
                        )}

                        <div className="mb-4">
                            <label className="form-label fw-bold d-flex justify-content-between small text-uppercase text-muted">
                                Liczniki Indywidualne
                                <button className="btn btn-link btn-sm p-0 text-decoration-none xsmall" onClick={selectAllMeters}>
                                    {selectedMeters.size === meters.length ? 'Odznacz wszystkie' : 'Zaznacz wszystkie'}
                                </button>
                            </label>
                            <div className="border rounded p-3 bg-light" style={{ maxHeight: '200px', overflowY: 'auto' }}>
                                {meters.map(m => (
                                    <div key={m.id} className="form-check mb-2">
                                        <input 
                                            className="form-check-input" 
                                            type="checkbox" 
                                            id={`export-meter-${m.id}`}
                                            checked={selectedMeters.has(m.id)}
                                            onChange={() => toggleMeter(m.id)}
                                        />
                                        <label className="form-check-label" htmlFor={`export-meter-${m.id}`}>
                                            <strong>{m.name}</strong> 
                                            {m.location && <span className="text-primary ms-2">[{m.location}]</span>}
                                            <small className="text-muted ms-2">({m.ip_address})</small>
                                        </label>
                                    </div>
                                ))}
                            </div>
                            <div className="form-text xsmall mt-1">
                                Wybrano {selectedMeters.size} liczników
                            </div>
                        </div>

                        <hr className="my-4 opacity-10" />

                        <div className="row g-3 mb-4">
                            <div className="col-md-5">
                                <label className="form-label fw-bold small text-uppercase text-muted">Data od</label>
                                <input type="datetime-local" className="form-control" value={dateFrom} onChange={e => setDateFrom(e.target.value)} />
                            </div>
                            <div className="col-md-5">
                                <label className="form-label fw-bold small text-uppercase text-muted">Data do</label>
                                <input type="datetime-local" className="form-control" value={dateTo} onChange={e => setDateTo(e.target.value)} />
                            </div>
                            <div className="col-md-2">
                                <label className="form-label fw-bold small text-uppercase text-muted">Krok</label>
                                <select className="form-select" value={granularity} onChange={e => setGranularity(e.target.value)}>
                                    <option value="15m">15m</option>
                                    <option value="1h">1h</option>
                                    <option value="1d">1d</option>
                                </select>
                            </div>
                        </div>

                        <div className="mb-4">
                            <label className="form-label fw-bold small text-uppercase text-muted d-block mb-2">Szybkie zakresy</label>
                            <div className="d-flex flex-wrap gap-2">
                                <button className="btn btn-outline-secondary btn-sm" onClick={() => setPreset('today')}>Dzisiaj</button>
                                <button className="btn btn-outline-secondary btn-sm" onClick={() => setPreset('yesterday')}>Wczoraj</button>
                                <button className="btn btn-outline-secondary btn-sm" onClick={() => setPreset('last7')}>Ostatnie 7 dni</button>
                                <button className="btn btn-outline-secondary btn-sm" onClick={() => setPreset('thisMonth')}>Bieżący miesiąc</button>
                                <button className="btn btn-outline-secondary btn-sm" onClick={() => setPreset('prevMonth')}>Poprzedni miesiąc</button>
                            </div>
                        </div>

                        {error && <div className="alert alert-danger py-2">{error}</div>}

                        <button 
                            className="btn btn-primary btn-lg w-100 fw-bold shadow-sm mt-2" 
                            onClick={handleExport}
                            disabled={isExporting || selectedMeters.size === 0}
                        >
                            {isExporting ? 'Generowanie CSV...' : '📥 Pobierz raport CSV'}
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default ExportPage;
