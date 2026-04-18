import React, { useState, useEffect, useCallback, useMemo } from 'react';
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

    const liveData = useTopologyLive(token, onUnauthorized);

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

    // Merge live data into node data
    useEffect(() => {
        if (liveData.size === 0) return;
        setNodes((prev) =>
            prev.map((n) => {
                const event: LiveEvent | undefined = liveData.get(Number(n.id));
                if (!event) return n;
                return {
                    ...n,
                    data: {
                        ...n.data,
                        power_kw: event.power_kw,
                        current_hour_kwh: event.current_hour_kwh,
                        current_hour_pct: event.current_hour_pct,
                    },
                };
            })
        );
    }, [liveData, setNodes]);

    // Highlight branch on selection
    const highlightedIds = useMemo<Set<string>>(() => {
        if (!selectedMeterId) return new Set();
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

    // Meters that are visible on the topology (have parent OR are parents of others)
    const topologyMeterIds = useMemo(() => {
        const parentIds = new Set(meters.filter((m) => m.parent_meter_id != null).map((m) => m.parent_meter_id!));
        return new Set(meters.filter((m) => m.parent_meter_id != null || parentIds.has(m.id)).map((m) => m.id));
    }, [meters]);

    const hasTopology = topologyMeterIds.size > 0;

    return (
        <div style={{ display: 'flex', height: 'calc(100vh - 120px)', gap: 0 }}>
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
