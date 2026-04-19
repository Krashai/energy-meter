import React, { useState, useEffect, useCallback } from 'react';
import { Routes, Route, Link, useNavigate, useLocation } from 'react-router-dom';

// Pages
import Dashboard from './pages/Dashboard';
import ExportPage from './pages/ExportPage';
import LogsPage from './pages/LogsPage';
import TopologyPage from './pages/TopologyPage';

// --- Types ---

interface Meter {
    id: number;
    name: string;
    ip_address: string;
    location: string;
    contracted_power_kw: number;
    last_seen?: string;
    last_error?: string;
    parent_meter_id?: number | null;
}

interface MeterGroup {
    id: number;
    name: string;
    meter_ids: number[];
}

interface User {
    id: number;
    username: string;
    full_name: string;
    role: 'admin' | 'observer';
}

function App() {
    // --- State ---
    const [token, setToken] = useState<string | null>(localStorage.getItem('em_token'));
    const [user, setUser] = useState<User | null>(null);
    const [loginUsername, setLoginUsername] = useState('');
    const [loginPassword, setLoginPassword] = useState('');
    const [isLoggingIn, setIsLoggingIn] = useState(false);
    const [error, setError] = useState<string | null>(null);

    // Data (Shared)
    const [meters, setMeters] = useState<Meter[]>([]);
    const [groups, setGroups] = useState<MeterGroup[]>([]);
    const [currentRate, setCurrentRate] = useState<number>(0.65);
    const [newRate, setNewRate] = useState<string>('0.65');
    const [thdThreshold, setThdThreshold] = useState<string>('8.0');
    const [corrWindowSec, setCorrWindowSec] = useState<string>('120');
    const [egSaveMsg, setEgSaveMsg] = useState<string | null>(null);

    // Settings Modal
    const [showSettings, setShowSettings] = useState(false);
    const [settingsTab, setSettingsTab] = useState<'general' | 'meters' | 'groups' | 'energy_guard'>('general');
    
    // Settings - Groups
    const [newGroupName, setNewGroupName] = useState('');
    const [newGroupMeters, setNewGroupMeters] = useState<Set<number>>(new Set());

    // Settings - Add Meter Form
    const [newMeterName, setNewMeterName] = useState('');
    const [newMeterIP, setNewMeterIP] = useState('');
    const [newMeterLoc, setNewMeterLoc] = useState('');
    const [newMeterLimit, setNewMeterLimit] = useState('');
    const [newMeterUnitId, setNewMeterUnitId] = useState('1');
    const [newMeterPort, setNewMeterPort] = useState('502');
    const [newMeterParentId, setNewMeterParentId] = useState<number | ''>('');
    const [isTesting, setIsTesting] = useState(false);
    const [testResult, setTestResult] = useState<{status: string, message: string} | null>(null);
    const [editingMeterId, setEditingMeterId] = useState<number | null>(null);

    const [dashboardKey, setDashboardKey] = useState(0);

    const navigate = useNavigate();
    const location = useLocation();

    const handleShowDashboard = () => {
        setDashboardKey(k => k + 1);
        navigate('/');
    };

    // Wrapper around fetch that auto-logs-out on 401 and throws on non-2xx.
    const apiFetch = async (url: string, options: RequestInit = {}): Promise<Response> => {
        const headers = {
            'Authorization': `Bearer ${token}`,
            ...(options.headers || {}),
        };
        const res = await fetch(url, { ...options, headers });
        if (res.status === 401) {
            handleLogout();
            throw new Error("Sesja wygasła. Zaloguj się ponownie.");
        }
        if (res.status === 403) {
            throw new Error("Brak uprawnień do tej operacji.");
        }
        return res;
    };

    // --- Effects ---

    useEffect(() => {
        if (token) {
            fetchUserData();
            fetchInitialData();

            // Ustawienie cyklicznego odświeżania danych co 30 sekund
            const interval = setInterval(() => {
                fetchInitialData();
            }, 30000);

            // Czyszczenie interwału przy odmontowywaniu komponentu
            return () => clearInterval(interval);
        }
    }, [token]);

    const fetchUserData = () => {
        fetch('/auth/me', {
            headers: { 'Authorization': `Bearer ${token}` }
        })
            .then(async res => {
                if (res.status === 401) {
                    handleLogout();
                    return null;
                }
                const contentType = res.headers.get("content-type");
                if (contentType && contentType.indexOf("application/json") !== -1) {
                    return res.json();
                }
                return null;
            })
            .then(data => {
                if (data) setUser(data);
            })
            .catch(err => console.error("Błąd podczas pobierania danych użytkownika", err));
    };

    const fetchInitialData = () => {
        const headers = { 'Authorization': `Bearer ${token}` };

        const handleFetchError = (res: Response) => {
            if (res.status === 401) { handleLogout(); return null; }
            return res.ok ? res.json() : null;
        };

        fetch('/meters', { headers })
            .then(handleFetchError)
            .then(data => { if (data) setMeters(data); })
            .catch(err => console.error("Błąd podczas pobierania liczników", err));

        fetch('/groups', { headers })
            .then(handleFetchError)
            .then(data => { if (data) setGroups(data); })
            .catch(err => console.error("Błąd podczas pobierania grup", err));

        fetch('/settings', { headers })
            .then(handleFetchError)
            .then(data => {
                if (data) {
                    setCurrentRate(data.energy_price_kwh);
                    setNewRate(data.energy_price_kwh.toString());
                    setThdThreshold((data.thd_alarm_threshold_pct ?? 8.0).toString());
                    setCorrWindowSec((data.energy_guard_correlation_window_sec ?? 120).toString());
                }
            })
            .catch(err => console.error("Błąd podczas pobierania ustawień", err));
    };

    const handleLogin = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsLoggingIn(true);
        setError(null);

        try {
            const formData = new URLSearchParams();
            formData.append('username', loginUsername);
            formData.append('password', loginPassword);

            const response = await fetch('/auth/login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                body: formData
            });

            const contentType = response.headers.get("content-type");
            const isJson = contentType && contentType.indexOf("application/json") !== -1;

            if (!response.ok) {
                const errorData = isJson ? await response.json() : null;
                throw new Error(errorData?.detail || `Logowanie nieudane (Status ${response.status})`);
            }

            const data = await response.json();
            localStorage.setItem('em_token', data.access_token);
            setToken(data.access_token);
            setLoginPassword('');
        } catch (err: any) {
            setError(err.message === "Incorrect username or password" ? "Błędna nazwa użytkownika lub hasło" : err.message);
        } finally {
            setIsLoggingIn(false);
        }
    };

    const handleLogout = useCallback(() => {
        localStorage.removeItem('em_token');
        setToken(null);
        setUser(null);
        navigate('/');
    }, [navigate]);

    // --- Settings Actions ---

    const saveGeneralSettings = async () => {
        try {
            const rate = parseFloat(newRate);
            if (isNaN(rate) || rate <= 0) throw new Error("Nieprawidłowa stawka");

            const response = await apiFetch('/settings', {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ energy_price_kwh: rate })
            });

            if (!response.ok) throw new Error("Nie udało się zapisać ustawień");
            setCurrentRate(rate);
            alert("Ustawienia zapisane!");
        } catch (err: any) {
            alert(err.message);
        }
    };

    const saveEnergyGuardSettings = async () => {
        try {
            const threshold = parseFloat(thdThreshold);
            const window = parseInt(corrWindowSec);
            if (isNaN(threshold) || threshold <= 0 || threshold > 100) throw new Error("Nieprawidłowy próg THD_U (0–100)");
            if (isNaN(window) || window < 10 || window > 3600) throw new Error("Nieprawidłowe okno korelacji (10–3600 s)");

            const response = await apiFetch('/settings', {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ thd_alarm_threshold_pct: threshold, energy_guard_correlation_window_sec: window })
            });
            if (!response.ok) throw new Error("Nie udało się zapisać");
            setEgSaveMsg("Zapisano.");
            setTimeout(() => setEgSaveMsg(null), 3000);
        } catch (err: any) {
            setEgSaveMsg(err.message);
        }
    };

    const testConnection = async () => {
        if (!newMeterIP) return alert("Adres IP jest wymagany.");
        setIsTesting(true);
        setTestResult(null);
        try {
            const response = await apiFetch('/meters/test', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    ip_address: newMeterIP,
                    modbus_port: parseInt(newMeterPort) || 502,
                    modbus_unit_id: parseInt(newMeterUnitId) || 1
                })
            });
            const data = await response.json();
            setTestResult({
                status: data.status,
                message: data.status === 'success' ? `Połączenie udane. Moc: ${data.reading.toFixed(2)} kW` : `Błąd: ${data.message}`
            });
        } catch (err: any) {
            setTestResult({ status: 'error', message: err.message });
        } finally {
            setIsTesting(false);
        }
    };

    const addMeter = async () => {
        if (!newMeterName || !newMeterIP || !newMeterLimit) return alert("Nazwa, IP oraz Limit Mocy są wymagane.");
        try {
            const url = editingMeterId ? `/meters/${editingMeterId}` : '/meters';
            const method = editingMeterId ? 'PUT' : 'POST';

            const response = await apiFetch(url, {
                method,
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    name: newMeterName,
                    ip_address: newMeterIP,
                    location: newMeterLoc,
                    contracted_power_kw: parseFloat(newMeterLimit),
                    modbus_unit_id: parseInt(newMeterUnitId) || 1,
                    modbus_port: parseInt(newMeterPort) || 502,
                    is_active: true,
                    parent_meter_id: newMeterParentId !== '' ? newMeterParentId : null,
                })
            });
            if (!response.ok) throw new Error("Nie udało się zapisać licznika");
            fetchInitialData();
            cancelEdit();
            alert(editingMeterId ? "Licznik zaktualizowany!" : "Licznik dodany pomyślnie!");
        } catch (err: any) { alert(err.message); }
    };

    const startEdit = (meter: any) => {
        setEditingMeterId(meter.id);
        setNewMeterName(meter.name);
        setNewMeterIP(meter.ip_address);
        setNewMeterLoc(meter.location || '');
        setNewMeterLimit(meter.contracted_power_kw.toString());
        setNewMeterUnitId(meter.modbus_unit_id.toString());
        setNewMeterPort(meter.modbus_port.toString());
        setNewMeterParentId(meter.parent_meter_id ?? '');
        setSettingsTab('meters');
    };

    const cancelEdit = () => {
        setEditingMeterId(null);
        setNewMeterName(''); setNewMeterIP(''); setNewMeterLoc(''); setNewMeterLimit('');
        setNewMeterUnitId('1'); setNewMeterPort('502'); setNewMeterParentId(''); setTestResult(null);
    };

    const deleteMeter = async (id: number) => {
        if (!confirm("Czy na pewno chcesz usunąć ten licznik? Dane historyczne zostaną zachowane.")) return;
        try {
            const res = await apiFetch(`/meters/${id}`, { method: 'DELETE' });
            if (!res.ok && res.status !== 204) throw new Error("Nie udało się usunąć licznika");
            fetchInitialData();
        } catch (err: any) { alert(err.message); }
    };

    const createGroup = async () => {
        if (!newGroupName || newGroupMeters.size === 0) return alert("Wypełnij wszystkie pola i wybierz liczniki.");
        try {
            const res = await apiFetch('/groups', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name: newGroupName, meter_ids: Array.from(newGroupMeters) })
            });
            if (!res.ok) throw new Error("Nie udało się utworzyć grupy");
            fetchInitialData();
            setNewGroupName(''); setNewGroupMeters(new Set());
            alert("Grupa utworzona!");
        } catch (err: any) { alert(err.message); }
    };

    const deleteGroup = async (id: number) => {
        if (!confirm("Usunąć grupę?")) return;
        try {
            const res = await apiFetch(`/groups/${id}`, { method: 'DELETE' });
            if (!res.ok && res.status !== 204) throw new Error("Nie udało się usunąć grupy");
            fetchInitialData();
        } catch (err: any) { alert(err.message); }
    };

    const toggleMeterInGroup = (id: number) => {
        const next = new Set(newGroupMeters);
        if (next.has(id)) next.delete(id); else next.add(id);
        setNewGroupMeters(next);
    };

    // --- Render ---

    if (!token) {
        return (
            <div className="container d-flex justify-content-center align-items-center min-vh-100">
                <div className="card shadow-lg border-0" style={{ width: '400px' }}>
                    <div className="card-body p-5">
                        <div className="text-center mb-4">
                            <h2 className="text-primary fw-bold mb-0"><i className="bi bi-lightning-fill"></i> Energy Monitor</h2>
                            <p className="text-muted small">Zaloguj się do systemu</p>
                        </div>
                        <form onSubmit={handleLogin}>
                            <div className="mb-3">
                                <label className="form-label small fw-bold">Użytkownik</label>
                                <input type="text" className="form-control form-control-lg" value={loginUsername} onChange={e => setLoginUsername(e.target.value)} required />
                            </div>
                            <div className="mb-4">
                                <label className="form-label small fw-bold">Hasło</label>
                                <input type="password" className="form-control form-control-lg" value={loginPassword} onChange={e => setLoginPassword(e.target.value)} required />
                            </div>
                            {error && <div className="alert alert-danger py-2 small mb-3">{error}</div>}
                            <button type="submit" className="btn btn-primary btn-lg w-100 fw-bold" disabled={isLoggingIn}>
                                {isLoggingIn ? 'Logowanie...' : 'Zaloguj się'}
                            </button>
                        </form>
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className="bg-light d-flex flex-column" style={{ height: '100vh', overflow: 'hidden' }}>
            {/* Pasek Nawigacji */}
            <nav className="navbar navbar-expand-lg navbar-dark bg-primary shadow-sm mb-4">
                <div className="container-fluid px-4">
                    <Link className="navbar-brand fw-bold d-flex align-items-center gap-2" to="/">
                        <i className="bi bi-lightning-fill"></i> Energy Monitor
                    </Link>
                    
                    <button className="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                        <span className="navbar-toggler-icon"></span>
                    </button>
                    
                    <div className="collapse navbar-collapse" id="navbarNav">
                        <ul className="navbar-nav me-auto">
                            <li className="nav-item">
                                <Link className={`nav-link ${location.pathname === '/' ? 'active fw-bold' : ''}`} to="/">Panel Główny</Link>
                            </li>
                            <li className="nav-item">
                                <Link className={`nav-link ${location.pathname === '/export' ? 'active fw-bold' : ''}`} to="/export">Raporty i Eksport</Link>
                            </li>
                            <li className="nav-item">
                                <Link className={`nav-link ${location.pathname === '/logs' ? 'active fw-bold' : ''}`} to="/logs">Dziennik Zdarzeń</Link>
                            </li>
                            <li className="nav-item">
                                <Link className={`nav-link ${location.pathname === '/topology' ? 'active fw-bold' : ''}`} to="/topology">Topografia</Link>
                            </li>
                        </ul>
                        
                        <div className="d-flex align-items-center gap-3">
                            {user && (
                                <div className="text-white text-end d-none d-md-block">
                                    <div className="fw-bold small lh-1">{user.full_name}</div>
                                    <div className="opacity-75 xsmall text-uppercase" style={{fontSize: '0.7em'}}>{user.role === 'admin' ? 'Administrator' : 'Obserwator'}</div>
                                </div>
                            )}
                            <button className="btn btn-outline-light btn-sm fw-bold" onClick={handleShowDashboard}>
                                <i className="bi bi-speedometer2 me-1"></i>Dashboard
                            </button>
                            <button className="btn btn-light btn-sm fw-bold" onClick={() => setShowSettings(true)}>⚙️ Ustawienia</button>
                            <button className="btn btn-outline-light btn-sm fw-bold" onClick={handleLogout}>🚪 Wyloguj</button>
                        </div>
                    </div>
                </div>
            </nav>

            <div className="container-fluid px-4 pb-5" style={{ flex: 1, overflowY: 'auto', overflowX: 'hidden' }}>
                <Routes>
                    <Route path="/" element={<Dashboard key={dashboardKey} token={token!} meters={meters} groups={groups} currentRate={currentRate} thdThreshold={parseFloat(thdThreshold)} onUnauthorized={handleLogout} />} />
                    <Route path="/export" element={<ExportPage token={token!} meters={meters} groups={groups} currentRate={currentRate} onUnauthorized={handleLogout} />} />
                    <Route path="/logs" element={<LogsPage token={token!} onUnauthorized={handleLogout} />} />
                    <Route path="/topology" element={<TopologyPage token={token!} onUnauthorized={handleLogout} />} />
                </Routes>
            </div>

            {/* Modal Ustawień */}
            {showSettings && (
                <div className="position-fixed top-0 start-0 w-100 h-100 bg-dark bg-opacity-50 d-flex justify-content-center align-items-center" style={{ zIndex: 1050 }}>
                    <div className="card shadow-lg border-0" style={{ width: '800px', maxHeight: '90vh' }}>
                        <div className="card-header bg-white">
                            <ul className="nav nav-tabs card-header-tabs">
                                <li className="nav-item">
                                    <button className={`nav-link ${settingsTab === 'general' ? 'active fw-bold' : ''}`} onClick={() => setSettingsTab('general')}>Ogólne</button>
                                </li>
                                <li className="nav-item">
                                    <button className={`nav-link ${settingsTab === 'meters' ? 'active fw-bold' : ''}`} onClick={() => setSettingsTab('meters')}>Liczniki</button>
                                </li>
                                <li className="nav-item">
                                    <button className={`nav-link ${settingsTab === 'groups' ? 'active fw-bold' : ''}`} onClick={() => setSettingsTab('groups')}>Grupy</button>
                                </li>
                                <li className="nav-item">
                                    <button className={`nav-link ${settingsTab === 'energy_guard' ? 'active fw-bold' : ''}`} onClick={() => setSettingsTab('energy_guard')}>EnergyGuard</button>
                                </li>
                                <li className="nav-item ms-auto">
                                     <button className="btn-close mt-2" onClick={() => setShowSettings(false)}></button>
                                </li>
                            </ul>
                        </div>
                        <div className="card-body overflow-auto">
                            {settingsTab === 'general' && (
                                <div>
                                    <div className="mb-3">
                                        <label className="form-label fw-bold">Cena Energii (PLN/kWh)</label>
                                        <input type="number" step="0.01" className="form-control" value={newRate} onChange={(e) => setNewRate(e.target.value)} />
                                        <div className="form-text">Stawka używana do wszystkich kalkulacji kosztów.</div>
                                    </div>
                                    <button className="btn btn-success w-100 shadow-sm" onClick={saveGeneralSettings}>Zapisz Stawkę</button>
                                </div>
                            )}
                            {settingsTab === 'meters' && (
                                <div>
                                    <h6 className="fw-bold mb-3">Skonfigurowane Liczniki</h6>
                                    <div className="table-responsive mb-4" style={{maxHeight: '300px'}}>
                                        <table className="table table-sm table-hover border small align-middle">
                                            <thead className="table-light">
                                                <tr>
                                                    <th style={{width: '40px'}} className="text-center">Status</th>
                                                    <th>Nazwa</th>
                                                    <th>Adres IP</th>
                                                    <th>Lokalizacja</th>
                                                    <th>Limit</th>
                                                    <th>Akcje</th>
                                                </tr>
                                            </thead>
                                            <tbody>
                                                {meters.map(m => {
                                                    // Logika statusu
                                                    let statusColor = 'text-secondary';
                                                    let statusLabel = 'Nieznany';
                                                    
                                                    if (m.last_seen) {
                                                        const lastSeenDate = new Date(m.last_seen);
                                                        const diffMinutes = (new Date().getTime() - lastSeenDate.getTime()) / 60000;
                                                        
                                                        if (diffMinutes < 2) {
                                                            statusColor = 'text-success';
                                                            statusLabel = 'Online';
                                                        } else if (diffMinutes < 15) {
                                                            statusColor = 'text-warning';
                                                            statusLabel = 'Brak danych (Stale)';
                                                        } else {
                                                            statusColor = 'text-danger';
                                                            statusLabel = 'Offline (Brak komunikacji)';
                                                        }
                                                    }
                                                    
                                                    if (m.last_error) {
                                                        statusColor = 'text-danger';
                                                        statusLabel = `Błąd: ${m.last_error}`;
                                                    }

                                                    return (
                                                        <tr key={m.id} className={editingMeterId === m.id ? 'table-primary' : ''}>
                                                            <td className="text-center">
                                                                <span className={`fs-5 ${statusColor}`} title={statusLabel} style={{cursor: 'help'}}>●</span>
                                                            </td>
                                                            <td>{m.name}</td>
                                                            <td className="font-monospace">{m.ip_address}</td>
                                                            <td>{m.location}</td>
                                                            <td>{m.contracted_power_kw} kW</td>
                                                            <td>
                                                                <div className="d-flex gap-1">
                                                                    <button className="btn btn-outline-primary btn-sm p-0 px-1" title="Edytuj" onClick={() => startEdit(m)}>✎</button>
                                                                    <button className="btn btn-outline-danger btn-sm p-0 px-1" title="Usuń" onClick={() => deleteMeter(m.id)}>&times;</button>
                                                                </div>
                                                            </td>
                                                        </tr>
                                                    );
                                                })}
                                            </tbody>
                                        </table>
                                    </div>
                                    <div className={`card card-body ${editingMeterId ? 'border-primary' : 'bg-light border-0'}`}>
                                        <h6 className="fw-bold mb-3 d-flex justify-content-between">
                                            {editingMeterId ? 'Edytuj Licznik' : 'Dodaj Nowy Licznik'}
                                            {editingMeterId && <button className="btn btn-link btn-sm p-0 text-decoration-none" onClick={cancelEdit}>Anuluj edycję</button>}
                                        </h6>
                                        <div className="row g-2">
                                            <div className="col-md-6"><input type="text" className="form-control form-control-sm" placeholder="Nazwa (np. Hala A)" value={newMeterName} onChange={e => setNewMeterName(e.target.value)} /></div>
                                            <div className="col-md-6"><input type="text" className="form-control form-control-sm" placeholder="Adres IP" value={newMeterIP} onChange={e => setNewMeterIP(e.target.value)} /></div>
                                            <div className="col-md-6"><input type="text" className="form-control form-control-sm" placeholder="Lokalizacja (opcjonalnie)" value={newMeterLoc} onChange={e => setNewMeterLoc(e.target.value)} /></div>
                                            <div className="col-md-6"><input type="number" className="form-control form-control-sm" placeholder="Moc Umowna (kW)" value={newMeterLimit} onChange={e => setNewMeterLimit(e.target.value)} /></div>
                                            <div className="col-md-6">
                                                <div className="input-group input-group-sm">
                                                    <span className="input-group-text">Unit ID</span>
                                                    <input type="number" className="form-control" value={newMeterUnitId} onChange={e => setNewMeterUnitId(e.target.value)} />
                                                </div>
                                            </div>
                                            <div className="col-md-6">
                                                <div className="input-group input-group-sm">
                                                    <span className="input-group-text">Port</span>
                                                    <input type="number" className="form-control" value={newMeterPort} onChange={e => setNewMeterPort(e.target.value)} />
                                                </div>
                                            </div>
                                            {user?.role === 'admin' && (
                                                <div className="col-12">
                                                    <label className="form-label form-label-sm mb-1 text-muted small">Licznik nadrzędny (topologia)</label>
                                                    <select
                                                        className="form-select form-select-sm"
                                                        value={newMeterParentId}
                                                        onChange={e => setNewMeterParentId(e.target.value === '' ? '' : parseInt(e.target.value))}
                                                    >
                                                        <option value="">Brak (korzeń)</option>
                                                        {meters
                                                            .filter(m => m.id !== editingMeterId)
                                                            .map(m => (
                                                                <option key={m.id} value={m.id}>{m.name}{m.location ? ` (${m.location})` : ''}</option>
                                                            ))
                                                        }
                                                    </select>
                                                </div>
                                            )}
                                            <div className="col-12 mt-3 d-flex gap-2">
                                                <button className="btn btn-outline-secondary btn-sm flex-grow-1" onClick={testConnection} disabled={isTesting}>{isTesting ? 'Testowanie...' : '📡 Testuj połączenie'}</button>
                                                <button className={`btn ${editingMeterId ? 'btn-success' : 'btn-primary'} btn-sm flex-grow-1`} onClick={addMeter}>
                                                    {editingMeterId ? 'Zapisz Zmiany' : 'Dodaj Licznik'}
                                                </button>
                                            </div>
                                            {testResult && <div className={`col-12 mt-2 alert ${testResult.status === 'success' ? 'alert-success' : 'alert-danger'} py-1 small mb-0`}>{testResult.message}</div>}
                                        </div>
                                    </div>
                                </div>
                            )}
                            {settingsTab === 'groups' && (
                                <div>
                                    <h6 className="fw-bold mb-3">Utwórz Nową Grupę</h6>
                                    <input type="text" className="form-control mb-2" placeholder="Nazwa grupy (np. Linie Produkcyjne)" value={newGroupName} onChange={(e) => setNewGroupName(e.target.value)} />
                                    <div className="card card-body bg-light p-2 mb-2 border-0" style={{maxHeight: '150px', overflowY: 'auto'}}>
                                        <small className="text-muted d-block mb-2">Wybierz liczniki:</small>
                                        {meters.map(m => (
                                            <div key={m.id} className="form-check small">
                                                <input className="form-check-input" type="checkbox" checked={newGroupMeters.has(m.id)} onChange={() => toggleMeterInGroup(m.id)} />
                                                <label className="form-check-label">
                                                    {m.name} {m.location ? `(${m.location})` : ''}
                                                </label>
                                            </div>
                                        ))}
                                    </div>
                                    <button className="btn btn-primary w-100 btn-sm shadow-sm" onClick={createGroup}>Utwórz Grupę</button>
                                    <hr /><h6 className="fw-bold mb-3">Istniejące Grupy</h6>
                                    <ul className="list-group">
                                        {groups.map(g => (
                                            <li key={g.id} className="list-group-item d-flex justify-content-between align-items-center py-1">
                                                <div className="small"><strong>{g.name}</strong> ({g.meter_ids.length} liczniki)</div>
                                                <button className="btn btn-outline-danger btn-sm py-0 px-1" onClick={() => deleteGroup(g.id)}>Usuń</button>
                                            </li>
                                        ))}
                                    </ul>
                                </div>
                            )}
                            {settingsTab === 'energy_guard' && (
                                <div>
                                    <h6 className="fw-bold mb-3">EnergyGuard — wykrywanie zakłóceń harmonicznych</h6>
                                    <div className="mb-3">
                                        <label className="form-label fw-bold">Próg alarmu THD_U (%)</label>
                                        <input
                                            type="number"
                                            step="0.1"
                                            min="0.1"
                                            max="100"
                                            className="form-control"
                                            value={thdThreshold}
                                            onChange={(e) => setThdThreshold(e.target.value)}
                                        />
                                        <div className="form-text">Alarm gdy średnie THD napięcia na korzeniu przekroczy ten próg. Domyślnie: 8%.</div>
                                    </div>
                                    <div className="mb-3">
                                        <label className="form-label fw-bold">Okno korelacji (sekundy)</label>
                                        <input
                                            type="number"
                                            step="10"
                                            min="10"
                                            max="3600"
                                            className="form-control"
                                            value={corrWindowSec}
                                            onChange={(e) => setCorrWindowSec(e.target.value)}
                                        />
                                        <div className="form-text">Okres analizy ΔI_h vs ΔP do rozróżnienia winowajców od ofiar. Domyślnie: 120 s.</div>
                                    </div>
                                    <button className="btn btn-success w-100 shadow-sm" onClick={saveEnergyGuardSettings}>Zapisz ustawienia EnergyGuard</button>
                                    {egSaveMsg && <div className="mt-2 text-center small text-success">{egSaveMsg}</div>}
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}

export default App;