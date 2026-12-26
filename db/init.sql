-- =============================================================================
-- Energy Monitor - Database Schema
-- PostgreSQL + TimescaleDB
-- =============================================================================

-- Enable TimescaleDB extension
CREATE EXTENSION IF NOT EXISTS timescaledb;

-- =============================================================================
-- Table: meters_config
-- Configuration table for PAC3200 energy meters
-- =============================================================================
CREATE TABLE meters_config (
    id SERIAL PRIMARY KEY,
    ip_address INET NOT NULL UNIQUE,
    name VARCHAR(50) NOT NULL,
    location VARCHAR(100),
    contracted_power_kw NUMERIC(10,2) NOT NULL,  -- Power limit for Power Guard
    modbus_unit_id INT DEFAULT 1,
    modbus_port INT DEFAULT 502,
    is_active BOOLEAN DEFAULT TRUE,
    last_seen TIMESTAMPTZ,
    last_error TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    parent_meter_id INT REFERENCES meters_config(id) ON DELETE SET NULL
);

-- Index for active meters lookup
CREATE INDEX idx_meters_active ON meters_config(is_active) WHERE is_active = TRUE;
CREATE INDEX idx_meters_parent ON meters_config(parent_meter_id);

-- =============================================================================
-- Table: measurements
-- 15-minute interval energy measurements (TimescaleDB hypertable)
-- =============================================================================
CREATE TABLE measurements (
    time TIMESTAMPTZ NOT NULL,
    meter_id INT NOT NULL REFERENCES meters_config(id) ON DELETE CASCADE,
    active_energy_import_kwh DOUBLE PRECISION,
    reactive_energy_ind_kvarh DOUBLE PRECISION,
    reactive_energy_cap_kvarh DOUBLE PRECISION,
    avg_power_15min_kw DOUBLE PRECISION,
    max_power_15min_kw DOUBLE PRECISION,
    PRIMARY KEY (time, meter_id)
);

-- Convert to TimescaleDB hypertable for efficient time-series queries
SELECT create_hypertable('measurements', 'time');

-- Create index for meter-based queries
CREATE INDEX idx_measurements_meter ON measurements(meter_id, time DESC);

-- =============================================================================
-- Table: power_readings
-- Real-time power readings for Power Guard (short retention)
-- =============================================================================
CREATE TABLE power_readings (
    time TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    meter_id INT NOT NULL REFERENCES meters_config(id) ON DELETE CASCADE,
    active_power_kw DOUBLE PRECISION NOT NULL,
    -- Detailed measurements
    voltage_l1_n DOUBLE PRECISION,
    voltage_l2_n DOUBLE PRECISION,
    voltage_l3_n DOUBLE PRECISION,
    voltage_l1_l2 DOUBLE PRECISION,
    voltage_l2_l3 DOUBLE PRECISION,
    voltage_l3_l1 DOUBLE PRECISION,
    current_l1 DOUBLE PRECISION,
    current_l2 DOUBLE PRECISION,
    current_l3 DOUBLE PRECISION,
    active_power_l1_kw DOUBLE PRECISION,
    active_power_l2_kw DOUBLE PRECISION,
    active_power_l3_kw DOUBLE PRECISION,
    reactive_power_l1_kvar DOUBLE PRECISION,
    reactive_power_l2_kvar DOUBLE PRECISION,
    reactive_power_l3_kvar DOUBLE PRECISION,
    reactive_power_total_kvar DOUBLE PRECISION,
    apparent_power_l1_kva DOUBLE PRECISION,
    apparent_power_l2_kva DOUBLE PRECISION,
    apparent_power_l3_kva DOUBLE PRECISION,
    apparent_power_total_kva DOUBLE PRECISION,
    power_factor_l1 DOUBLE PRECISION,
    power_factor_l2 DOUBLE PRECISION,
    power_factor_l3 DOUBLE PRECISION,
    power_factor_total DOUBLE PRECISION,
    frequency_hz DOUBLE PRECISION,
    voltage_avg_ll DOUBLE PRECISION,
    voltage_avg_ln DOUBLE PRECISION,
    current_avg DOUBLE PRECISION,
    voltage_asymmetry DOUBLE PRECISION,
    current_asymmetry DOUBLE PRECISION,
    thd_voltage_l1 DOUBLE PRECISION,
    thd_voltage_l2 DOUBLE PRECISION,
    thd_voltage_l3 DOUBLE PRECISION,
    thd_current_l1 DOUBLE PRECISION,
    thd_current_l2 DOUBLE PRECISION,
    thd_current_l3 DOUBLE PRECISION,
    PRIMARY KEY (time, meter_id)
);

-- Convert to hypertable with shorter chunk interval (1 hour)
SELECT create_hypertable('power_readings', 'time', chunk_time_interval => INTERVAL '1 hour');

-- Index for recent readings lookup
CREATE INDEX idx_power_readings_meter_recent ON power_readings(meter_id, time DESC);

-- =============================================================================
-- Table: power_guard_alerts
-- Log of Power Guard alarm events
-- =============================================================================
CREATE TABLE power_guard_alerts (
    id SERIAL PRIMARY KEY,
    time TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    meter_id INT REFERENCES meters_config(id) ON DELETE SET NULL,
    meter_name VARCHAR(50),
    current_power_kw DOUBLE PRECISION NOT NULL,
    forecast_energy_kwh DOUBLE PRECISION NOT NULL,
    contracted_limit_kw DOUBLE PRECISION NOT NULL,
    time_remaining_seconds INT,
    alert_type VARCHAR(20) NOT NULL CHECK (alert_type IN ('WARNING', 'CRITICAL', 'COMM_LOST')),
    notified_email BOOLEAN DEFAULT FALSE,
    notified_telegram BOOLEAN DEFAULT FALSE,
    acknowledged BOOLEAN DEFAULT FALSE,
    acknowledged_at TIMESTAMPTZ,
    acknowledged_by VARCHAR(100)
);

-- Index for unacknowledged alerts
CREATE INDEX idx_alerts_unack ON power_guard_alerts(acknowledged, time DESC) 
    WHERE acknowledged = FALSE;

-- =============================================================================
-- View: v_live_status
-- Real-time status for Grafana dashboard
-- =============================================================================
CREATE OR REPLACE VIEW v_live_status AS
SELECT 
    mc.id AS meter_id,
    mc.name,
    mc.ip_address::TEXT,
    mc.location,
    mc.contracted_power_kw AS limit_kw,
    COALESCE(latest.active_power_kw, 0) AS current_power_kw,
    latest.time AS last_reading_time,
    ROUND(
        (COALESCE(latest.active_power_kw, 0) / NULLIF(mc.contracted_power_kw, 0) * 100)::numeric, 
        1
    ) AS usage_percent,
    CASE 
        WHEN latest.active_power_kw IS NULL THEN 'OFFLINE'
        WHEN latest.time < NOW() - INTERVAL '2 minutes' THEN 'STALE'
        WHEN latest.active_power_kw / NULLIF(mc.contracted_power_kw, 0) > 0.95 THEN 'CRITICAL'
        WHEN latest.active_power_kw / NULLIF(mc.contracted_power_kw, 0) > 0.90 THEN 'WARNING'
        ELSE 'OK'
    END AS status
FROM meters_config mc
LEFT JOIN LATERAL (
    SELECT active_power_kw, time
    FROM power_readings pr
    WHERE pr.meter_id = mc.id
    ORDER BY time DESC
    LIMIT 1
) latest ON TRUE
WHERE mc.is_active = TRUE
ORDER BY mc.name;

-- =============================================================================
-- View: v_daily_energy_cost
-- Daily energy consumption and cost for Grafana
-- =============================================================================
CREATE OR REPLACE VIEW v_daily_energy_cost AS
WITH deltas AS (
    SELECT
        -- A counter reading closes the 15 minutes before it: midnight belongs to the day before
        time_bucket('1 day', time - INTERVAL '15 minutes') AS day,
        meter_id,
        active_energy_import_kwh - LAG(active_energy_import_kwh) OVER w AS kwh,
        reactive_energy_ind_kvarh - LAG(reactive_energy_ind_kvarh) OVER w AS kvarh_ind,
        reactive_energy_cap_kvarh - LAG(reactive_energy_cap_kvarh) OVER w AS kvarh_cap
    FROM measurements
    WINDOW w AS (PARTITION BY meter_id ORDER BY time)
),
daily_energy AS (
    SELECT
        day,
        meter_id,
        -- A negative delta is a counter reset (replaced meter), not consumption
        SUM(CASE WHEN kwh < 0 THEN 0 ELSE kwh END) AS daily_kwh,
        SUM(CASE WHEN kvarh_ind < 0 THEN 0 ELSE kvarh_ind END) AS daily_kvarh_ind,
        SUM(CASE WHEN kvarh_cap < 0 THEN 0 ELSE kvarh_cap END) AS daily_kvarh_cap
    FROM deltas
    WHERE kwh IS NOT NULL
    GROUP BY day, meter_id
)
SELECT
    de.day,
    mc.name,
    mc.location,
    ROUND(de.daily_kwh::numeric, 2) AS energy_kwh,
    ROUND(de.daily_kvarh_ind::numeric, 2) AS reactive_ind_kvarh,
    ROUND(de.daily_kvarh_cap::numeric, 2) AS reactive_cap_kvarh,
    -- Cost calculation (configurable rate should be in a settings table)
    ROUND((de.daily_kwh * 0.85)::numeric, 2) AS estimated_cost_pln
FROM daily_energy de
JOIN meters_config mc ON de.meter_id = mc.id
ORDER BY de.day DESC, mc.name;

-- =============================================================================
-- View: v_15min_power_profile
-- 15-minute power profile for analysis
-- =============================================================================
CREATE OR REPLACE VIEW v_15min_power_profile AS
SELECT 
    time,
    mc.name,
    mc.location,
    m.avg_power_15min_kw,
    mc.contracted_power_kw AS limit_kw,
    ROUND(
        (m.avg_power_15min_kw / NULLIF(mc.contracted_power_kw, 0) * 100)::numeric, 
        1
    ) AS usage_percent
FROM measurements m
JOIN meters_config mc ON m.meter_id = mc.id
ORDER BY time DESC, mc.name;

-- =============================================================================
-- View: v_recent_alerts
-- Recent Power Guard alerts
-- =============================================================================
CREATE OR REPLACE VIEW v_recent_alerts AS
SELECT 
    id,
    time,
    meter_name,
    current_power_kw,
    forecast_energy_kwh,
    contracted_limit_kw,
    alert_type,
    CASE 
        WHEN notified_email AND notified_telegram THEN 'ALL'
        WHEN notified_email THEN 'EMAIL'
        WHEN notified_telegram THEN 'TELEGRAM'
        ELSE 'NONE'
    END AS notification_status,
    acknowledged
FROM power_guard_alerts
WHERE time > NOW() - INTERVAL '7 days'
ORDER BY time DESC;

-- =============================================================================
-- Table: app_settings
-- Global application configuration
-- =============================================================================
CREATE TABLE IF NOT EXISTS app_settings (
    key VARCHAR(50) PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Seed default settings
INSERT INTO app_settings (key, value) VALUES ('energy_price_kwh', '0.85') ON CONFLICT DO NOTHING;
INSERT INTO app_settings (key, value) VALUES ('currency', 'PLN') ON CONFLICT DO NOTHING;

-- =============================================================================
-- Table: meter_groups
-- Logical groups of meters
-- =============================================================================
CREATE TABLE IF NOT EXISTS meter_groups (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS meter_group_members (
    group_id INT REFERENCES meter_groups(id) ON DELETE CASCADE,
    meter_id INT REFERENCES meters_config(id) ON DELETE CASCADE,
    PRIMARY KEY (group_id, meter_id)
);

-- =============================================================================
-- Table: users
-- Application users for authentication
-- =============================================================================
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    role VARCHAR(20) NOT NULL DEFAULT 'observer' CHECK (role IN ('admin', 'observer')),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    last_login TIMESTAMPTZ
);

-- Seed default admin user (password: admin123)
-- Hash generated for admin123 using bcrypt
INSERT INTO users (username, hashed_password, full_name, role) 
VALUES ('admin', '$2b$12$qJUZLpHw.I4RN4YKbNcwauhbp.hqRJQbL1EG18bQyRrK8J2kBBq7O', 'Administrator', 'admin')
ON CONFLICT DO NOTHING;

-- =============================================================================
-- Table: system_events
-- History of system events, communication losses, and startups
-- =============================================================================
CREATE TABLE system_events (
    time TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    source_type TEXT NOT NULL,
    source_id INT NULL,
    event_type TEXT NOT NULL,
    severity TEXT NOT NULL,
    message TEXT,
    duration_sec INT
);

-- Convert to hypertable
SELECT create_hypertable('system_events', 'time');

-- Index for timeline queries
CREATE INDEX idx_events_time ON system_events(time DESC);

-- =============================================================================
-- Retention policies (TimescaleDB)
-- =============================================================================

-- Keep power_readings for 30 days (real-time data for analysis)
SELECT add_retention_policy('power_readings', INTERVAL '30 days');

-- Keep measurements for 5 years (billing and historical data)
SELECT add_retention_policy('measurements', INTERVAL '5 years');

-- =============================================================================
-- Sample data for testing (commented out for production)
-- =============================================================================
/*
INSERT INTO meters_config (ip_address, name, location, contracted_power_kw) VALUES
    ('192.168.1.101', 'PAC3200-01', 'Hala Produkcyjna A', 150.00),
    ('192.168.1.102', 'PAC3200-02', 'Hala Produkcyjna B', 200.00),
    ('192.168.1.103', 'PAC3200-03', 'Magazyn', 75.00),
    ('192.168.1.104', 'PAC3200-04', 'Biuro Główne', 50.00),
    ('192.168.1.105', 'PAC3200-05', 'Chłodnia', 100.00);
*/
