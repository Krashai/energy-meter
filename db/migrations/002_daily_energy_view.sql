-- v_daily_energy_cost lost the energy between the last reading of a day and the first of the next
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
