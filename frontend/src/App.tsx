import React, { useState, useEffect, useCallback, useRef } from 'react';
import { Routes, Route, Link, useNavigate, useLocation } from 'react-router-dom';
import { Zap, LayoutDashboard, BarChart2, ScrollText, GitFork, Gauge, Receipt, Moon, Power, Settings, LogOut, X, Wifi, Pencil, Trash2, Plus, Radio } from 'lucide-react';

import { API_BASE } from './config';

// Pages
import Dashboard from './pages/Dashboard';
import ExportPage from './pages/ExportPage';
import BillingPage from './pages/BillingPage';
import LogsPage from './pages/LogsPage';
import StandstillPage from './pages/StandstillPage';
import TopologyPage from './pages/TopologyPage';
import PowerGuardPage from './pages/PowerGuardPage';
import StartupPage from './pages/StartupPage';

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
    const [sitePower, setSitePower] = useState<string>('');
    const [siteMeters, setSiteMeters] = useState<Set<number>>(new Set());

    // Settings Modal
    const [showSettings, setShowSettings] = useState(false);
    const settingsOpen = useRef(false);
    settingsOpen.current = showSettings;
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

    // Tells the topology page that saved settings changed what it shows
    const [configVersion, setConfigVersion] = useState(0);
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
        fetch(`${API_BASE}/auth/me`, {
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

        fetch(`${API_BASE}/meters`, { headers })
            .then(handleFetchError)
            .then(data => { if (data) setMeters(data); })
            .catch(err => console.error("Błąd podczas pobierania liczników", err));

        fetch(`${API_BASE}/groups`, { headers })
            .then(handleFetchError)
            .then(data => { if (data) setGroups(data); })
            .catch(err => console.error("Błąd podczas pobierania grup", err));

        fetch(`${API_BASE}/settings`, { headers })
            .then(handleFetchError)
            .then(data => {
                if (data) {
                    setCurrentRate(data.energy_price_kwh);
                    if (settingsOpen.current) return; // do not overwrite what is being typed
                    setNewRate(data.energy_price_kwh.toString());
                    setThdThreshold((data.thd_alarm_threshold_pct ?? 8.0).toString());
                    setCorrWindowSec((data.energy_guard_correlation_window_sec ?? 120).toString());
                    setSitePower(data.site_contracted_power_kw?.toString() ?? '');
                    setSiteMeters(new Set(data.site_meter_ids ?? []));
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

            const response = await fetch(`${API_BASE}/auth/login`, {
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

            const response = await apiFetch(`${API_BASE}/settings`, {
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

    const saveSiteConnection = async () => {
        try {
            const power = sitePower.trim() === '' ? null : Number(sitePower);
            if (power !== null && !(power > 0)) throw new Error("Nieprawidłowa moc umowna przyłącza");

            const response = await apiFetch(`${API_BASE}/settings`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ site_contracted_power_kw: power, site_meter_ids: [...siteMeters] })
            });

            if (!response.ok) throw new Error("Nie udało się zapisać przyłącza");
            alert("Przyłącze zapisane!");
        } catch (err: any) {
            alert(err.message);
        }
    };

    const toggleSiteMeter = (id: number) => {
        const next = new Set(siteMeters);
        if (!next.delete(id)) next.add(id);
        setSiteMeters(next);
    };

    const saveEnergyGuardSettings = async () => {
        try {
            const threshold = parseFloat(thdThreshold);
            const window = parseInt(corrWindowSec);
            if (isNaN(threshold) || threshold <= 0 || threshold > 100) throw new Error("Nieprawidłowy próg THD_U (0–100)");
            if (isNaN(window) || window < 10 || window > 3600) throw new Error("Nieprawidłowe okno korelacji (10–3600 s)");

            const response = await apiFetch(`${API_BASE}/settings`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ thd_alarm_threshold_pct: threshold, energy_guard_correlation_window_sec: window })
            });
            if (!response.ok) throw new Error("Nie udało się zapisać");
            setConfigVersion(v => v + 1);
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
            const response = await apiFetch(`${API_BASE}/meters/test`, {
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
            const url = editingMeterId ? `${API_BASE}/meters/${editingMeterId}` : `${API_BASE}/meters`;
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
                    ...(editingMeterId ? {} : { is_active: true }), // editing must not switch a meter back on
                    parent_meter_id: newMeterParentId !== '' ? newMeterParentId : null,
                })
            });
            if (!response.ok) throw new Error("Nie udało się zapisać licznika");
            setConfigVersion(v => v + 1);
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
        if (!confirm("Czy na pewno chcesz usunąć ten licznik? Jego dane historyczne (pomiary i odczyty mocy) zostaną trwale usunięte.")) return;
        try {
            const res = await apiFetch(`${API_BASE}/meters/${id}`, { method: 'DELETE' });
            if (!res.ok && res.status !== 204) throw new Error("Nie udało się usunąć licznika");
            setConfigVersion(v => v + 1);
            fetchInitialData();
        } catch (err: any) { alert(err.message); }
    };

    const createGroup = async () => {
        if (!newGroupName || newGroupMeters.size === 0) return alert("Wypełnij wszystkie pola i wybierz liczniki.");
        try {
            const res = await apiFetch(`${API_BASE}/groups`, {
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
            const res = await apiFetch(`${API_BASE}/groups/${id}`, { method: 'DELETE' });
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

    const inputCls = 'w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-2.5 text-sm font-medium text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-400 transition-all';
    const labelCls = 'block text-[10px] font-black uppercase tracking-widest text-slate-400 mb-2';
    const btnPrimary = 'w-full bg-slate-900 text-white font-black text-[11px] uppercase tracking-widest px-6 py-3 rounded-xl hover:bg-slate-700 transition-all active:scale-95 disabled:opacity-40';

    if (!token) {
        return (
            <div className="min-h-screen bg-slate-50 flex items-center justify-center p-4">
                <div className="bg-white rounded-[2.5rem] p-10 shadow-sm border border-slate-100 w-full max-w-sm animate-in fade-in slide-in-from-bottom-2 duration-500">
                    <div className="flex items-center gap-3 mb-8">
                        <div className="w-10 h-10 bg-slate-900 rounded-2xl flex items-center justify-center">
                            <Zap size={18} className="text-white" strokeWidth={2.5} />
                        </div>
                        <div>
                            <p className="text-[9px] font-black uppercase tracking-widest text-slate-400">System</p>
                            <h1 className="text-xl font-black tracking-tighter uppercase text-slate-900 leading-none">EnergyGuard</h1>
                        </div>
                    </div>
                    <form onSubmit={handleLogin} className="space-y-4">
                        <div>
                            <label className={labelCls}>Użytkownik</label>
                            <input type="text" className={inputCls} value={loginUsername} onChange={e => setLoginUsername(e.target.value)} required />
                        </div>
                        <div>
                            <label className={labelCls}>Hasło</label>
                            <input type="password" className={inputCls} value={loginPassword} onChange={e => setLoginPassword(e.target.value)} required />
                        </div>
                        {error && (
                            <div className="bg-rose-50 border border-rose-100 text-rose-600 text-[11px] font-black uppercase tracking-widest rounded-xl px-4 py-3">
                                {error}
                            </div>
                        )}
                        <button type="submit" className={btnPrimary} disabled={isLoggingIn}>
                            {isLoggingIn ? 'Logowanie...' : 'Zaloguj się'}
                        </button>
                    </form>
                </div>
            </div>
        );
    }

    const navTabs = [
        { to: '/', label: 'Panel Główny', icon: LayoutDashboard },
        { to: '/power-guard', label: 'Strażnik', icon: Gauge },
        { to: '/export', label: 'Raporty', icon: BarChart2 },
        { to: '/billing', label: 'Rozliczenia', icon: Receipt },
        { to: '/standstill', label: 'Postoje', icon: Moon },
        { to: '/startup', label: 'Rozruch', icon: Power },
        { to: '/logs', label: 'Dziennik', icon: ScrollText },
        { to: '/topology', label: 'Topografia', icon: GitFork },
    ];

    return (
        <div className="min-h-screen bg-white flex flex-col">
            {/* Navbar */}
            <header className="sticky top-0 z-50 bg-white/80 backdrop-blur-md border-b border-slate-100">
                <div className="max-w-[1800px] mx-auto px-8 flex items-center gap-2 h-14">
                    <Link to="/" className="flex items-center gap-2 mr-4">
                        <div className="w-7 h-7 bg-slate-900 rounded-lg flex items-center justify-center">
                            <Zap size={13} className="text-white" strokeWidth={2.5} />
                        </div>
                        <span className="text-sm font-black tracking-tighter uppercase text-slate-900 hidden sm:block">EnergyGuard</span>
                    </Link>

                    <div className="w-px h-5 bg-slate-100 mx-2" />

                    <nav className="flex items-center gap-1 min-w-0 overflow-x-auto">
                        {navTabs.map(({ to, label, icon: Icon }) => {
                            const active = location.pathname === to;
                            return (
                                <Link
                                    key={to}
                                    to={to}
                                    className={`flex items-center gap-1.5 px-2 min-[1800px]:px-2.5 py-1.5 rounded-lg text-xs font-black uppercase tracking-wide min-[1800px]:tracking-widest whitespace-nowrap transition-all ${
                                        active
                                            ? 'bg-slate-50 text-blue-600'
                                            : 'text-slate-400 hover:text-slate-600 hover:bg-slate-50/50'
                                    }`}
                                >
                                    <Icon size={14} />
                                    {label}
                                </Link>
                            );
                        })}
                    </nav>

                    <div className="ml-auto flex items-center gap-2">
                        {user && (
                            <>
                                <div className="hidden min-[1500px]:block text-right whitespace-nowrap">
                                    <p className="text-[10px] font-black uppercase tracking-widest text-slate-900 leading-none">{user.full_name}</p>
                                    <p className="text-[9px] font-black uppercase tracking-widest text-slate-300 mt-0.5">{user.role === 'admin' ? 'Administrator' : 'Obserwator'}</p>
                                </div>
                                <div className="hidden min-[1500px]:block w-px h-5 bg-slate-100 mx-1" />
                            </>
                        )}
                        <button
                            onClick={handleShowDashboard}
                            title="Dashboard" aria-label="Dashboard"
                            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-[10px] font-black uppercase tracking-widest text-slate-400 hover:text-blue-600 hover:bg-blue-50 transition-all"
                        >
                            <LayoutDashboard size={12} />
                            <span className="hidden min-[1800px]:inline">Dashboard</span>
                        </button>
                        <button
                            onClick={() => setShowSettings(true)}
                            title="Ustawienia" aria-label="Ustawienia"
                            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-[10px] font-black uppercase tracking-widest text-slate-400 hover:text-slate-600 hover:bg-slate-50 transition-all"
                        >
                            <Settings size={12} />
                            <span className="hidden min-[1800px]:inline">Ustawienia</span>
                        </button>
                        <button
                            onClick={handleLogout}
                            title="Wyloguj" aria-label="Wyloguj"
                            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-[10px] font-black uppercase tracking-widest text-rose-400 hover:text-rose-600 hover:bg-rose-50 transition-all"
                        >
                            <LogOut size={12} />
                            <span className="hidden min-[1800px]:inline">Wyloguj</span>
                        </button>
                    </div>
                </div>
            </header>

            {/* Content */}
            <main className="flex-1 overflow-hidden flex flex-col">
                <Routes>
                    <Route path="/topology" element={<TopologyPage token={token!} currentRate={currentRate} configVersion={configVersion} onUnauthorized={handleLogout} />} />
                    <Route path="/*" element={
                        <div className="flex-1 overflow-y-auto h-full">
                            <div className="max-w-[1800px] mx-auto px-8 py-8">
                                <Routes>
                                    <Route path="/" element={<Dashboard key={dashboardKey} token={token!} meters={meters} groups={groups} currentRate={currentRate} thdThreshold={parseFloat(thdThreshold)} onUnauthorized={handleLogout} />} />
                                    <Route path="/power-guard" element={<PowerGuardPage token={token!} meters={meters} onUnauthorized={handleLogout} />} />
                                    <Route path="/export" element={<ExportPage token={token!} meters={meters} groups={groups} currentRate={currentRate} onUnauthorized={handleLogout} />} />
                                    <Route path="/billing" element={<BillingPage token={token!} onUnauthorized={handleLogout} />} />
                                    <Route path="/standstill" element={<StandstillPage token={token!} isAdmin={user?.role === 'admin'} onUnauthorized={handleLogout} />} />
                                    <Route path="/startup" element={<StartupPage token={token!} onUnauthorized={handleLogout} />} />
                                    <Route path="/logs" element={<LogsPage token={token!} onUnauthorized={handleLogout} />} />
                                </Routes>
                            </div>
                        </div>
                    } />
                </Routes>
            </main>

            {/* Settings Modal */}
            {showSettings && (
                <div className="fixed inset-0 z-[1050] flex items-center justify-center p-4 bg-slate-900/40 backdrop-blur-sm animate-in fade-in duration-200">
                    <div className="bg-white rounded-[2.5rem] shadow-xl border border-slate-100 w-full max-w-3xl max-h-[90vh] flex flex-col animate-in fade-in slide-in-from-bottom-2 duration-300">
                        {/* Modal header */}
                        <div className="flex items-center justify-between px-8 pt-8 pb-6 border-b border-slate-100">
                            <h2 className="text-2xl font-black tracking-tighter uppercase text-slate-900">Ustawienia</h2>
                            <button onClick={() => setShowSettings(false)} className="w-8 h-8 rounded-full bg-slate-50 hover:bg-slate-100 flex items-center justify-center transition-all">
                                <X size={14} className="text-slate-500" />
                            </button>
                        </div>

                        {/* Tabs */}
                        <div className="flex gap-1 px-8 py-3 border-b border-slate-50">
                            {(['general', 'meters', 'groups', 'energy_guard'] as const).map(tab => {
                                const labels = { general: 'Ogólne', meters: 'Liczniki', groups: 'Grupy', energy_guard: 'EnergyGuard' };
                                return (
                                    <button
                                        key={tab}
                                        onClick={() => setSettingsTab(tab)}
                                        className={`px-4 py-2 rounded-lg text-[10px] font-black uppercase tracking-widest transition-all ${
                                            settingsTab === tab ? 'bg-slate-50 text-blue-600' : 'text-slate-400 hover:text-slate-600 hover:bg-slate-50/50'
                                        }`}
                                    >
                                        {labels[tab]}
                                    </button>
                                );
                            })}
                        </div>

                        {/* Tab body */}
                        <div className="flex-1 overflow-y-auto px-8 py-6 space-y-6">
                            {settingsTab === 'general' && (
                                <div className="space-y-4">
                                    <div>
                                        <label className={labelCls}>Cena Energii (PLN/kWh)</label>
                                        <input type="number" step="0.01" className={inputCls} value={newRate} onChange={e => setNewRate(e.target.value)} />
                                    </div>
                                    <button className={btnPrimary} onClick={saveGeneralSettings}>Zapisz Stawkę</button>

                                    <div className="border-t border-slate-100 pt-6 space-y-4">
                                        <p className="text-[10px] font-black uppercase tracking-widest text-slate-400">Przyłącze zakładu</p>
                                        <div>
                                            <label className={labelCls} htmlFor="site-power">Moc umowna przyłącza (kW)</label>
                                            <input id="site-power" type="number" min="0" className={inputCls} placeholder="z umowy z dystrybutorem" value={sitePower} onChange={e => setSitePower(e.target.value)} />
                                        </div>
                                        <div>
                                            <label className={labelCls}>Liczniki, które razem mierzą cały zakład</label>
                                            <div className="bg-slate-50 rounded-xl border border-slate-200 p-3 max-h-40 overflow-y-auto space-y-2">
                                                {meters.map(m => (
                                                    <label key={m.id} className="flex items-center gap-3 cursor-pointer">
                                                        <input type="checkbox" checked={siteMeters.has(m.id)} onChange={() => toggleSiteMeter(m.id)} className="rounded" />
                                                        <span className="text-[11px] font-black text-slate-700 uppercase tracking-widest">{m.name}{m.location ? ` (${m.location})` : ''}</span>
                                                    </label>
                                                ))}
                                            </div>
                                            <p className="text-xs text-slate-500 mt-2">Bez wyboru liczą się wszystkie liczniki, które nie mają licznika nadrzędnego.</p>
                                        </div>
                                        <button className={btnPrimary} onClick={saveSiteConnection}>Zapisz przyłącze</button>
                                    </div>
                                </div>
                            )}

                            {settingsTab === 'meters' && (
                                <div className="space-y-6">
                                    <p className="text-[10px] font-black uppercase tracking-widest text-slate-400">Skonfigurowane liczniki</p>
                                    <div className="overflow-auto max-h-64 rounded-2xl border border-slate-100">
                                        <table className="w-full text-[11px]">
                                            <thead>
                                                <tr className="border-b border-slate-100 bg-slate-50/50">
                                                    <th className="text-left text-[9px] font-black uppercase tracking-widest text-slate-400 px-4 py-3 w-10">St.</th>
                                                    <th className="text-left text-[9px] font-black uppercase tracking-widest text-slate-400 px-4 py-3">Nazwa</th>
                                                    <th className="text-left text-[9px] font-black uppercase tracking-widest text-slate-400 px-4 py-3">IP</th>
                                                    <th className="text-left text-[9px] font-black uppercase tracking-widest text-slate-400 px-4 py-3">Lokalizacja</th>
                                                    <th className="text-left text-[9px] font-black uppercase tracking-widest text-slate-400 px-4 py-3">Limit</th>
                                                    <th className="px-4 py-3 w-16" />
                                                </tr>
                                            </thead>
                                            <tbody>
                                                {meters.map(m => {
                                                    let dot = 'bg-slate-300';
                                                    let label = 'Nieznany';
                                                    if (m.last_seen) {
                                                        const diff = (Date.now() - new Date(m.last_seen).getTime()) / 60000;
                                                        if (diff < 2) { dot = 'bg-emerald-500 animate-pulse'; label = 'Online'; }
                                                        else if (diff < 15) { dot = 'bg-amber-400'; label = 'Stale'; }
                                                        else { dot = 'bg-rose-500'; label = 'Offline'; }
                                                    }
                                                    if (m.last_error) { dot = 'bg-rose-500'; label = `Błąd`; }
                                                    return (
                                                        <tr key={m.id} className={`border-b border-slate-50 hover:bg-slate-50/50 transition-colors ${editingMeterId === m.id ? 'bg-blue-50/30' : ''}`}>
                                                            <td className="px-4 py-3">
                                                                <div className="w-5 h-5 rounded-full bg-slate-50 border border-slate-100 flex items-center justify-center" title={label}>
                                                                    <span className={`w-2 h-2 rounded-full ${dot}`} />
                                                                </div>
                                                            </td>
                                                            <td className="px-4 py-3 font-black text-slate-900">{m.name}</td>
                                                            <td className="px-4 py-3 font-mono text-slate-500">{m.ip_address}</td>
                                                            <td className="px-4 py-3 text-slate-500">{m.location}</td>
                                                            <td className="px-4 py-3 font-black text-slate-900">{m.contracted_power_kw} kW</td>
                                                            <td className="px-4 py-3">
                                                                <div className="flex gap-1">
                                                                    <button onClick={() => startEdit(m)} className="p-1.5 rounded-lg hover:bg-blue-50 text-slate-400 hover:text-blue-600 transition-all"><Pencil size={12} /></button>
                                                                    <button onClick={() => deleteMeter(m.id)} className="p-1.5 rounded-lg hover:bg-rose-50 text-slate-400 hover:text-rose-600 transition-all"><Trash2 size={12} /></button>
                                                                </div>
                                                            </td>
                                                        </tr>
                                                    );
                                                })}
                                            </tbody>
                                        </table>
                                    </div>

                                    <div className={`rounded-2xl border p-6 space-y-4 ${editingMeterId ? 'border-blue-200 bg-blue-50/20' : 'border-slate-100 bg-slate-50/30'}`}>
                                        <div className="flex items-center justify-between">
                                            <p className="text-[10px] font-black uppercase tracking-widest text-slate-400">{editingMeterId ? 'Edytuj licznik' : 'Dodaj nowy licznik'}</p>
                                            {editingMeterId && <button onClick={cancelEdit} className="text-[10px] font-black uppercase tracking-widest text-slate-400 hover:text-slate-600 transition-colors">Anuluj</button>}
                                        </div>
                                        <div className="grid grid-cols-2 gap-3">
                                            <div><label className={labelCls}>Nazwa</label><input type="text" className={inputCls} placeholder="np. Hala A" value={newMeterName} onChange={e => setNewMeterName(e.target.value)} /></div>
                                            <div><label className={labelCls}>Adres IP</label><input type="text" className={inputCls} placeholder="192.168.1.100" value={newMeterIP} onChange={e => setNewMeterIP(e.target.value)} /></div>
                                            <div><label className={labelCls}>Lokalizacja</label><input type="text" className={inputCls} placeholder="Opcjonalnie" value={newMeterLoc} onChange={e => setNewMeterLoc(e.target.value)} /></div>
                                            <div><label className={labelCls}>Moc Umowna (kW)</label><input type="number" className={inputCls} placeholder="100" value={newMeterLimit} onChange={e => setNewMeterLimit(e.target.value)} /></div>
                                            <div><label className={labelCls}>Unit ID</label><input type="number" className={inputCls} value={newMeterUnitId} onChange={e => setNewMeterUnitId(e.target.value)} /></div>
                                            <div><label className={labelCls}>Port</label><input type="number" className={inputCls} value={newMeterPort} onChange={e => setNewMeterPort(e.target.value)} /></div>
                                            {user?.role === 'admin' && (
                                                <div className="col-span-2">
                                                    <label className={labelCls}>Licznik nadrzędny</label>
                                                    <select className={inputCls} value={newMeterParentId} onChange={e => setNewMeterParentId(e.target.value === '' ? '' : parseInt(e.target.value))}>
                                                        <option value="">Brak (korzeń / transformator)</option>
                                                        {meters.filter(m => m.id !== editingMeterId).map(m => (
                                                            <option key={m.id} value={m.id}>{m.name}{m.location ? ` (${m.location})` : ''}</option>
                                                        ))}
                                                    </select>
                                                </div>
                                            )}
                                        </div>
                                        <div className="flex gap-3 pt-2">
                                            <button onClick={testConnection} disabled={isTesting} className="flex-1 flex items-center justify-center gap-2 border border-slate-200 bg-white text-slate-600 font-black text-[11px] uppercase tracking-widest px-6 py-3 rounded-xl hover:bg-slate-50 transition-all active:scale-95 disabled:opacity-40">
                                                <Radio size={12} />
                                                {isTesting ? 'Testowanie...' : 'Testuj połączenie'}
                                            </button>
                                            <button onClick={addMeter} className="flex-1 flex items-center justify-center gap-2 bg-slate-900 text-white font-black text-[11px] uppercase tracking-widest px-6 py-3 rounded-xl hover:bg-slate-700 transition-all active:scale-95">
                                                <Plus size={12} />
                                                {editingMeterId ? 'Zapisz zmiany' : 'Dodaj licznik'}
                                            </button>
                                        </div>
                                        {testResult && (
                                            <div className={`text-[11px] font-black uppercase tracking-widest rounded-xl px-4 py-3 ${testResult.status === 'success' ? 'bg-emerald-50 text-emerald-600 border border-emerald-100' : 'bg-rose-50 text-rose-600 border border-rose-100'}`}>
                                                {testResult.message}
                                            </div>
                                        )}
                                    </div>
                                </div>
                            )}

                            {settingsTab === 'groups' && (
                                <div className="space-y-6">
                                    <div className="space-y-3">
                                        <p className="text-[10px] font-black uppercase tracking-widest text-slate-400">Nowa Grupa</p>
                                        <div><label className={labelCls}>Nazwa grupy</label><input type="text" className={inputCls} placeholder="np. Linie Produkcyjne" value={newGroupName} onChange={e => setNewGroupName(e.target.value)} /></div>
                                        <div>
                                            <label className={labelCls}>Wybierz liczniki</label>
                                            <div className="bg-slate-50 rounded-xl border border-slate-200 p-3 max-h-40 overflow-y-auto space-y-2">
                                                {meters.map(m => (
                                                    <label key={m.id} className="flex items-center gap-3 cursor-pointer">
                                                        <input type="checkbox" checked={newGroupMeters.has(m.id)} onChange={() => toggleMeterInGroup(m.id)} className="rounded" />
                                                        <span className="text-[11px] font-black text-slate-700 uppercase tracking-widest">{m.name}{m.location ? ` (${m.location})` : ''}</span>
                                                    </label>
                                                ))}
                                            </div>
                                        </div>
                                        <button className={btnPrimary} onClick={createGroup}>Utwórz Grupę</button>
                                    </div>
                                    <div className="border-t border-slate-100 pt-6 space-y-3">
                                        <p className="text-[10px] font-black uppercase tracking-widest text-slate-400">Istniejące grupy</p>
                                        {groups.map(g => (
                                            <div key={g.id} className="flex items-center justify-between bg-slate-50/50 rounded-2xl px-5 py-4 border border-slate-100">
                                                <div>
                                                    <p className="text-sm font-black text-slate-900 uppercase tracking-tight">{g.name}</p>
                                                    <p className="text-[10px] font-black uppercase tracking-widest text-slate-400">{g.meter_ids.length} liczniki</p>
                                                </div>
                                                <button onClick={() => deleteGroup(g.id)} className="p-2 rounded-xl hover:bg-rose-50 text-slate-400 hover:text-rose-600 transition-all"><Trash2 size={14} /></button>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}

                            {settingsTab === 'energy_guard' && (
                                <div className="space-y-4">
                                    <div>
                                        <label className={labelCls}>Próg alarmu THD_U (%)</label>
                                        <input type="number" step="0.1" min="0.1" max="100" className={inputCls} value={thdThreshold} onChange={e => setThdThreshold(e.target.value)} />
                                        <p className="text-[10px] font-black uppercase tracking-widest text-slate-300 mt-2">Alarm gdy THD napięcia przekroczy ten próg. Domyślnie: 8%</p>
                                    </div>
                                    <div>
                                        <label className={labelCls}>Okno korelacji (sekundy)</label>
                                        <input type="number" step="10" min="10" max="3600" className={inputCls} value={corrWindowSec} onChange={e => setCorrWindowSec(e.target.value)} />
                                        <p className="text-[10px] font-black uppercase tracking-widest text-slate-300 mt-2">Okres analizy ΔI_h vs ΔP. Domyślnie: 120s</p>
                                    </div>
                                    <button className={btnPrimary} onClick={saveEnergyGuardSettings}>Zapisz EnergyGuard</button>
                                    {egSaveMsg && <p className="text-[11px] font-black uppercase tracking-widest text-emerald-600 text-center">{egSaveMsg}</p>}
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