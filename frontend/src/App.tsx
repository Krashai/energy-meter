import React, { useState, useEffect } from 'react';
import { Routes, Route, Link, useNavigate, useLocation } from 'react-router-dom';

// Pages
import Dashboard from './pages/Dashboard';
import ExportPage from './pages/ExportPage';

// --- Types ---

interface Meter {
    id: number;
    name: string;
    ip_address: string;
    location: string;
    contracted_power_kw: number;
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

    // Settings Modal
    const [showSettings, setShowSettings] = useState(false);
    const [settingsTab, setSettingsTab] = useState<'general' | 'meters' | 'groups'>('general');
    
    // Settings - Groups
    const [newGroupName, setNewGroupName] = useState('');
    const [newGroupMeters, setNewGroupMeters] = useState<Set<number>>(new Set());

    // Settings - Add Meter Form
    const [newMeterName, setNewMeterName] = useState('');
    const [newMeterIP, setNewMeterIP] = useState('');
    const [newMeterLoc, setNewMeterLoc] = useState('');
    const [newMeterLimit, setNewMeterLimit] = useState('');
    const [isTesting, setIsTesting] = useState(false);
    const [testResult, setTestResult] = useState<{status: string, message: string} | null>(null);

    const navigate = useNavigate();
    const location = useLocation();

    // --- Effects ---

    useEffect(() => {
        if (token) {
            fetchUserData();
            fetchInitialData();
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
            .catch(err => console.error("Failed to fetch user", err));
    };

    const fetchInitialData = () => {
        const headers = { 'Authorization': `Bearer ${token}` };
        
        fetch('/meters', { headers })
            .then(res => res.ok ? res.json() : [])
            .then(data => setMeters(data))
            .catch(err => console.error("Failed to fetch meters", err));

        fetch('/groups', { headers })
            .then(res => res.ok ? res.json() : [])
            .then(data => setGroups(data))
            .catch(err => console.error("Failed to fetch groups", err));

        fetch('/settings', { headers })
            .then(res => res.ok ? res.json() : null)
            .then(data => {
                if (data) {
                    setCurrentRate(data.energy_price_kwh);
                    setNewRate(data.energy_price_kwh.toString());
                }
            })
            .catch(err => console.error("Failed to fetch settings", err));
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
                throw new Error(errorData?.detail || `Login failed with status ${response.status}`);
            }

            const data = await response.json();
            localStorage.setItem('em_token', data.access_token);
            setToken(data.access_token);
            setLoginPassword('');
        } catch (err: any) {
            setError(err.message);
        } finally {
            setIsLoggingIn(false);
        }
    };

    const handleLogout = () => {
        localStorage.removeItem('em_token');
        setToken(null);
        setUser(null);
        navigate('/');
    };

    // --- Settings Actions ---

    const saveGeneralSettings = async () => {
        try {
            const rate = parseFloat(newRate);
            if (isNaN(rate) || rate <= 0) throw new Error("Invalid rate");

            const response = await fetch('/settings', {
                method: 'PUT',
                headers: { 
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify({ energy_price_kwh: rate })
            });

            if (!response.ok) throw new Error("Failed to save settings");
            setCurrentRate(rate);
            alert("Settings saved!");
        } catch (err: any) {
            alert(err.message);
        }
    };

    const testConnection = async () => {
        if (!newMeterIP) return alert("IP Address is required for testing.");
        setIsTesting(true);
        setTestResult(null);
        try {
            const response = await fetch('/meters/test', {
                method: 'POST',
                headers: { 
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify({ ip_address: newMeterIP, modbus_port: 502, modbus_unit_id: 1 })
            });
            const data = await response.json();
            setTestResult(data);
        } catch (err: any) {
            setTestResult({ status: 'error', message: "Network error: " + err.message });
        } finally {
            setIsTesting(false);
        }
    };

    const addMeter = async () => {
        if (!newMeterName || !newMeterIP || !newMeterLimit) return alert("Name, IP and Power Limit are required.");
        try {
            const response = await fetch('/meters', {
                method: 'POST',
                headers: { 
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify({
                    name: newMeterName, ip_address: newMeterIP, location: newMeterLoc,
                    contracted_power_kw: parseFloat(newMeterLimit), modbus_unit_id: 1, modbus_port: 502, is_active: true
                })
            });
            if (!response.ok) throw new Error("Failed to add meter");
            fetchInitialData();
            setNewMeterName(''); setNewMeterIP(''); setNewMeterLoc(''); setNewMeterLimit(''); setTestResult(null);
            alert("Meter added!");
        } catch (err: any) { alert(err.message); }
    };

    const deleteMeter = async (id: number) => {
        if (!confirm("Are you sure?")) return;
        try {
            await fetch(`/meters/${id}`, { method: 'DELETE', headers: { 'Authorization': `Bearer ${token}` } });
            fetchInitialData();
        } catch (err: any) { alert(err.message); }
    };

    const createGroup = async () => {
        if (!newGroupName || newGroupMeters.size === 0) return alert("Fill all fields");
        try {
            await fetch('/groups', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
                body: JSON.stringify({ name: newGroupName, meter_ids: Array.from(newGroupMeters) })
            });
            fetchInitialData();
            setNewGroupName(''); setNewGroupMeters(new Set());
            alert("Group created!");
        } catch (err: any) { alert(err.message); }
    };

    const deleteGroup = async (id: number) => {
        if (!confirm("Delete group?")) return;
        try {
            await fetch(`/groups/${id}`, { method: 'DELETE', headers: { 'Authorization': `Bearer ${token}` } });
            fetchInitialData();
        } catch (err) { console.error(err); }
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
                            <p className="text-muted small">Sign in to your account</p>
                        </div>
                        <form onSubmit={handleLogin}>
                            <div className="mb-3">
                                <label className="form-label small fw-bold">Username</label>
                                <input type="text" className="form-control form-control-lg" value={loginUsername} onChange={e => setLoginUsername(e.target.value)} required />
                            </div>
                            <div className="mb-4">
                                <label className="form-label small fw-bold">Password</label>
                                <input type="password" className="form-control form-control-lg" value={loginPassword} onChange={e => setLoginPassword(e.target.value)} required />
                            </div>
                            {error && <div className="alert alert-danger py-2 small mb-3">{error}</div>}
                            <button type="submit" className="btn btn-primary btn-lg w-100 fw-bold" disabled={isLoggingIn}>
                                {isLoggingIn ? '...' : 'Sign In'}
                            </button>
                        </form>
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className="bg-light min-vh-100">
            {/* Navigation Bar */}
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
                                <Link className={`nav-link ${location.pathname === '/' ? 'active fw-bold' : ''}`} to="/">Dashboard</Link>
                            </li>
                            <li className="nav-item">
                                <Link className={`nav-link ${location.pathname === '/export' ? 'active fw-bold' : ''}`} to="/export">Reports & Export</Link>
                            </li>
                        </ul>
                        
                        <div className="d-flex align-items-center gap-3">
                            {user && (
                                <div className="text-white text-end d-none d-md-block">
                                    <div className="fw-bold small lh-1">{user.full_name}</div>
                                    <div className="opacity-75 xsmall text-uppercase" style={{fontSize: '0.7em'}}>{user.role}</div>
                                </div>
                            )}
                            <button className="btn btn-light btn-sm fw-bold" onClick={() => setShowSettings(true)}>⚙️ Settings</button>
                            <button className="btn btn-outline-light btn-sm fw-bold" onClick={handleLogout}>🚪 Logout</button>
                        </div>
                    </div>
                </div>
            </nav>

            <div className="container-fluid px-4 pb-5">
                <Routes>
                    <Route path="/" element={<Dashboard token={token} meters={meters} groups={groups} currentRate={currentRate} />} />
                    <Route path="/export" element={<ExportPage token={token} meters={meters} currentRate={currentRate} />} />
                </Routes>
            </div>

            {/* Settings Modal (kept here for simplicity as it's a global action) */}
            {showSettings && (
                <div className="position-fixed top-0 start-0 w-100 h-100 bg-dark bg-opacity-50 d-flex justify-content-center align-items-center" style={{ zIndex: 1050 }}>
                    <div className="card shadow-lg" style={{ width: '800px', maxHeight: '90vh' }}>
                        <div className="card-header bg-white">
                            <ul className="nav nav-tabs card-header-tabs">
                                <li className="nav-item">
                                    <button className={`nav-link ${settingsTab === 'general' ? 'active fw-bold' : ''}`} onClick={() => setSettingsTab('general')}>General</button>
                                </li>
                                <li className="nav-item">
                                    <button className={`nav-link ${settingsTab === 'meters' ? 'active fw-bold' : ''}`} onClick={() => setSettingsTab('meters')}>Meters</button>
                                </li>
                                <li className="nav-item">
                                    <button className={`nav-link ${settingsTab === 'groups' ? 'active fw-bold' : ''}`} onClick={() => setSettingsTab('groups')}>Groups</button>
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
                                        <label className="form-label fw-bold">Energy Rate (PLN/kWh)</label>
                                        <input type="number" step="0.01" className="form-control" value={newRate} onChange={(e) => setNewRate(e.target.value)} />
                                    </div>
                                    <button className="btn btn-success w-100" onClick={saveGeneralSettings}>Save Rate</button>
                                </div>
                            )}
                            {settingsTab === 'meters' && (
                                <div>
                                    <h6 className="fw-bold mb-3">Configured Meters</h6>
                                    <div className="table-responsive mb-4" style={{maxHeight: '300px'}}>
                                        <table className="table table-sm table-hover border small">
                                            <thead className="table-light">
                                                <tr><th>Name</th><th>IP</th><th>Location</th><th>Limit</th><th>Action</th></tr>
                                            </thead>
                                            <tbody>
                                                {meters.map(m => (
                                                    <tr key={m.id}>
                                                        <td>{m.name}</td><td className="font-monospace">{m.ip_address}</td><td>{m.location}</td><td>{m.contracted_power_kw} kW</td>
                                                        <td><button className="btn btn-outline-danger btn-sm p-0 px-1" onClick={() => deleteMeter(m.id)}>&times;</button></td>
                                                    </tr>
                                                ))}
                                            </tbody>
                                        </table>
                                    </div>
                                    <div className="card card-body bg-light">
                                        <h6 className="fw-bold mb-3">Add New Meter</h6>
                                        <div className="row g-2">
                                            <div className="col-md-6"><input type="text" className="form-control form-control-sm" placeholder="Name" value={newMeterName} onChange={e => setNewMeterName(e.target.value)} /></div>
                                            <div className="col-md-6"><input type="text" className="form-control form-control-sm" placeholder="IP" value={newMeterIP} onChange={e => setNewMeterIP(e.target.value)} /></div>
                                            <div className="col-md-6"><input type="text" className="form-control form-control-sm" placeholder="Location" value={newMeterLoc} onChange={e => setNewMeterLoc(e.target.value)} /></div>
                                            <div className="col-md-6"><input type="number" className="form-control form-control-sm" placeholder="Limit" value={newMeterLimit} onChange={e => setNewMeterLimit(e.target.value)} /></div>
                                            <div className="col-12 mt-3 d-flex gap-2">
                                                <button className="btn btn-outline-secondary btn-sm flex-grow-1" onClick={testConnection} disabled={isTesting}>{isTesting ? 'Testing...' : '📡 Test'}</button>
                                                <button className="btn btn-primary btn-sm flex-grow-1" onClick={addMeter}>Add Meter</button>
                                            </div>
                                            {testResult && <div className={`col-12 mt-2 alert ${testResult.status === 'success' ? 'alert-success' : 'alert-danger'} py-1 small mb-0`}>{testResult.message}</div>}
                                        </div>
                                    </div>
                                </div>
                            )}
                            {settingsTab === 'groups' && (
                                <div>
                                    <h6 className="fw-bold mb-3">Create New Group</h6>
                                    <input type="text" className="form-control mb-2" placeholder="Group Name" value={newGroupName} onChange={(e) => setNewGroupName(e.target.value)} />
                                    <div className="card card-body bg-light p-2 mb-2" style={{maxHeight: '150px', overflowY: 'auto'}}>
                                        {meters.map(m => (
                                            <div key={m.id} className="form-check small"><input className="form-check-input" type="checkbox" checked={newGroupMeters.has(m.id)} onChange={() => toggleMeterInGroup(m.id)} /><label className="form-check-label">{m.name}</label></div>
                                        ))}
                                    </div>
                                    <button className="btn btn-primary w-100 btn-sm" onClick={createGroup}>Create Group</button>
                                    <hr /><h6 className="fw-bold mb-3">Existing Groups</h6>
                                    <ul className="list-group">
                                        {groups.map(g => (
                                            <li key={g.id} className="list-group-item d-flex justify-content-between align-items-center py-1">
                                                <div className="small"><strong>{g.name}</strong> ({g.meter_ids.length} meters)</div>
                                                <button className="btn btn-outline-danger btn-sm py-0 px-1" onClick={() => deleteGroup(g.id)}>Delete</button>
                                            </li>
                                        ))}
                                    </ul>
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