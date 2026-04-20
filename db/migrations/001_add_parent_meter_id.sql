-- Add parent_meter_id to meters_config for topology/hierarchy support
ALTER TABLE meters_config
    ADD COLUMN IF NOT EXISTS parent_meter_id INT REFERENCES meters_config(id) ON DELETE SET NULL;

CREATE INDEX IF NOT EXISTS idx_meters_parent ON meters_config(parent_meter_id);
