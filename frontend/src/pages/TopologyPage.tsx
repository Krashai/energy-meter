import React, { useState, useEffect, useCallback, useMemo, startTransition } from 'react';
import { API_BASE } from '../config';
import ReactFlow, {
    Background,
    Controls,
    MiniMap,
    useNodesState,
    useEdgesState,
    Node,
    Edge,
    NodeMouseHandler,
} from 'reactflow';
import 'reactflow/dist/style.css';
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';

import MeterNode, { MeterNodeData } from './topology/MeterNode';
import HarmonicPanel from './topology/HarmonicPanel';
import { layoutTree } from './topology/layout';
import { useTopologyLive, LiveEvent } from './topology/useTopologyLive';

interface TopologyMeter {
    id: number;
    name: string;
    location?: string | null;
    contracted_power_kw: number;
    parent_meter_id?: number | null;
}

interface PowerHistoryPoint {
    t: string;
    kw: number;
}

interface TopologyPageProps {
    token: string;
    currentRate: number;
    configVersion: number; // changes when meters or EnergyGuard settings are saved
    onUnauthorized: () => void;
}

const nodeTypes = { meterNode: MeterNode };
const EMPTY_SET = new Set<string>();

function buildGraph(meters: TopologyMeter[]): { nodes: Node<MeterNodeData>[]; edges: Edge[] } {
    const nodes: Node<MeterNodeData>[] = meters.map((m) => ({
        id: String(m.id),
        type: 'meterNode',
        position: { x: 0, y: 0 },
        data: {
            name: m.name,
            location: m.location,
            contracted_power_kw: m.contracted_power_kw,
        },
    }));

    const edges: Edge[] = meters
        .filter((m) => m.parent_meter_id != null)
        .map((m) => ({
            id: `e${m.parent_meter_id}-${m.id}`,
            source: String(m.parent_meter_id),
            target: String(m.id),
            animated: false,
            style: { stroke: '#adb5bd', strokeWidth: 2 },
        }));

    return { nodes, edges };
}

function getSubtreeIds(meterId: string, edges: Edge[]): Set<string> {
    const result = new Set<string>([meterId]);
    const queue = [meterId];
    while (queue.length > 0) {
        const current = queue.pop()!;
        edges
            .filter((e) => e.source === current)
            .forEach((e) => {
                if (!result.has(e.target)) {
                    result.add(e.target);
                    queue.push(e.target);
                }
            });
    }
    return result;
}

function getAncestorIds(meterId: string, edges: Edge[]): Set<string> {
    const result = new Set<string>();
    let current = meterId;
    while (true) {
        const parentEdge = edges.find((e) => e.target === current);
        if (!parentEdge) break;
        result.add(parentEdge.source);
        current = parentEdge.source;
    }
    return result;
}

const TopologyPage: React.FC<TopologyPageProps> = ({ token, currentRate, configVersion, onUnauthorized }) => {
    const [meters, setMeters] = useState<TopologyMeter[]>([]);
    const [unassignedCount, setUnassignedCount] = useState(0);
    const [loadError, setLoadError] = useState<string | null>(null);
    const [nodes, setNodes, onNodesChange] = useNodesState<MeterNodeData>([]);
    const [edges, setEdges, onEdgesChange] = useEdgesState([]);
    const [selectedMeterId, setSelectedMeterId] = useState<string | null>(null);
    const [powerHistory, setPowerHistory] = useState<PowerHistoryPoint[]>([]);
    const [historyLoading, setHistoryLoading] = useState(false);
    const [relativeToParent, setRelativeToParent] = useState(false);
    const [thdThreshold, setThdThreshold] = useState<number>(8.0);

    const { liveData, connectionLost } = useTopologyLive(token, onUnauthorized);

    const panelMeter = useMemo(
        () => meters.find((m) => String(m.id) === selectedMeterId) ?? null,
        [meters, selectedMeterId]
    );

    // For each meter, precompute its root ancestor id (the meter with no parent at the top of its chain)
    const rootAncestorMap = useMemo<Map<number, number>>(() => {
        const parentMap = new Map(meters.map((m) => [m.id, m.parent_meter_id ?? null]));
        const result = new Map<number, number>();
        for (const m of meters) {
            let current = m.id;
            const visited = new Set<number>();
            while (parentMap.get(current) != null && !visited.has(current)) {
                visited.add(current);
                current = parentMap.get(current)!;
            }
            result.set(m.id, current);
        }
        return result;
    }, [meters]);

    // Load EnergyGuard threshold from settings
    useEffect(() => {
        fetch(`${API_BASE}/settings`, { headers: { Authorization: `Bearer ${token}` } })
            .then((r) => {
                if (r.status === 401) { onUnauthorized(); return null; }
                return r.json();
            })
            .then((d) => { if (d?.thd_alarm_threshold_pct) setThdThreshold(d.thd_alarm_threshold_pct); })
            .catch(() => {});
    }, [token, configVersion, onUnauthorized]);

    // Load tree structure
    useEffect(() => {
        let cancelled = false;
        const headers = { Authorization: `Bearer ${token}` };

        Promise.all([
            fetch(`${API_BASE}/topology/tree`, { headers }),
            fetch(`${API_BASE}/topology/unassigned`, { headers }),
        ]).then(async ([treeRes, unassignedRes]) => {
            if (treeRes.status === 401 || unassignedRes.status === 401) {
                onUnauthorized();
                return;
            }
            if (!treeRes.ok) throw new Error('Nie udało się załadować topologii');
            const treeData: TopologyMeter[] = await treeRes.json();
            const unassigned = await unassignedRes.json();
            if (cancelled) return;

            setLoadError(null);
            setMeters(treeData);
            setSelectedMeterId((selected) => (treeData.some((m) => String(m.id) === selected) ? selected : null));
            setUnassignedCount(unassigned.unassigned_count ?? 0);

            const { nodes: rawNodes, edges: rawEdges } = buildGraph(treeData);
            const laidOut = layoutTree(rawNodes, rawEdges);
            // Keep what the diagram already knows about a meter, such as its measured size
            setNodes((prev) => {
                const known = new Map(prev.map((n) => [n.id, n]));
                return laidOut.map((n) => ({ ...known.get(n.id), ...n }));
            });
            setEdges(rawEdges);
        }).catch((e) => { if (!cancelled) setLoadError(e.message); });
        return () => { cancelled = true; };
    }, [token, configVersion, onUnauthorized]);

    // Merge live data into node data, computing display_pct based on current mode
    useEffect(() => {
        const parentMap = new Map(meters.map((m) => [m.id, m.parent_meter_id ?? null]));

        startTransition(() => setNodes((prev) =>
            prev.map((n) => {
                const event: LiveEvent | undefined = liveData.get(Number(n.id));
                if (!event) {
                    return {
                        ...n,
                        data: {
                            ...n.data,
                            power_kw: undefined,
                            current_hour_kwh: undefined,
                            current_hour_pct: undefined,
                            display_pct: undefined,
                            harmonic_alarmed: false,
                            is_culprit: false,
                            harmonic_current_a: null,
                        },
                    };
                }

                const parentId = parentMap.get(Number(n.id)) ?? null;
                let displayPct: number | undefined;

                if (parentId != null) {
                    if (relativeToParent) {
                        const parentEvent = liveData.get(parentId);
                        if (parentEvent && parentEvent.power_kw > 0) {
                            displayPct = (event.power_kw / parentEvent.power_kw) * 100;
                        }
                    } else {
                        const rootId = rootAncestorMap.get(Number(n.id));
                        if (rootId != null) {
                            const rootEvent = liveData.get(rootId);
                            if (rootEvent && rootEvent.power_kw > 0) {
                                displayPct = (event.power_kw / rootEvent.power_kw) * 100;
                            }
                        }
                    }
                }

                return {
                    ...n,
                    data: {
                        ...n.data,
                        power_kw: event.power_kw,
                        current_hour_kwh: event.current_hour_kwh,
                        current_hour_pct: event.current_hour_pct,
                        display_pct: displayPct,
                        harmonic_alarmed: event.harmonic_alarmed,
                        is_culprit: event.is_culprit,
                        harmonic_current_a: event.harmonic_current_a,
                    },
                };
            })
        ));
    }, [liveData, setNodes, meters, relativeToParent, rootAncestorMap]);

    // Highlight branch on selection
    const highlightedIds = useMemo<Set<string>>(() => {
        if (!selectedMeterId) return EMPTY_SET;
        // From the meters, not from the edge state: highlighting restyles that state,
        // which would start this calculation again, endlessly.
        const { edges: links } = buildGraph(meters);
        const subtree = getSubtreeIds(selectedMeterId, links);
        const ancestors = getAncestorIds(selectedMeterId, links);
        return new Set([...subtree, ...ancestors]);
    }, [selectedMeterId, meters]);

    useEffect(() => {
        setNodes((prev) =>
            prev.map((n) => ({
                ...n,
                data: {
                    ...n.data,
                    highlighted: selectedMeterId ? n.id === selectedMeterId : false,
                    dimmed: selectedMeterId ? !highlightedIds.has(n.id) : false,
                },
            }))
        );
        setEdges((prev) =>
            prev.map((e) => ({
                ...e,
                style: {
                    stroke:
                        !selectedMeterId || (highlightedIds.has(e.source) && highlightedIds.has(e.target))
                            ? '#0d6efd'
                            : '#dee2e6',
                    strokeWidth: 2,
                    opacity: selectedMeterId && !(highlightedIds.has(e.source) && highlightedIds.has(e.target)) ? 0.2 : 1,
                },
            }))
        );
    }, [highlightedIds, selectedMeterId, setNodes, setEdges]);

    // Load the chart of the selected meter. Selecting another one cancels the request, so
    // that a late answer cannot show the chart of the previous meter.
    const panelMeterId = panelMeter?.id;
    useEffect(() => {
        if (panelMeterId === undefined) return;
        const ctrl = new AbortController();

        const load = async () => {
            const now = new Date();
            const from = new Date(now.getTime() - 60 * 60 * 1000);
            const res = await fetch(
                `${API_BASE}/reports/generate`,
                {
                    method: 'POST',
                    signal: ctrl.signal,
                    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
                    body: JSON.stringify({
                        meter_ids: [panelMeterId],
                        date_from: from.toISOString(),
                        date_to: now.toISOString(),
                        granularity: '15m',
                        rate_pln_per_kwh: currentRate,
                    }),
                }
            );
            if (res.status === 401) { onUnauthorized(); return; }
            if (!res.ok) return;
            const data = await res.json();
            if (ctrl.signal.aborted) return;
            setPowerHistory(
                (data.data ?? []).map((d: { time: string; avg_power_kw: number }) => ({
                    t: new Date(d.time).toLocaleTimeString('pl-PL', { hour: '2-digit', minute: '2-digit' }),
                    kw: d.avg_power_kw,
                }))
            );
        };

        setHistoryLoading(true);
        setPowerHistory([]);
        load()
            .catch(() => {}) // the panel then says that there is no data
            .finally(() => { if (!ctrl.signal.aborted) setHistoryLoading(false); });
        return () => ctrl.abort();
    }, [panelMeterId, token, currentRate, onUnauthorized]);

    const onNodeClick: NodeMouseHandler = useCallback((_evt, node) => {
        setSelectedMeterId((selected) => (node.id === selected ? null : node.id));
    }, []);

    const onPaneClick = useCallback(() => {
        setSelectedMeterId(null);
    }, []);

    const liveForPanel: LiveEvent | undefined = panelMeter ? liveData.get(panelMeter.id) : undefined;

    const alarmedRoots = useMemo(
        () => meters.filter((m) => m.parent_meter_id == null && liveData.get(m.id)?.harmonic_alarmed),
        [meters, liveData]
    );

    const topologyMeterIds = useMemo(() => {
        const parentIds = new Set(meters.filter((m) => m.parent_meter_id != null).map((m) => m.parent_meter_id!));
        return new Set(meters.filter((m) => m.parent_meter_id != null || parentIds.has(m.id)).map((m) => m.id));
    }, [meters]);

    const hasTopology = topologyMeterIds.size > 0;

    return (
        <div className="flex" style={{ height: 'calc(100vh - 56px)' }}>
            {/* Main graph area */}
            <div className="flex-1 relative">
                {unassignedCount > 0 && (
                    <div className="absolute top-3 left-3 z-10 bg-amber-50 border border-amber-200 rounded-xl px-3 py-1.5 text-[11px] font-black uppercase tracking-widest text-amber-600">
                        {unassignedCount} {unassignedCount === 1 ? 'licznik bez' : 'liczników bez'} przypisanej hierarchii
                    </div>
                )}

                {alarmedRoots.length > 0 && (
                    <div
                        className="absolute z-10 left-3 bg-rose-50 border border-rose-200 rounded-xl px-3 py-1.5 text-[11px] font-black uppercase tracking-widest text-rose-600 cursor-pointer hover:bg-rose-100 transition-colors"
                        style={{ top: unassignedCount > 0 ? 52 : 12 }}
                        onClick={() => setSelectedMeterId(String(alarmedRoots[0].id))}
                    >
                        ⚡ EnergyGuard: zakłócenia — {alarmedRoots.map((m) => m.name).join(', ')}
                    </div>
                )}

                <div className="absolute top-3 right-3 z-10 bg-white border border-slate-100 rounded-xl px-3 py-2 shadow-sm">
                    <label className="flex items-center gap-2 cursor-pointer select-none">
                        <input
                            type="checkbox"
                            checked={relativeToParent}
                            onChange={(e) => setRelativeToParent(e.target.checked)}
                            className="rounded"
                        />
                        <span className="text-[10px] font-black uppercase tracking-widest text-slate-500">% względem rodzica</span>
                    </label>
                </div>

                {loadError && (
                    <div className="absolute top-3 left-1/2 -translate-x-1/2 z-10 bg-rose-50 border border-rose-100 rounded-2xl px-5 py-3 text-[11px] font-black uppercase tracking-widest text-rose-600">
                        {loadError}
                    </div>
                )}

                {!loadError && connectionLost && (
                    <div className="absolute top-3 left-1/2 -translate-x-1/2 z-10 bg-rose-50 border border-rose-100 rounded-2xl px-5 py-3 text-[11px] font-black uppercase tracking-widest text-rose-600">
                        Brak danych na żywo. Ponawiam połączenie…
                    </div>
                )}

                {!loadError && !connectionLost && !hasTopology && meters.length > 0 && (
                    <div className="absolute top-3 left-1/2 -translate-x-1/2 z-10 bg-blue-50 border border-blue-100 rounded-2xl px-5 py-3 text-[11px] font-black uppercase tracking-widest text-blue-600">
                        Żaden licznik nie ma przypisanego rodzica. Skonfiguruj hierarchię w ustawieniach.
                    </div>
                )}

                <ReactFlow
                    nodes={nodes}
                    edges={edges}
                    onNodesChange={onNodesChange}
                    onEdgesChange={onEdgesChange}
                    nodeTypes={nodeTypes}
                    onNodeClick={onNodeClick}
                    onPaneClick={onPaneClick}
                    deleteKeyCode={null} // Backspace would take the selected meter off the diagram
                    fitView
                    fitViewOptions={{ padding: 0.2 }}
                    minZoom={0.2}
                    maxZoom={2}
                    proOptions={{ hideAttribution: true }}
                >
                    <Background color="#f1f5f9" gap={20} />
                    <Controls />
                    <MiniMap nodeColor="#3b82f6" maskColor="rgba(0,0,0,0.03)" />
                </ReactFlow>
            </div>

            {/* Side panel */}
            {panelMeter && (
                <div className="w-80 border-l border-slate-100 bg-white overflow-y-auto flex flex-col gap-5 p-6">
                    <div className="flex items-center justify-between">
                        <div>
                            <h6 className="text-sm font-black uppercase tracking-tight text-slate-900 leading-none">{panelMeter.name}</h6>
                            {panelMeter.location && <p className="text-[10px] font-black uppercase tracking-widest text-slate-300 mt-1">{panelMeter.location}</p>}
                        </div>
                        <button
                            onClick={() => setSelectedMeterId(null)}
                            className="w-7 h-7 rounded-full bg-slate-50 hover:bg-slate-100 flex items-center justify-center transition-all text-slate-400 text-xs"
                        >✕</button>
                    </div>

                    {/* Live values */}
                    <div className="bg-slate-50 rounded-2xl p-4 grid grid-cols-2 gap-3 text-center">
                        <div>
                            <p className="text-[9px] font-black uppercase tracking-widest text-slate-400 mb-1">Moc aktualna</p>
                            <p className="text-lg font-black font-mono text-slate-900">{liveForPanel?.power_kw.toFixed(1) ?? '—'}<span className="text-[10px] text-slate-300 font-bold ml-1">kW</span></p>
                        </div>
                        <div>
                            <p className="text-[9px] font-black uppercase tracking-widest text-slate-400 mb-1">Bieżąca godz.</p>
                            <p className="text-lg font-black font-mono text-slate-900">{liveForPanel?.current_hour_kwh.toFixed(2) ?? '—'}<span className="text-[10px] text-slate-300 font-bold ml-1">kWh</span></p>
                        </div>
                    </div>

                    {/* Power history chart */}
                    <div>
                        <p className="text-[9px] font-black uppercase tracking-widest text-slate-400 mb-3">Moc — ostatnia godzina</p>
                        {historyLoading ? (
                            <p className="text-center text-[11px] font-black uppercase tracking-widest text-slate-300 py-4">Ładowanie...</p>
                        ) : powerHistory.length > 0 ? (
                            <ResponsiveContainer width="100%" height={140}>
                                <LineChart data={powerHistory}>
                                    <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                                    <XAxis dataKey="t" tick={{ fontSize: 10, fontWeight: 700, fill: '#94a3b8' }} axisLine={false} tickLine={false} minTickGap={20} />
                                    <YAxis tick={{ fontSize: 10, fontWeight: 700, fill: '#94a3b8' }} axisLine={false} tickLine={false} width={35} unit=" kW" />
                                    <Tooltip formatter={(v: number) => [`${v.toFixed(2)} kW`, 'Moc']} contentStyle={{ borderRadius: '0.75rem', border: '1px solid #f1f5f9', fontSize: 11, fontWeight: 700 }} />
                                    <Line type="monotone" dataKey="kw" stroke="#3b82f6" strokeWidth={2} dot={false} />
                                </LineChart>
                            </ResponsiveContainer>
                        ) : (
                            <p className="text-center text-[11px] font-black uppercase tracking-widest text-slate-300 py-4">Brak danych</p>
                        )}
                    </div>

                    <HarmonicPanel
                        selectedMeter={panelMeter}
                        meters={meters}
                        liveData={liveData}
                        thdThreshold={thdThreshold}
                    />

                    {/* THD values */}
                    {liveForPanel && (
                        <div>
                            <p className="text-[9px] font-black uppercase tracking-widest text-slate-400 mb-3">THD</p>
                            <table className="w-full text-[11px]">
                                <thead>
                                    <tr className="border-b border-slate-50">
                                        <th className="text-left pb-2 text-[9px] font-black uppercase tracking-widest text-slate-300 font-normal"></th>
                                        <th className="text-center pb-2 text-[9px] font-black uppercase tracking-widest text-slate-400">L1</th>
                                        <th className="text-center pb-2 text-[9px] font-black uppercase tracking-widest text-slate-400">L2</th>
                                        <th className="text-center pb-2 text-[9px] font-black uppercase tracking-widest text-slate-400">L3</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    <tr className="border-b border-slate-50">
                                        <td className="py-2 text-[10px] font-black uppercase tracking-widest text-slate-400">THDu %</td>
                                        <td className="text-center py-2 font-black font-mono text-slate-700">{liveForPanel.thd_voltage_l1?.toFixed(1) ?? '—'}</td>
                                        <td className="text-center py-2 font-black font-mono text-slate-700">{liveForPanel.thd_voltage_l2?.toFixed(1) ?? '—'}</td>
                                        <td className="text-center py-2 font-black font-mono text-slate-700">{liveForPanel.thd_voltage_l3?.toFixed(1) ?? '—'}</td>
                                    </tr>
                                    <tr>
                                        <td className="py-2 text-[10px] font-black uppercase tracking-widest text-slate-400">THDi %</td>
                                        <td className="text-center py-2 font-black font-mono text-slate-700">{liveForPanel.thd_current_l1?.toFixed(1) ?? '—'}</td>
                                        <td className="text-center py-2 font-black font-mono text-slate-700">{liveForPanel.thd_current_l2?.toFixed(1) ?? '—'}</td>
                                        <td className="text-center py-2 font-black font-mono text-slate-700">{liveForPanel.thd_current_l3?.toFixed(1) ?? '—'}</td>
                                    </tr>
                                </tbody>
                            </table>
                        </div>
                    )}
                </div>
            )}
        </div>
    );
};

export default TopologyPage;
