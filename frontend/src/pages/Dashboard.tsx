import React, { useState } from 'react';
import { ComposedChart, Line, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import EnergyOverview from './EnergyOverview';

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

            const response = await fetch('/reports/generate', {
                method: 'POST',
                headers: { 
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify({
                    meter_ids: idsToSend,
                    date_from: new Date(dateFrom).toISOString(),
                    date_to: new Date(dateTo).toISOString(),
                    granularity: granularity,
                    rate_pln_per_kwh: currentRate
                })
            });

            if (response.status === 401) { onUnauthorized(); return; }
            if (!response.ok) {
                const err = await response.json();
                throw new Error(err.detail || response.statusText);
            }
            const data = await response.json();
            setReport(data);
        } catch (err: any) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div>
            <div className="card shadow-sm mb-4 border-0">
                <div className="card-body">
                    <div className="row g-3 align-items-end">
                        <div className="col-md-3">
                            <label className="form-label fw-bold small text-uppercase">Źródło danych</label>
                            <select className="form-select" value={selectedSource} onChange={(e) => { setSelectedSource(e.target.value); setReport(null); }}>
                                <option value="">Widok ogólny (Dashboard)</option>
                                <optgroup label="Grupy liczników">
                                    {groups.map(g => <option key={`group:${g.id}`} value={`group:${g.id}`}>📦 {g.name}</option>)}
                                </optgroup>
                                <optgroup label="Pojedyncze liczniki">
                                    {meters.map(m => {
                                        let statusIcon = '⚪';
                                        if (m.last_seen) {
                                            const diffMinutes = (new Date().getTime() - new Date(m.last_seen).getTime()) / 60000;
                                            if (diffMinutes < 2) statusIcon = '🟢';
                                            else if (diffMinutes < 15) statusIcon = '🟡';
                                            else statusIcon = '🔴';
                                        }
                                        if (m.last_error) statusIcon = '🔴';

                                        return (
                                            <option key={`meter:${m.id}`} value={`meter:${m.id}`}>
                                                {statusIcon} {m.name} {m.location ? `(${m.location})` : ''}
                                            </option>
                                        );
                                    })}
                                </optgroup>
                            </select>
                        </div>
                        {selectedSource && <>
                            <div className="col-md-3">
                                <label className="form-label fw-bold small text-uppercase">Od</label>
                                <input type="datetime-local" className="form-control" value={dateFrom} onChange={(e) => setDateFrom(e.target.value)} />
                            </div>
                            <div className="col-md-3">
                                <label className="form-label fw-bold small text-uppercase">Do</label>
                                <input type="datetime-local" className="form-control" value={dateTo} onChange={(e) => setDateTo(e.target.value)} />
                            </div>
                            <div className="col-md-2">
                                <label className="form-label fw-bold small text-uppercase">Krok</label>
                                <select className="form-select" value={granularity} onChange={(e) => setGranularity(e.target.value)}>
                                    <option value="15m">15 minut</option>
                                    <option value="1h">1 godzina</option>
                                    <option value="1d">1 dzień</option>
                                </select>
                            </div>
                            <div className="col-md-1">
                                <button className="btn btn-primary w-100 fw-bold shadow-sm" onClick={generateReport} disabled={loading}>
                                    {loading ? '...' : 'Pobierz'}
                                </button>
                            </div>
                        </>}
                    </div>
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

            {selectedSource && error && <div className="alert alert-danger">{error}</div>}

            {selectedSource && report && (
                <>
                    <div className="row g-4 mb-4">
                        <div className="col-md-4">
                            <div className="card border-0 shadow-sm bg-primary text-white h-100">
                                <div className="card-body py-4">
                                    <h6 className="opacity-75 small text-uppercase fw-bold">Całkowita Energia</h6>
                                    <h2 className="fw-bold mb-0">{report.total_energy_kwh.toFixed(2)} <span className="fs-6 fw-normal">kWh</span></h2>
                                    <small className="opacity-50">{report.device_name}</small>
                                </div>
                            </div>
                        </div>
                        <div className="col-md-4">
                            <div className="card border-0 shadow-sm bg-success text-white h-100">
                                <div className="card-body py-4">
                                    <h6 className="opacity-75 small text-uppercase fw-bold">Całkowity Koszt</h6>
                                    <h2 className="fw-bold mb-0">{report.total_cost_pln.toFixed(2)} <span className="fs-6 fw-normal">PLN</span></h2>
                                    <small className="opacity-50">Stawka: {currentRate} PLN/kWh</small>
                                </div>
                            </div>
                        </div>
                        <div className="col-md-4">
                            <div className="card border-0 shadow-sm bg-warning text-dark h-100">
                                <div className="card-body py-4">
                                    <h6 className="opacity-75 small text-uppercase fw-bold text-dark">Moc Szczytowa</h6>
                                    <h2 className="fw-bold mb-0 text-dark">{report.max_power_kw.toFixed(2)} <span className="fs-6 fw-normal text-dark">kW</span></h2>
                                    <small className="opacity-50 text-dark">Maksimum w okresie</small>
                                </div>
                            </div>
                        </div>
                    </div>

                    <div className="card shadow-sm mb-4 border-0">
                        <div className="card-header bg-white py-3">
                            <h5 className="mb-0 fw-bold">Profil Zużycia Energii i Mocy</h5>
                        </div>
                        <div className="card-body" style={{ height: '450px' }}>
                            <ResponsiveContainer width="100%" height="100%">
                                <ComposedChart data={report.data}>
                                    <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
                                    <XAxis 
                                        dataKey="time" 
                                        tickFormatter={(t) => {
                                            const d = new Date(t);
                                            return d.toLocaleTimeString('pl-PL', { hour: '2-digit', minute: '2-digit' });
                                        }} 
                                        minTickGap={30} 
                                        fontSize={12} 
                                    />
                                    <YAxis yAxisId="left" fontSize={12} label={{ value: 'Moc (kW)', angle: -90, position: 'insideLeft' }} />
                                    <YAxis yAxisId="right" orientation="right" fontSize={12} label={{ value: 'Energia (kWh)', angle: 90, position: 'insideRight' }} />
                                    <Tooltip 
                                        labelFormatter={(t) => new Date(t).toLocaleString('pl-PL')} 
                                    />
                                    <Legend />
                                    <Bar yAxisId="right" dataKey="active_energy_kwh" name="Energia (kWh)" fill="#82ca9d" barSize={20} opacity={0.8} radius={[4, 4, 0, 0]} />
                                    <Line yAxisId="left" type="monotone" dataKey="avg_power_kw" name="Moc Średnia (kW)" stroke="#8884d8" strokeWidth={2} dot={false} />
                                    <Line yAxisId="left" type="monotone" dataKey="max_power_kw" name="Moc Maksymalna (kW)" stroke="#ff7300" strokeWidth={2} dot={false} />
                                </ComposedChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                </>
            )}
        </div>
    );
};

export default Dashboard;