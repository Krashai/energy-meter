import React, { useState } from 'react';
import { format, startOfDay, endOfDay, subDays, startOfMonth, subMonths } from 'date-fns';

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
}

const ExportPage: React.FC<ExportPageProps> = ({ token, meters, groups, currentRate }) => {
    const [selectedMeters, setSelectedMeters] = useState<Set<number>>(new Set());
    const [dateFrom, setDateFrom] = useState<string>(format(startOfDay(new Date()), "yyyy-MM-dd'T'HH:mm"));
    const [dateTo, setDateTo] = useState<string>(format(endOfDay(new Date()), "yyyy-MM-dd'T'HH:mm"));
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
        // Check if all meters in group are already selected
        const allSelected = groupMeterIds.every(id => next.has(id));
        
        if (allSelected) {
            // Remove all if all were selected
            groupMeterIds.forEach(id => next.delete(id));
        } else {
            // Add all
            groupMeterIds.forEach(id => next.add(id));
        }
        setSelectedMeters(next);
    };

    const selectAllMeters = () => {
        if (selectedMeters.size === meters.length) setSelectedMeters(new Set());
        else setSelectedMeters(new Set(meters.map(m => m.id)));
    };

    // --- Presets ---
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
        if (selectedMeters.size === 0) return alert("Select at least one meter");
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
                    rate_pln_per_kwh: currentRate
                })
            });

            if (!response.ok) throw new Error("Failed to generate export");

            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `energy_report_${format(new Date(), 'yyyyMMdd_HHmm')}.csv`;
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
                        <h5 className="mb-0 fw-bold text-primary">Export Data to CSV</h5>
                    </div>
                    <div className="card-body p-4">
                        
                        {/* Quick Selection by Group */}
                        {groups.length > 0 && (
                            <div className="mb-4">
                                <label className="form-label fw-bold small text-uppercase text-muted">Quick select by Group</label>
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

                        {/* Meter Selection */}
                        <div className="mb-4">
                            <label className="form-label fw-bold d-flex justify-content-between small text-uppercase text-muted">
                                Individual Meters
                                <button className="btn btn-link btn-sm p-0 text-decoration-none xsmall" onClick={selectAllMeters}>
                                    {selectedMeters.size === meters.length ? 'Deselect All' : 'Select All'}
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
                                            <strong>{m.name}</strong> <small className="text-muted ms-2">({m.ip_address})</small>
                                        </label>
                                    </div>
                                ))}
                            </div>
                            <div className="form-text xsmall mt-1">
                                {selectedMeters.size} meter(s) selected
                            </div>
                        </div>

                        <hr className="my-4 opacity-10" />

                        {/* Date Selection */}
                        <div className="row g-3 mb-4">
                            <div className="col-md-6">
                                <label className="form-label fw-bold small text-uppercase text-muted">From</label>
                                <input type="datetime-local" className="form-control" value={dateFrom} onChange={e => setDateFrom(e.target.value)} />
                            </div>
                            <div className="col-md-6">
                                <label className="form-label fw-bold small text-uppercase text-muted">To</label>
                                <input type="datetime-local" className="form-control" value={dateTo} onChange={e => setDateTo(e.target.value)} />
                            </div>
                        </div>

                        {/* Presets */}
                        <div className="mb-4">
                            <label className="form-label fw-bold small text-uppercase text-muted d-block mb-2">Quick Time Ranges</label>
                            <div className="d-flex flex-wrap gap-2">
                                <button className="btn btn-outline-secondary btn-sm" onClick={() => setPreset('today')}>Today</button>
                                <button className="btn btn-outline-secondary btn-sm" onClick={() => setPreset('yesterday')}>Yesterday</button>
                                <button className="btn btn-outline-secondary btn-sm" onClick={() => setPreset('last7')}>Last 7 Days</button>
                                <button className="btn btn-outline-secondary btn-sm" onClick={() => setPreset('thisMonth')}>This Month</button>
                                <button className="btn btn-outline-secondary btn-sm" onClick={() => setPreset('prevMonth')}>Last Month</button>
                            </div>
                        </div>

                        {error && <div className="alert alert-danger py-2">{error}</div>}

                        <button 
                            className="btn btn-primary btn-lg w-100 fw-bold shadow-sm mt-2" 
                            onClick={handleExport}
                            disabled={isExporting || selectedMeters.size === 0}
                        >
                            {isExporting ? 'Generating CSV...' : '📥 Download CSV Report'}
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default ExportPage;