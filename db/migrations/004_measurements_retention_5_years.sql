-- Databases created before 2026-02-09 delete 15-minute measurements after 2 years; init.sql says 5.
-- Only shorter limits are raised: a longer one, or no limit at all, was somebody's choice.
SELECT alter_job(job_id, config => jsonb_set(config, '{drop_after}', '"5 years"'))
FROM timescaledb_information.jobs
WHERE proc_name = 'policy_retention'
  AND hypertable_name = 'measurements'
  AND (config->>'drop_after')::interval < INTERVAL '5 years';
