-- Migration: Add COMM_LOST to power_guard_alerts alert_type constraint
-- Run this on existing databases that were initialized before this change.

ALTER TABLE power_guard_alerts
    DROP CONSTRAINT IF EXISTS power_guard_alerts_alert_type_check;

ALTER TABLE power_guard_alerts
    ADD CONSTRAINT power_guard_alerts_alert_type_check
    CHECK (alert_type IN ('WARNING', 'CRITICAL', 'COMM_LOST'));
