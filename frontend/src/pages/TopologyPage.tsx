import React, { useState, useEffect, useCallback, useMemo, startTransition } from 'react';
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

const TopologyPage: React.FC<TopologyPageProps> = ({ token, onUnauthorized }) => {
    const [meters, setMeters] = useState<TopologyMeter[]>([]);
    const [unassignedCount, setUnassignedCount] = useState(0);
    const [loadError, setLoadError] = useState<string | null>(null);
    const [nodes, setNodes, onNodesChange] = useNodesState<MeterNodeData>([]);
    const [edges, setEdges, onEdgesChange] = useEdgesState([]);
    const [selectedMeterId, setSelectedMeterId] = useState<string | null>(null);
    const [panelMeter, setPanelMeter] = useState<TopologyMeter | null>(null);
    const [powerHistory, setPowerHistory] = useState<PowerHistoryPoint[]>([]);
    const [historyLoading, setHistoryLoading] = useState(false);
    const [relativeToParent, setRelativeToParent] = useState(false);
    const [thdThreshold, setThdThreshold] = useState<number>(8.0);

    const liveData = useTopologyLive(token, onUnauthorized);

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
        fetch('/settings', { headers: { Authorization: `Bearer ${token}` } })
            .then((r) => {
                if (r.status === 401) { onUnauthorized(); return null; }
                return r.json();
            })
            .then((d) => { if (d?.thd_alarm_threshold_pct) setThdThreshold(d.thd_alarm_threshold_pct); })
            .catch(() => {});
    }, [token, onUnauthorized]);

    // Load tree structure once on mount
    useEffect(() => {
        const headers = { Authorization: `Bearer ${token}` };

        Promise.all([
            fetch('/topology/tree', { headers }),
            fetch('/topology/unassigned', { headers }),
        ]).then(async ([treeRes, unassignedRes]) => {
            if (treeRes.status === 401 || unassignedRes.status === 401) {
                onUnauthorized();
                return;
            }
            if (!treeRes.ok) throw new Error('Nie udało się załadować topologii');
            const treeData: TopologyMeter[] = await treeRes.json();
            const unassigned = await unassignedRes.json();

            setMeters(treeData);
            setUnassignedCount(unassigned.unassigned_count ?? 0);

            const { nodes: rawNodes, edges: rawEdges } = buildGraph(treeData);
            const laidOut = layoutTree(rawNodes, rawEdges);
            setNodes(laidOut);
            setEdges(rawEdges);
        }).catch((e) => setLoadError(e.message));
    }, [token, onUnauthorized]);

    // Merge live data into node data, computing display_pct based on current mode
    useEffect(() => {
        if (liveData.size === 0) return;

        const parentMap = new Map(meters.map((m) => [m.id, m.parent_meter_id ?? null]));

        startTransition(() => setNodes((prev) =>
            prev.map((n) => {
                const event: LiveEvent | undefined = liveData.get(Number(n.id));
                if (!event) return n;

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
        const subtree = getSubtreeIds(selectedMeterId, edges);
        const ancestors = getAncestorIds(selectedMeterId, edges);
        return new Set([...subtree, ...ancestors]);
    }, [selectedMeterId, edges]);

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

    const fetchPowerHistory = useCallback(async (meterId: number) => {
        setHistoryLoading(true);
        setPowerHistory([]);
        try {
            const now = new Date();
            const from = new Date(now.getTime() - 60 * 60 * 1000);
            const res = await fetch(
                `/reports/generate`,
                {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
                    body: JSON.stringify({
                        meter_ids: [meterId],
                        date_from: from.toISOString(),
                        date_to: now.toISOString(),
                        granularity: '15m',
                        rate_pln_per_kwh: 0,
                    }),
                }
            );
            if (res.status === 401) { onUnauthorized(); return; }
            if (!res.ok) return;
            const data = await res.json();
            setPowerHistory(
                (data.data ?? []).map((d: { time: string; avg_power_kw: number }) => ({
                    t: new Date(d.time).toLocaleTimeString('pl-PL', { hour: '2-digit', minute: '2-digit' }),
                    kw: d.avg_power_kw,
                }))
            );
        } finally {
            setHistoryLoading(false);
        }
    }, [token, onUnauthorized]);

    const onNodeClick: NodeMouseHandler = useCallback((_evt, node) => {
        const newSelected = node.id === selectedMeterId ? null : node.id;
        setSelectedMeterId(newSelected);
        if (newSelected) {
            const m = meters.find((x) => String(x.id) === newSelected) ?? null;
            setPanelMeter(m);
            if (m) fetchPowerHistory(m.id);
        } else {
            setPanelMeter(null);
        }
    }, [selectedMeterId, meters, fetchPowerHistory]);

    const onPaneClick = useCallback(() => {
        setSelectedMeterId(null);
        setPanelMeter(null);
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
        <div style={{ display: 'flex', height: '100%', gap: 0 }}>
            {/* Main graph area */}
            <div style={{ flex: 1, position: 'relative' }}>
                {unassignedCount > 0 && (
                    <div
                        style={{
                            position: 'absolute',
                            top: 12,
                            left: 12,
                            zIndex: 10,
                            background: '#fff3cd',
                            border: '1px solid #ffecb5',
                            borderRadius: 6,
                            padding: '6px 12px',
                            fontSize: 13,
                            color: '#856404',
                        }}
                    >
                        {unassignedCount} {unassignedCount === 1 ? 'licznik bez' : 'liczników bez'} przypisanej hierarchii
                    </div>
                )}

                {/* EnergyGuard harmonic alarm banner */}
                {alarmedRoots.length > 0 && (
                    <div
                        style={{
                            position: 'absolute',
                            top: unassignedCount > 0 ? 52 : 12,
                            left: 12,
                            zIndex: 10,
                            background: '#fff3cd',
                            border: '1px solid #fd7e14',
                            borderRadius: 6,
                            padding: '6px 12px',
                            fontSize: 13,
                            color: '#856404',
                            cursor: 'pointer',
                        }}
                        onClick={() => {
                            const root = alarmedRoots[0];
                            setSelectedMeterId(String(root.id));
                            setPanelMeter(root);
                            fetchPowerHistory(root.id);
                        }}
                    >
                        ⚡ EnergyGuard: zakłócenia harmoniczne — {alarmedRoots.map((m) => m.name).join(', ')}
                    </div>
                )}

                {/* Percentage mode toggle */}
                <div
                    style={{
                        position: 'absolute',
                        top: 12,
                        right: 12,
                        zIndex: 10,
                        background: '#fff',
                        border: '1px solid #dee2e6',
                        borderRadius: 6,
                        padding: '6px 12px',
                        fontSize: 13,
                        boxShadow: '0 1px 4px rgba(0,0,0,0.08)',
                    }}
                >
                    <label
                        style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer', userSelect: 'none', margin: 0 }}
                    >
                        <input
                            type="checkbox"
                            className="form-check-input"
                            checked={relativeToParent}
                            onChange={(e) => setRelativeToParent(e.target.checked)}
                            style={{ marginTop: 0 }}
                        />
                        % względem bezpośredniego rodzica
                    </label>
                </div>

                {loadError && (
                    <div className="alert alert-danger m-3">{loadError}</div>
                )}

                {!loadError && !hasTopology && meters.length > 0 && (
                    <div className="alert alert-info m-3">
                        Żaden licznik nie ma przypisanego rodzica. Skonfiguruj hierarchię w ustawieniach liczników.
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
                    fitView
                    fitViewOptions={{ padding: 0.2 }}
                    minZoom={0.2}
                    maxZoom={2}
                    proOptions={{ hideAttribution: true }}
                >
                    <Background color="#f0f0f0" gap={20} />
                    <Controls />
                    <MiniMap nodeColor="#0d6efd" maskColor="rgba(0,0,0,0.05)" />
                </ReactFlow>
            </div>

            {/* Side panel */}
            {panelMeter && (
                <div
                    style={{
                        width: 320,
                        borderLeft: '1px solid #dee2e6',
                        background: '#fff',
                        padding: 20,
                        overflowY: 'auto',
                        display: 'flex',
                        flexDirection: 'column',
                        gap: 16,
                    }}
                >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <h6 className="mb-0 fw-bold">{panelMeter.name}</h6>
                        <button className="btn-close" onClick={() => { setSelectedMeterId(null); setPanelMeter(null); }} />
                    </div>

                    {panelMeter.location && (
                        <div className="text-muted small">{panelMeter.location}</div>
                    )}

                    {/* Live values */}
                    <div className="card border-0 bg-light p-3">
                        <div className="row g-2 text-center">
                            <div className="col-6">
                                <div className="small text-muted">Moc aktualna</div>
                                <div className="fw-bold">{liveForPanel?.power_kw.toFixed(1) ?? '—'} kW</div>
                            </div>
                            <div className="col-6">
                                <div className="small text-muted">Bieżąca godzina</div>
                                <div className="fw-bold">{liveForPanel?.current_hour_kwh.toFixed(2) ?? '—'} kWh</div>
                            </div>
                        </div>
                    </div>

                    {/* Power history mini chart */}
                    <div>
                        <div className="small fw-bold text-muted mb-2 text-uppercase">Moc — ostatnia godzina</div>
                        {historyLoading ? (
                            <div className="text-center py-3 text-muted small">Ładowanie...</div>
                        ) : powerHistory.length > 0 ? (
                            <ResponsiveContainer width="100%" height={140}>
                                <LineChart data={powerHistory}>
                                    <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
                                    <XAxis dataKey="t" fontSize={10} minTickGap={20} />
                                    <YAxis fontSize={10} width={35} unit=" kW" />
                                    <Tooltip formatter={(v: number) => [`${v.toFixed(2)} kW`, 'Moc']} />
                                    <Line type="monotone" dataKey="kw" stroke="#0d6efd" strokeWidth={2} dot={false} />
                                </LineChart>
                            </ResponsiveContainer>
                        ) : (
                            <div className="text-center py-3 text-muted small">Brak danych</div>
                        )}
                    </div>

                    {/* EnergyGuard harmonic panel */}
                    <HarmonicPanel
                        selectedMeter={panelMeter}
                        meters={meters}
                        liveData={liveData}
                        thdThreshold={thdThreshold}
                    />

                    {/* THD values */}
                    {liveForPanel && (
                        <div>
                            <div className="small fw-bold text-muted mb-2 text-uppercase">THD</div>
                            <table className="table table-sm table-borderless mb-0" style={{ fontSize: 12 }}>
                                <thead>
                                    <tr>
                                        <th></th>
                                        <th className="text-center">L1</th>
                                        <th className="text-center">L2</th>
                                        <th className="text-center">L3</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    <tr>
                                        <td className="text-muted">THDu (%)</td>
                                        <td className="text-center">{liveForPanel.thd_voltage_l1?.toFixed(1) ?? '—'}</td>
                                        <td className="text-center">{liveForPanel.thd_voltage_l2?.toFixed(1) ?? '—'}</td>
                                        <td className="text-center">{liveForPanel.thd_voltage_l3?.toFixed(1) ?? '—'}</td>
                                    </tr>
                                    <tr>
                                        <td className="text-muted">THDi (%)</td>
                                        <td className="text-center">{liveForPanel.thd_current_l1?.toFixed(1) ?? '—'}</td>
                                        <td className="text-center">{liveForPanel.thd_current_l2?.toFixed(1) ?? '—'}</td>
                                        <td className="text-center">{liveForPanel.thd_current_l3?.toFixed(1) ?? '—'}</td>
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
