import React, { memo } from 'react';
import { Handle, Position, NodeProps } from 'reactflow';

export interface MeterNodeData {
    name: string;
    location?: string | null;
    contracted_power_kw: number;
    power_kw?: number;
    current_hour_kwh?: number;
    current_hour_pct?: number;
    display_pct?: number;
    dimmed?: boolean;
    highlighted?: boolean;
}

function pctColor(pct: number): string {
    if (pct >= 95) return '#dc3545';
    if (pct >= 90) return '#fd7e14';
    return '#198754';
}

const MeterNode: React.FC<NodeProps<MeterNodeData>> = ({ data, selected }) => {
    const opacity = data.dimmed ? 0.25 : 1;
    const borderColor = data.highlighted || selected ? '#0d6efd' : '#dee2e6';
    const borderWidth = data.highlighted || selected ? 2 : 1;
    const pct = data.display_pct;
    const color = pct !== undefined ? pctColor(pct) : '#6c757d';

    return (
        <div
            style={{
                opacity,
                border: `${borderWidth}px solid ${borderColor}`,
                borderRadius: 8,
                background: '#fff',
                padding: '10px 14px',
                width: 220,
                boxShadow: data.highlighted ? '0 0 0 3px rgba(13,110,253,0.25)' : '0 1px 4px rgba(0,0,0,0.12)',
                transition: 'opacity 0.2s, box-shadow 0.2s',
                cursor: 'pointer',
                userSelect: 'none',
            }}
            data-testid={`meter-node-${data.name}`}
        >
            <Handle type="target" position={Position.Top} style={{ background: '#adb5bd' }} />

            <div style={{ fontWeight: 600, fontSize: 13, marginBottom: 4, color: '#212529', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {data.name}
            </div>
            {data.location && (
                <div style={{ fontSize: 11, color: '#6c757d', marginBottom: 6, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                    {data.location}
                </div>
            )}

            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 12 }}>
                <span style={{ color: '#495057' }}>
                    <strong>{data.power_kw !== undefined ? data.power_kw.toFixed(1) : '—'}</strong> kW
                </span>
                <span style={{ color, fontWeight: 600 }}>
                    {data.current_hour_kwh !== undefined ? data.current_hour_kwh.toFixed(2) : '—'} kWh
                    {pct !== undefined && (
                        <span style={{ fontSize: 11 }}> ({pct.toFixed(0)}%)</span>
                    )}
                </span>
            </div>

            <Handle type="source" position={Position.Bottom} style={{ background: '#adb5bd' }} />
        </div>
    );
};

export default memo(MeterNode);
