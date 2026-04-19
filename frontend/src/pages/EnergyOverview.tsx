import React, { useMemo } from 'react';
import { useTopologyLive, LiveEvent } from './topology/useTopologyLive';

interface Meter {
    id: number;
    name: string;
    location: string;
    contracted_power_kw: number;
    parent_meter_id?: number | null;
}

interface EnergyOverviewProps {
    token: string;
    meters: Meter[];
    thdThreshold: number;
    onUnauthorized: () => void;
}

function getQualityStatus(live: LiveEvent | undefined, thdThreshold: number) {
    if (!live) return { label: '?', colorClass: 'bg-secondary' };
    if (live.harmonic_alarmed) return { label: 'Alarm', colorClass: 'bg-danger' };
    if (live.thd_voltage_avg !== null && live.thd_voltage_avg !== undefined && live.thd_voltage_avg > thdThreshold)
        return { label: 'Uwaga THD', colorClass: 'bg-warning text-dark' };
    return { label: 'OK', colorClass: 'bg-success' };
}

function getLoadColor(pct: number) {
    if (pct >= 90) return 'danger';
    if (pct >= 75) return 'warning';
    return 'success';
}

function colClass(count: number) {
    if (count === 1) return 'col-12';
    if (count === 2) return 'col-md-6';
    return 'col-md-6 col-xl-4';
}

const EnergyOverview: React.FC<EnergyOverviewProps> = ({ token, meters, thdThreshold, onUnauthorized }) => {
    const liveData = useTopologyLive(token, onUnauthorized);

    const rootMeters = useMemo(() => meters.filter(m => !m.parent_meter_id), [meters]);

    const childrenByParent = useMemo(() => {
        const map = new Map<number, Meter[]>();
        meters.forEach(m => {
            if (m.parent_meter_id) {
                const siblings = map.get(m.parent_meter_id) ?? [];
                map.set(m.parent_meter_id, [...siblings, m]);
            }
        });
        return map;
    }, [meters]);

    const totalPower = useMemo(
        () => rootMeters.reduce((sum, m) => sum + (liveData.get(m.id)?.power_kw ?? 0), 0),
        [rootMeters, liveData],
    );

    const lastUpdate = useMemo(() => {
        let latest = '';
        liveData.forEach(e => { if (e.timestamp > latest) latest = e.timestamp; });
        return latest;
    }, [liveData]);

    if (meters.length === 0) {
        return (
            <div className="text-center py-5 text-muted">
                <i className="bi bi-plug fs-1 d-block mb-3 opacity-25"></i>
                <p className="mb-1 fw-bold">Brak skonfigurowanych liczników</p>
                <p className="small">Przejdź do <strong>Ustawień</strong>, aby dodać liczniki.</p>
            </div>
        );
    }

    return (
        <div>
            <div className="d-flex justify-content-between align-items-center mb-4">
                <h5 className="fw-bold mb-0">Aktualny Stan Zakładu</h5>
                <div className="d-flex align-items-center gap-2">
                    <span className={`badge ${liveData.size > 0 ? 'bg-success' : 'bg-secondary'}`}>
                        {liveData.size > 0 ? '● Live' : '○ Oczekiwanie...'}
                    </span>
                    {lastUpdate && (
                        <small className="text-muted">
                            {new Date(lastUpdate).toLocaleTimeString('pl-PL')}
                        </small>
                    )}
                </div>
            </div>

            <div className="row g-4">
                {/* P_total */}
                <div className="col-md-3">
                    <div className="card border-0 shadow-sm bg-primary text-white h-100">
                        <div className="card-body d-flex flex-column justify-content-center text-center py-4">
                            <div className="small text-uppercase fw-bold opacity-75 mb-2">Sumaryczny Pobór</div>
                            <div style={{ fontSize: '3rem', fontWeight: 700, lineHeight: 1 }}>
                                {totalPower.toFixed(1)}
                            </div>
                            <div className="opacity-75 mt-1">kW</div>
                            <hr className="border-white opacity-25 my-3" />
                            <div className="small opacity-75">
                                {rootMeters.length} transformator{rootMeters.length === 1 ? '' : rootMeters.length < 5 ? 'y' : 'ów'}
                            </div>
                        </div>
                    </div>
                </div>

                {/* Transformer cards */}
                <div className="col-md-9">
                    <div className="row g-3">
                        {rootMeters.map(tr => {
                            const live = liveData.get(tr.id);
                            const loadPct = live
                                ? Math.min((live.power_kw / tr.contracted_power_kw) * 100, 100)
                                : 0;
                            const loadColor = getLoadColor(loadPct);
                            const quality = getQualityStatus(live, thdThreshold);

                            const children = childrenByParent.get(tr.id) ?? [];
                            const top3 = children
                                .map(c => ({ meter: c, live: liveData.get(c.id) }))
                                .filter((x): x is { meter: Meter; live: LiveEvent } => x.live !== undefined)
                                .sort((a, b) => b.live.power_kw - a.live.power_kw)
                                .slice(0, 3);

                            return (
                                <div key={tr.id} className={colClass(rootMeters.length)}>
                                    <div className="card border-0 shadow-sm h-100">
                                        <div className="card-body">
                                            <div className="d-flex justify-content-between align-items-start mb-3">
                                                <div>
                                                    <div className="fw-bold">{tr.name}</div>
                                                    {tr.location && (
                                                        <small className="text-muted">{tr.location}</small>
                                                    )}
                                                </div>
                                                <span className={`badge ${quality.colorClass}`}>
                                                    {quality.label}
                                                </span>
                                            </div>

                                            <div className="d-flex justify-content-between small mb-1">
                                                <span className="text-muted">Obciążenie</span>
                                                <span className="fw-bold">{loadPct.toFixed(0)}%</span>
                                            </div>
                                            <div className="progress mb-1" style={{ height: '8px' }}>
                                                <div
                                                    className={`progress-bar bg-${loadColor}`}
                                                    style={{ width: `${loadPct}%`, transition: 'width 1s ease' }}
                                                />
                                            </div>
                                            <div className="text-muted small mb-3">
                                                {live?.power_kw?.toFixed(1) ?? '–'} / {tr.contracted_power_kw} kW
                                            </div>

                                            {top3.length > 0 && (
                                                <>
                                                    <div
                                                        className="text-uppercase text-muted fw-bold mb-2"
                                                        style={{ fontSize: '0.65rem', letterSpacing: '0.05em' }}
                                                    >
                                                        Top odpływy
                                                    </div>
                                                    {top3.map(({ meter, live: childLive }, idx) => (
                                                        <div
                                                            key={meter.id}
                                                            className="d-flex justify-content-between align-items-center mb-1"
                                                        >
                                                            <div className="d-flex align-items-center gap-2">
                                                                <span className="text-muted small" style={{ width: '18px' }}>
                                                                    #{idx + 1}
                                                                </span>
                                                                <span className="small text-truncate" style={{ maxWidth: '130px' }}>
                                                                    {meter.name}
                                                                </span>
                                                            </div>
                                                            <span className="small fw-bold text-nowrap">
                                                                {childLive.power_kw.toFixed(1)} kW
                                                            </span>
                                                        </div>
                                                    ))}
                                                </>
                                            )}
                                            {top3.length === 0 && children.length === 0 && (
                                                <div className="small text-muted fst-italic">Brak podliczników</div>
                                            )}
                                        </div>
                                    </div>
                                </div>
                            );
                        })}
                    </div>
                </div>
            </div>
        </div>
    );
};

export default EnergyOverview;
