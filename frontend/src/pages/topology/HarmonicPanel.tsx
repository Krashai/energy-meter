import React from 'react';
import { LiveEvent } from './useTopologyLive';

interface TopologyMeter {
    id: number;
    name: string;
    parent_meter_id?: number | null;
}

interface HarmonicPanelProps {
    selectedMeter: TopologyMeter;
    meters: TopologyMeter[];
    liveData: Map<number, LiveEvent>;
    thdThreshold: number;
}

function findRoot(meterId: number, meters: TopologyMeter[]): TopologyMeter | null {
    const byId = new Map(meters.map((m) => [m.id, m]));
    let current = byId.get(meterId);
    const visited = new Set<number>();
    while (current && current.parent_meter_id != null && !visited.has(current.id)) {
        visited.add(current.id);
        current = byId.get(current.parent_meter_id);
    }
    return current ?? null;
}

function getAllDescendants(rootId: number, meters: TopologyMeter[]): TopologyMeter[] {
    const result: TopologyMeter[] = [];
    const queue = [rootId];
    while (queue.length > 0) {
        const current = queue.pop()!;
        const children = meters.filter((m) => m.parent_meter_id === current);
        children.forEach((c) => {
            result.push(c);
            queue.push(c.id);
        });
    }
    return result;
}

const HarmonicPanel: React.FC<HarmonicPanelProps> = ({ selectedMeter, meters, liveData, thdThreshold }) => {
    const selectedEvent = liveData.get(selectedMeter.id);

    if (!selectedEvent || (!selectedEvent.harmonic_alarmed && !selectedEvent.is_culprit)) {
        return null;
    }

    const root = selectedEvent.is_culprit
        ? findRoot(selectedMeter.id, meters)
        : selectedMeter;

    const rootEvent = root ? liveData.get(root.id) : null;

    // Prefer backend-computed thd_voltage_avg to avoid incorrect averaging with missing phases
    const thdUAvg = rootEvent?.thd_voltage_avg ?? selectedEvent.thd_voltage_avg ?? null;

    const thdBarPct = thdUAvg != null ? Math.min(100, (thdUAvg / thdThreshold) * 100) : 0;
    const thdBarColor =
        thdUAvg != null && thdUAvg > thdThreshold
            ? '#dc3545'
            : thdUAvg != null && thdUAvg > thdThreshold * 0.8
            ? '#fd7e14'
            : '#198754';

    const descendants = root ? getAllDescendants(root.id, meters) : [];
    const ranking = descendants
        .map((m) => ({ meter: m, event: liveData.get(m.id) }))
        .filter((x): x is { meter: TopologyMeter; event: LiveEvent } =>
            x.event != null && x.event.harmonic_current_a != null
        )
        .sort((a, b) => (b.event.harmonic_current_a ?? 0) - (a.event.harmonic_current_a ?? 0));

    return (
        <div style={{ borderTop: '1px solid #dee2e6', paddingTop: 12, marginTop: 4 }}>
            <div style={{ fontSize: 11, fontWeight: 700, color: '#fd7e14', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: 10 }}>
                ⚡ EnergyGuard
            </div>

            {/* THD_U bar */}
            {thdUAvg != null && (
                <div className="mb-3">
                    <div className="d-flex justify-content-between" style={{ fontSize: 12 }}>
                        <span className="text-muted">THD_U (korzeń)</span>
                        <span style={{ fontWeight: 600, color: thdBarColor }}>
                            {thdUAvg.toFixed(1)}% / {thdThreshold.toFixed(1)}%
                        </span>
                    </div>
                    <div style={{ height: 6, background: '#e9ecef', borderRadius: 3, marginTop: 4 }}>
                        <div
                            style={{
                                width: `${thdBarPct}%`,
                                height: '100%',
                                background: thdBarColor,
                                borderRadius: 3,
                                transition: 'width 0.5s',
                            }}
                        />
                    </div>
                </div>
            )}

            {/* I_h ranking */}
            {ranking.length > 0 && (
                <div>
                    <div style={{ fontSize: 10, fontWeight: 700, color: '#6c757d', textTransform: 'uppercase', marginBottom: 4 }}>
                        Ranking I_h
                    </div>
                    <table className="table table-sm table-borderless mb-0" style={{ fontSize: 11 }}>
                        <thead>
                            <tr style={{ color: '#6c757d' }}>
                                <th style={{ paddingLeft: 0, fontWeight: 400 }}>Licznik</th>
                                <th className="text-end" style={{ fontWeight: 400 }}>I_h [A]</th>
                                <th className="text-end" style={{ fontWeight: 400 }}>Status</th>
                            </tr>
                        </thead>
                        <tbody>
                            {ranking.map(({ meter, event: mEvent }) => (
                                <tr
                                    key={meter.id}
                                    style={{
                                        background: mEvent.is_culprit ? '#fff0f0' : undefined,
                                        fontWeight: mEvent.is_culprit ? 600 : undefined,
                                    }}
                                >
                                    <td style={{ paddingLeft: 0, maxWidth: 110, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                                        {meter.name}
                                    </td>
                                    <td className="text-end">
                                        {(mEvent.harmonic_current_a ?? 0).toFixed(1)}
                                    </td>
                                    <td className="text-end">
                                        {mEvent.is_culprit ? (
                                            <span style={{ color: '#dc3545' }}>⚡ winowajca</span>
                                        ) : (
                                            <span style={{ color: '#6c757d' }}>ofiara</span>
                                        )}
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}
        </div>
    );
};

export default HarmonicPanel;
