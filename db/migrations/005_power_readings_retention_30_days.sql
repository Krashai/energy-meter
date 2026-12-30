-- Databases created before 2026-02-09 delete power readings after 24 hours; init.sql says 30 days.
-- Only shorter limits are raised: a longer one, or no limit at all, was somebody's choice.
SELECT alter_job(job_id, config => jsonb_set(config, '{drop_after}', '"30 days"'))
FROM timescaledb_information.jobs
WHERE proc_name = 'policy_retention'
  AND hypertable_name = 'power_readings'
  AND (config->>'drop_after')::interval < INTERVAL '30 days';
