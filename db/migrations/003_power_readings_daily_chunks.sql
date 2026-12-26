-- One partition a day instead of one an hour: 30 days of readings are then 30 partitions, not 720.
-- Only new readings are affected; the retention policy removes the old partitions within 30 days.
SELECT set_chunk_time_interval('power_readings', INTERVAL '1 day');
