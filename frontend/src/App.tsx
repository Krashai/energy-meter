import React, { useState, useEffect } from 'react';
import { ComposedChart, Line, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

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

function App() {
    // --- State ---
    const [token, setToken] = useState<string | null>(localStorage.getItem('em_token'));
    const [user, setUser] = useState<User | null>(null);
    const [loginUsername, setLoginUsername] = useState('');
    const [loginPassword, setLoginPassword] = useState('');
    const [isLoggingIn, setIsLoggingIn] = useState(false);

    // Data
    const [meters, setMeters] = useState<Meter[]>([]);
    const [groups, setGroups] = useState<MeterGroup[]>([]);
    
    // Selection
    const [selectedSource, setSelectedSource] = useState<string>(''); 
    
    const [dateFrom, setDateFrom] = useState<string>(new Date(Date.now() - 24 * 60 * 60 * 1000).toISOString().slice(0, 16));
    const [dateTo, setDateTo] = useState<string>(new Date().toISOString().slice(0, 16));
    const [granularity, setGranularity] = useState<string>('1h');
    
    // Report
    const [report, setReport] = useState<ReportResponse | null>(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    // Settings Modal
    const [showSettings, setShowSettings] = useState(false);
    const [settingsTab, setSettingsTab] = useState<'general' | 'meters' | 'groups'>('general');
    
    // Settings - Rate
    const [currentRate, setCurrentRate] = useState<number>(0.65);
    const [newRate, setNewRate] = useState<string>('0.65');
    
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
            .then(data => {
                setMeters(data);
                // Default selection if empty
                if (!selectedSource && data.length > 0) {
                    setSelectedSource(`meter:${data[0].id}`);
                }
            })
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

            if (!isJson) {
                throw new Error("Server returned non-JSON response");
            }

            const data = await response.json();
            localStorage.setItem('em_token', data.access_token);
            setToken(data.access_token);
            setLoginPassword(''); // Clear password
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
        setReport(null);
    };

    // --- Actions ---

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

            if (idsToSend.length === 0) throw new Error("No meters selected");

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

    // --- Meter Actions ---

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
                body: JSON.stringify({
                    ip_address: newMeterIP,
                    modbus_port: 502,
                    modbus_unit_id: 1
                })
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
        if (!newMeterName || !newMeterIP || !newMeterLimit) {
            return alert("Name, IP and Power Limit are required.");
        }

        try {
            const payload = {
                name: newMeterName,
                ip_address: newMeterIP,
                location: newMeterLoc,
                contracted_power_kw: parseFloat(newMeterLimit),
                modbus_unit_id: 1,
                modbus_port: 502,
                is_active: true
            };

            const response = await fetch('/meters', {
                method: 'POST',
                headers: { 
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify(payload)
            });

            if (!response.ok) {
                const err = await response.json();
                throw new Error(err.detail || "Failed to add meter");
            }

            // Refresh data
            fetchInitialData();
            
            // Clear form
            setNewMeterName('');
            setNewMeterIP('');
            setNewMeterLoc('');
            setNewMeterLimit('');
            setTestResult(null);
            alert("Meter added successfully!");

        } catch (err: any) {
            alert(err.message);
        }
    };

    const deleteMeter = async (id: number) => {
        if (!confirm("Are you sure you want to delete this meter? This will NOT delete historical data, but the meter will be removed from configuration.")) return;
        
        try {
            const response = await fetch(`/meters/${id}`, { 
                method: 'DELETE',
                headers: { 'Authorization': `Bearer ${token}` }
            });
            if (!response.ok) throw new Error("Failed to delete meter");
            
            fetchInitialData();
        } catch (err: any) {
            alert(err.message);
        }
    };

    // --- Group Actions ---

    const createGroup = async () => {
        if (!newGroupName) return alert("Enter group name");
        if (newGroupMeters.size === 0) return alert("Select at least one meter");

        try {
            const response = await fetch('/groups', {
                method: 'POST',
                headers: { 
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify({
                    name: newGroupName,
                    meter_ids: Array.from(newGroupMeters)
                })
            });

            if (!response.ok) throw new Error("Failed to create group");
            
            fetchInitialData(); // Refresh all
            setNewGroupName('');
            setNewGroupMeters(new Set());
            alert("Group created!");
        } catch (err: any) {
            alert(err.message);
        }
    };

    const deleteGroup = async (id: number) => {
        if (!confirm("Delete this group?")) return;
        try {
            await fetch(`/groups/${id}`, { 
                method: 'DELETE',
                headers: { 'Authorization': `Bearer ${token}` }
            });
            fetchInitialData();
        } catch (err) {
            console.error(err);
        }
    };

    const toggleMeterInGroup = (id: number) => {
        const next = new Set(newGroupMeters);
        if (next.has(id)) next.delete(id);
        else next.add(id);
        setNewGroupMeters(next);
    };

    // --- Render ---

    if (!token) {
        return (
            <div className="container d-flex justify-content-center align-items-center min-vh-100">
                <div className="card shadow-lg" style={{ width: '400px' }}>
                    <div className="card-body p-4">
                        <div className="text-center mb-4">
                            <h2 className="text-primary fw-bold"><i className="bi bi-lightning-fill"></i> Energy Monitor</h2>
                            <p className="text-muted">Please sign in to continue</p>
                        </div>
                        <form onSubmit={handleLogin}>
                            <div className="mb-3">
                                <label className="form-label">Username</label>
                                <input 
                                    type="text" 
                                    className="form-control" 
                                    value={loginUsername} 
                                    onChange={e => setLoginUsername(e.target.value)} 
                                    required 
                                />
                            </div>
                            <div className="mb-4">
                                <label className="form-label">Password</label>
                                <input 
                                    type="password" 
                                    className="form-control" 
                                    value={loginPassword} 
                                    onChange={e => setLoginPassword(e.target.value)} 
                                    required 
                                />
                            </div>
                            {error && <div className="alert alert-danger py-2 small mb-3">{error}</div>}
                            <button 
                                type="submit" 
                                className="btn btn-primary w-100 fw-bold" 
                                disabled={isLoggingIn}
                            >
                                {isLoggingIn ? 'Signing in...' : 'Sign In'}
                            </button>
                        </form>
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className="container-fluid py-4 bg-light min-vh-100 position-relative">
            <header className="mb-4 d-flex justify-content-between align-items-center">
                <h2 className="fw-bold text-primary mb-0"><i className="bi bi-lightning-fill me-2"></i>Energy Monitor</h2>
                
                <div className="d-flex align-items-center gap-3">
                    {user && (
                        <div className="text-end d-none d-md-block">
                            <div className="fw-bold small">{user.full_name}</div>
                            <div className="text-muted xsmall" style={{fontSize: '0.75em'}}>{user.role.toUpperCase()}</div>
                        </div>
                    )}
                    <button 
                        className="btn btn-outline-secondary d-flex align-items-center gap-2"
                        onClick={() => setShowSettings(true)}
                    >
                        <span>⚙️ Settings</span>
                    </button>
                    <button 
                        className="btn btn-outline-danger d-flex align-items-center gap-2"
                        onClick={handleLogout}
                    >
                        <span>🚪 Logout</span>
                    </button>
                </div>
            </header>

            {/* Settings Modal */}
            {showSettings && (
                <div className="position-fixed top-0 start-0 w-100 h-100 bg-dark bg-opacity-50 d-flex justify-content-center align-items-center" style={{ zIndex: 1050 }}>
                    <div className="card shadow-lg" style={{ width: '800px', maxHeight: '90vh' }}>
                        <div className="card-header bg-white">
                            <ul className="nav nav-tabs card-header-tabs">
                                <li className="nav-item">
                                    <button 
                                        className={`nav-link ${settingsTab === 'general' ? 'active fw-bold' : ''}`}
                                        onClick={() => setSettingsTab('general')}
                                    >
                                        General
                                    </button>
                                </li>
                                <li className="nav-item">
                                    <button 
                                        className={`nav-link ${settingsTab === 'meters' ? 'active fw-bold' : ''}`}
                                        onClick={() => setSettingsTab('meters')}
                                    >
                                        Meters
                                    </button>
                                </li>
                                <li className="nav-item">
                                    <button 
                                        className={`nav-link ${settingsTab === 'groups' ? 'active fw-bold' : ''}`}
                                        onClick={() => setSettingsTab('groups')}
                                    >
                                        Groups
                                    </button>
                                </li>
                                <li className="nav-item ms-auto">
                                     <button className="btn-close mt-2" onClick={() => setShowSettings(false)}></button>
                                </li>
                            </ul>
                        </div>
                        
                        <div className="card-body overflow-auto">
                            
                            {/* TAB: GENERAL */}
                            {settingsTab === 'general' && (
                                <div>
                                    <div className="mb-3">
                                        <label className="form-label fw-bold">Energy Rate (PLN/kWh)</label>
                                        <input 
                                            type="number" step="0.01" className="form-control" 
                                            value={newRate} onChange={(e) => setNewRate(e.target.value)}
                                        />
                                        <div className="form-text">Global rate used for all cost calculations.</div>
                                    </div>
                                    <button className="btn btn-success w-100" onClick={saveGeneralSettings}>Save Rate</button>
                                </div>
                            )}

                            {/* TAB: METERS */}
                            {settingsTab === 'meters' && (
                                <div>
                                    <h6 className="fw-bold mb-3">Configured Meters</h6>
                                    <div className="table-responsive mb-4" style={{maxHeight: '300px'}}>
                                        <table className="table table-sm table-hover border">
                                            <thead className="table-light">
                                                <tr>
                                                    <th>Name</th>
                                                    <th>IP</th>
                                                    <th>Location</th>
                                                    <th>Limit</th>
                                                    <th>Action</th>
                                                </tr>
                                            </thead>
                                            <tbody>
                                                {meters.map(m => (
                                                    <tr key={m.id}>
                                                        <td>{m.name}</td>
                                                        <td className="font-monospace small">{m.ip_address}</td>
                                                        <td>{m.location}</td>
                                                        <td>{m.contracted_power_kw} kW</td>
                                                        <td>
                                                            <button 
                                                                className="btn btn-outline-danger btn-sm py-0 px-2"
                                                                onClick={() => deleteMeter(m.id)}
                                                            >
                                                                &times;
                                                            </button>
                                                        </td>
                                                    </tr>
                                                ))}
                                            </tbody>
                                        </table>
                                    </div>

                                    <div className="card card-body bg-light">
                                        <h6 className="fw-bold mb-3">Add New Meter</h6>
                                        <div className="row g-2">
                                            <div className="col-md-6">
                                                <input type="text" className="form-control form-control-sm" placeholder="Name (e.g. Hall A)" 
                                                    value={newMeterName} onChange={e => setNewMeterName(e.target.value)} />
                                            </div>
                                            <div className="col-md-6">
                                                <input type="text" className="form-control form-control-sm" placeholder="IP Address (e.g. 192.168.1.100)"
                                                    value={newMeterIP} onChange={e => setNewMeterIP(e.target.value)} />
                                            </div>
                                            <div className="col-md-6">
                                                <input type="text" className="form-control form-control-sm" placeholder="Location (Optional)"
                                                    value={newMeterLoc} onChange={e => setNewMeterLoc(e.target.value)} />
                                            </div>
                                            <div className="col-md-6">
                                                <input type="number" className="form-control form-control-sm" placeholder="Power Limit (kW)"
                                                    value={newMeterLimit} onChange={e => setNewMeterLimit(e.target.value)} />
                                            </div>
                                            <div className="col-12 mt-3 d-flex gap-2">
                                                <button 
                                                    className="btn btn-outline-secondary btn-sm flex-grow-1" 
                                                    onClick={testConnection}
                                                    disabled={isTesting}
                                                >
                                                    {isTesting ? 'Testing...' : '📡 Test Connection'}
                                                </button>
                                                <button className="btn btn-primary btn-sm flex-grow-1" onClick={addMeter}>Add Meter</button>
                                            </div>
                                            {testResult && (
                                                <div className={`col-12 mt-2 alert ${testResult.status === 'success' ? 'alert-success' : 'alert-danger'} py-2 small mb-0`}>
                                                    {testResult.status === 'success' ? '✅ ' : '❌ '}
                                                    {testResult.message}
                                                </div>
                                            )}
                                        </div>
                                    </div>
                                </div>
                            )}

                            {/* TAB: GROUPS */}
                            {settingsTab === 'groups' && (
                                <div>
                                    <h6 className="fw-bold mb-3">Create New Group</h6>
                                    <div className="mb-3">
                                        <input 
                                            type="text" className="form-control mb-2" placeholder="Group Name (e.g. Production Lines)"
                                            value={newGroupName} onChange={(e) => setNewGroupName(e.target.value)}
                                        />
                                        <div className="card card-body bg-light p-2 mb-2" style={{maxHeight: '150px', overflowY: 'auto'}}>
                                            <small className="text-muted d-block mb-2">Select Meters:</small>
                                            {meters.map(m => (
                                                <div key={m.id} className="form-check">
                                                    <input 
                                                        className="form-check-input" type="checkbox"
                                                        checked={newGroupMeters.has(m.id)}
                                                        onChange={() => toggleMeterInGroup(m.id)}
                                                    />
                                                    <label className="form-check-label small">{m.name}</label>
                                                </div>
                                            ))}
                                        </div>
                                        <button className="btn btn-primary w-100 btn-sm" onClick={createGroup}>Create Group</button>
                                    </div>
                                    
                                    <hr />
                                    <h6 className="fw-bold mb-3">Existing Groups</h6>
                                    {groups.length === 0 && <p className="text-muted small">No groups defined.</p>}
                                    <ul className="list-group">
                                        {groups.map(g => (
                                            <li key={g.id} className="list-group-item d-flex justify-content-between align-items-center">
                                                <div>
                                                    <strong>{g.name}</strong>
                                                    <div className="text-muted xsmall" style={{fontSize: '0.8em'}}>
                                                        {g.meter_ids.length} meters
                                                    </div>
                                                </div>
                                                <button className="btn btn-outline-danger btn-sm" onClick={() => deleteGroup(g.id)}>Delete</button>
                                            </li>
                                        ))}
                                    </ul>
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            )}

            {/* Main Filters */}
            <div className="card shadow-sm mb-4">
                <div className="card-body">
                    <div className="row g-3 align-items-end">
                        <div className="col-md-3">
                            <label className="form-label fw-bold">Source</label>
                            <select 
                                className="form-select" 
                                value={selectedSource} 
                                onChange={(e) => setSelectedSource(e.target.value)}
                            >
                                <option value="" disabled>Select Source...</option>
                                <optgroup label="Groups">
                                    {groups.map(g => (
                                        <option key={`group:${g.id}`} value={`group:${g.id}`}>📦 {g.name}</option>
                                    ))}
                                </optgroup>
                                <optgroup label="Single Meters">
                                    {meters.map(m => (
                                        <option key={`meter:${m.id}`} value={`meter:${m.id}`}>🔌 {m.name}</option>
                                    ))}
                                </optgroup>
                            </select>
                        </div>
                        <div className="col-md-3">
                            <label className="form-label fw-bold">From</label>
                            <input 
                                type="datetime-local" className="form-control" 
                                value={dateFrom} onChange={(e) => setDateFrom(e.target.value)} 
                            />
                        </div>
                        <div className="col-md-3">
                            <label className="form-label fw-bold">To</label>
                            <input 
                                type="datetime-local" className="form-control" 
                                value={dateTo} onChange={(e) => setDateTo(e.target.value)} 
                            />
                        </div>
                        <div className="col-md-2">
                            <label className="form-label fw-bold">Step</label>
                            <select 
                                className="form-select" 
                                value={granularity} onChange={(e) => setGranularity(e.target.value)}
                            >
                                <option value="15m">15 Minutes</option>
                                <option value="1h">1 Hour</option>
                                <option value="1d">1 Day</option>
                            </select>
                        </div>
                        <div className="col-md-1">
                            <button 
                                className="btn btn-primary w-100 fw-bold" 
                                onClick={generateReport}
                                disabled={loading || !selectedSource}
                            >
                                {loading ? '...' : 'Go'}
                            </button>
                        </div>
                    </div>
                </div>
            </div>

            {error && <div className="alert alert-danger">{error}</div>}

            {report && (
                <>
                    {/* KPIs */}
                    <div className="row g-4 mb-4">
                        <div className="col-md-4">
                            <div className="card border-0 shadow-sm bg-primary text-white h-100">
                                <div className="card-body">
                                    <h6 className="opacity-75">Total Energy</h6>
                                    <h2 className="fw-bold mb-0">{report.total_energy_kwh.toFixed(2)} <span className="fs-6">kWh</span></h2>
                                    <small className="opacity-50">{report.device_name}</small>
                                </div>
                            </div>
                        </div>
                        <div className="col-md-4">
                            <div className="card border-0 shadow-sm bg-success text-white h-100">
                                <div className="card-body">
                                    <h6 className="opacity-75">Total Cost</h6>
                                    <h2 className="fw-bold mb-0">{report.total_cost_pln.toFixed(2)} <span className="fs-6">PLN</span></h2>
                                    <small className="opacity-50">Rate: {currentRate} PLN/kWh</small>
                                </div>
                            </div>
                        </div>
                        <div className="col-md-4">
                            <div className="card border-0 shadow-sm bg-warning text-dark h-100">
                                <div className="card-body">
                                    <h6 className="opacity-75">Peak Power</h6>
                                    <h2 className="fw-bold mb-0">{report.max_power_kw.toFixed(2)} <span className="fs-6">kW</span></h2>
                                    <small className="opacity-50">Combined Peak</small>
                                </div>
                            </div>
                        </div>
                    </div>

                    {/* Chart */}
                    <div className="card shadow-sm mb-4">
                        <div className="card-header bg-white py-3">
                            <h5 className="mb-0 fw-bold">Consumption Profile</h5>
                        </div>
                        <div className="card-body" style={{ height: '400px' }}>
                            <ResponsiveContainer width="100%" height="100%">
                                <ComposedChart data={report.data}>
                                    <CartesianGrid strokeDasharray="3 3" opacity={0.5} />
                                    <XAxis 
                                        dataKey="time" 
                                        tickFormatter={(t) => new Date(t).toLocaleString()} 
                                        minTickGap={30}
                                    />
                                    <YAxis yAxisId="left" label={{ value: 'Power (kW)', angle: -90, position: 'insideLeft' }} />
                                    <YAxis yAxisId="right" orientation="right" label={{ value: 'Energy (kWh)', angle: 90, position: 'insideRight' }} />
                                    <Tooltip labelFormatter={(t) => new Date(t).toLocaleString()} />
                                    <Legend />
                                    <Bar yAxisId="right" dataKey="active_energy_kwh" name="Energy (kWh)" fill="#82ca9d" barSize={20} opacity={0.8} />
                                    <Line yAxisId="left" type="monotone" dataKey="avg_power_kw" name="Avg Power (kW)" stroke="#8884d8" strokeWidth={2} dot={false} />
                                    <Line yAxisId="left" type="monotone" dataKey="max_power_kw" name="Max Power (kW)" stroke="#ff7300" strokeWidth={2} dot={false} />
                                </ComposedChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                </>
            )}
        </div>
    );
}

export default App;
