--
-- PostgreSQL database dump
--

\restrict xREnbKITkMGBMnbTtjvpIydAXYr3bJaBDoOHNk2PUbByuDWP0CYGJI79smtQTA1

-- Dumped from database version 16.11
-- Dumped by pg_dump version 16.11

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: timescaledb; Type: EXTENSION; Schema: -; Owner: -
--

CREATE EXTENSION IF NOT EXISTS timescaledb WITH SCHEMA public;


--
-- Name: EXTENSION timescaledb; Type: COMMENT; Schema: -; Owner: 
--

COMMENT ON EXTENSION timescaledb IS 'Enables scalable inserts and complex queries for time-series data (Community Edition)';


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: measurements; Type: TABLE; Schema: public; Owner: energy
--

CREATE TABLE public.measurements (
    "time" timestamp with time zone NOT NULL,
    meter_id integer NOT NULL,
    active_energy_import_kwh double precision,
    reactive_energy_ind_kvarh double precision,
    reactive_energy_cap_kvarh double precision,
    avg_power_15min_kw double precision,
    max_power_15min_kw double precision
);


ALTER TABLE public.measurements OWNER TO energy;

--
-- Name: _hyper_1_1_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_1_1_chunk (
    CONSTRAINT constraint_1 CHECK ((("time" >= '2026-02-12 00:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-19 00:00:00+00'::timestamp with time zone)))
)
INHERITS (public.measurements);


ALTER TABLE _timescaledb_internal._hyper_1_1_chunk OWNER TO energy;

--
-- Name: power_readings; Type: TABLE; Schema: public; Owner: energy
--

CREATE TABLE public.power_readings (
    "time" timestamp with time zone DEFAULT now() NOT NULL,
    meter_id integer NOT NULL,
    active_power_kw double precision NOT NULL
);


ALTER TABLE public.power_readings OWNER TO energy;

--
-- Name: _hyper_2_10_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_10_chunk (
    CONSTRAINT constraint_10 CHECK ((("time" >= '2026-02-14 05:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 06:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_10_chunk OWNER TO energy;

--
-- Name: _hyper_2_11_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_11_chunk (
    CONSTRAINT constraint_11 CHECK ((("time" >= '2026-02-14 06:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 07:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_11_chunk OWNER TO energy;

--
-- Name: _hyper_2_12_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_12_chunk (
    CONSTRAINT constraint_12 CHECK ((("time" >= '2026-02-14 07:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 08:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_12_chunk OWNER TO energy;

--
-- Name: _hyper_2_13_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_13_chunk (
    CONSTRAINT constraint_13 CHECK ((("time" >= '2026-02-14 08:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 09:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_13_chunk OWNER TO energy;

--
-- Name: _hyper_2_14_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_14_chunk (
    CONSTRAINT constraint_14 CHECK ((("time" >= '2026-02-14 09:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 10:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_14_chunk OWNER TO energy;

--
-- Name: _hyper_2_15_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_15_chunk (
    CONSTRAINT constraint_15 CHECK ((("time" >= '2026-02-14 10:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 11:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_15_chunk OWNER TO energy;

--
-- Name: _hyper_2_16_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_16_chunk (
    CONSTRAINT constraint_16 CHECK ((("time" >= '2026-02-14 11:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 12:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_16_chunk OWNER TO energy;

--
-- Name: _hyper_2_17_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_17_chunk (
    CONSTRAINT constraint_17 CHECK ((("time" >= '2026-02-14 12:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 13:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_17_chunk OWNER TO energy;

--
-- Name: _hyper_2_18_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_18_chunk (
    CONSTRAINT constraint_18 CHECK ((("time" >= '2026-02-14 13:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 14:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_18_chunk OWNER TO energy;

--
-- Name: _hyper_2_19_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_19_chunk (
    CONSTRAINT constraint_19 CHECK ((("time" >= '2026-02-14 14:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 15:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_19_chunk OWNER TO energy;

--
-- Name: _hyper_2_20_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_20_chunk (
    CONSTRAINT constraint_20 CHECK ((("time" >= '2026-02-14 15:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 16:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_20_chunk OWNER TO energy;

--
-- Name: _hyper_2_21_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_21_chunk (
    CONSTRAINT constraint_21 CHECK ((("time" >= '2026-02-14 16:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 17:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_21_chunk OWNER TO energy;

--
-- Name: _hyper_2_22_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_22_chunk (
    CONSTRAINT constraint_22 CHECK ((("time" >= '2026-02-14 17:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 18:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_22_chunk OWNER TO energy;

--
-- Name: _hyper_2_23_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_23_chunk (
    CONSTRAINT constraint_23 CHECK ((("time" >= '2026-02-14 18:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 19:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_23_chunk OWNER TO energy;

--
-- Name: _hyper_2_24_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_24_chunk (
    CONSTRAINT constraint_24 CHECK ((("time" >= '2026-02-14 19:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 20:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_24_chunk OWNER TO energy;

--
-- Name: _hyper_2_25_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_25_chunk (
    CONSTRAINT constraint_25 CHECK ((("time" >= '2026-02-14 20:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 21:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_25_chunk OWNER TO energy;

--
-- Name: _hyper_2_26_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_26_chunk (
    CONSTRAINT constraint_26 CHECK ((("time" >= '2026-02-14 21:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 22:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_26_chunk OWNER TO energy;

--
-- Name: _hyper_2_27_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_27_chunk (
    CONSTRAINT constraint_27 CHECK ((("time" >= '2026-02-14 22:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 23:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_27_chunk OWNER TO energy;

--
-- Name: _hyper_2_2_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_2_chunk (
    CONSTRAINT constraint_2 CHECK ((("time" >= '2026-02-13 21:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-13 22:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_2_chunk OWNER TO energy;

--
-- Name: _hyper_2_3_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_3_chunk (
    CONSTRAINT constraint_3 CHECK ((("time" >= '2026-02-13 22:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-13 23:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_3_chunk OWNER TO energy;

--
-- Name: _hyper_2_4_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_4_chunk (
    CONSTRAINT constraint_4 CHECK ((("time" >= '2026-02-13 23:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 00:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_4_chunk OWNER TO energy;

--
-- Name: _hyper_2_5_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_5_chunk (
    CONSTRAINT constraint_5 CHECK ((("time" >= '2026-02-14 00:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 01:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_5_chunk OWNER TO energy;

--
-- Name: _hyper_2_6_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_6_chunk (
    CONSTRAINT constraint_6 CHECK ((("time" >= '2026-02-14 01:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 02:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_6_chunk OWNER TO energy;

--
-- Name: _hyper_2_7_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_7_chunk (
    CONSTRAINT constraint_7 CHECK ((("time" >= '2026-02-14 02:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 03:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_7_chunk OWNER TO energy;

--
-- Name: _hyper_2_8_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_8_chunk (
    CONSTRAINT constraint_8 CHECK ((("time" >= '2026-02-14 03:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 04:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_8_chunk OWNER TO energy;

--
-- Name: _hyper_2_9_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_2_9_chunk (
    CONSTRAINT constraint_9 CHECK ((("time" >= '2026-02-14 04:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-14 05:00:00+00'::timestamp with time zone)))
)
INHERITS (public.power_readings);


ALTER TABLE _timescaledb_internal._hyper_2_9_chunk OWNER TO energy;

--
-- Name: system_events; Type: TABLE; Schema: public; Owner: energy
--

CREATE TABLE public.system_events (
    "time" timestamp with time zone DEFAULT now() NOT NULL,
    source_type text NOT NULL,
    source_id integer,
    event_type text NOT NULL,
    severity text NOT NULL,
    message text,
    duration_sec integer
);


ALTER TABLE public.system_events OWNER TO energy;

--
-- Name: _hyper_5_35_chunk; Type: TABLE; Schema: _timescaledb_internal; Owner: energy
--

CREATE TABLE _timescaledb_internal._hyper_5_35_chunk (
    CONSTRAINT constraint_35 CHECK ((("time" >= '2026-02-12 00:00:00+00'::timestamp with time zone) AND ("time" < '2026-02-19 00:00:00+00'::timestamp with time zone)))
)
INHERITS (public.system_events);


ALTER TABLE _timescaledb_internal._hyper_5_35_chunk OWNER TO energy;

--
-- Name: app_settings; Type: TABLE; Schema: public; Owner: energy
--

CREATE TABLE public.app_settings (
    key character varying(50) NOT NULL,
    value text NOT NULL,
    updated_at timestamp with time zone DEFAULT now()
);


ALTER TABLE public.app_settings OWNER TO energy;

--
-- Name: meter_group_members; Type: TABLE; Schema: public; Owner: energy
--

CREATE TABLE public.meter_group_members (
    group_id integer NOT NULL,
    meter_id integer NOT NULL
);


ALTER TABLE public.meter_group_members OWNER TO energy;

--
-- Name: meter_groups; Type: TABLE; Schema: public; Owner: energy
--

CREATE TABLE public.meter_groups (
    id integer NOT NULL,
    name character varying(50) NOT NULL,
    created_at timestamp with time zone DEFAULT now()
);


ALTER TABLE public.meter_groups OWNER TO energy;

--
-- Name: meter_groups_id_seq; Type: SEQUENCE; Schema: public; Owner: energy
--

CREATE SEQUENCE public.meter_groups_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.meter_groups_id_seq OWNER TO energy;

--
-- Name: meter_groups_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: energy
--

ALTER SEQUENCE public.meter_groups_id_seq OWNED BY public.meter_groups.id;


--
-- Name: meters_config; Type: TABLE; Schema: public; Owner: energy
--

CREATE TABLE public.meters_config (
    id integer NOT NULL,
    ip_address inet NOT NULL,
    name character varying(50) NOT NULL,
    location character varying(100),
    contracted_power_kw numeric(10,2) NOT NULL,
    modbus_unit_id integer DEFAULT 1,
    modbus_port integer DEFAULT 502,
    is_active boolean DEFAULT true,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    last_seen timestamp with time zone,
    last_error text
);


ALTER TABLE public.meters_config OWNER TO energy;

--
-- Name: meters_config_id_seq; Type: SEQUENCE; Schema: public; Owner: energy
--

CREATE SEQUENCE public.meters_config_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.meters_config_id_seq OWNER TO energy;

--
-- Name: meters_config_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: energy
--

ALTER SEQUENCE public.meters_config_id_seq OWNED BY public.meters_config.id;


--
-- Name: power_guard_alerts; Type: TABLE; Schema: public; Owner: energy
--

CREATE TABLE public.power_guard_alerts (
    id integer NOT NULL,
    "time" timestamp with time zone DEFAULT now() NOT NULL,
    meter_id integer,
    meter_name character varying(50),
    current_power_kw double precision NOT NULL,
    forecast_energy_kwh double precision NOT NULL,
    contracted_limit_kw double precision NOT NULL,
    time_remaining_seconds integer,
    alert_type character varying(20) NOT NULL,
    notified_email boolean DEFAULT false,
    notified_telegram boolean DEFAULT false,
    acknowledged boolean DEFAULT false,
    acknowledged_at timestamp with time zone,
    acknowledged_by character varying(100),
    CONSTRAINT power_guard_alerts_alert_type_check CHECK (((alert_type)::text = ANY ((ARRAY['WARNING'::character varying, 'CRITICAL'::character varying])::text[])))
);


ALTER TABLE public.power_guard_alerts OWNER TO energy;

--
-- Name: power_guard_alerts_id_seq; Type: SEQUENCE; Schema: public; Owner: energy
--

CREATE SEQUENCE public.power_guard_alerts_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.power_guard_alerts_id_seq OWNER TO energy;

--
-- Name: power_guard_alerts_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: energy
--

ALTER SEQUENCE public.power_guard_alerts_id_seq OWNED BY public.power_guard_alerts.id;


--
-- Name: users; Type: TABLE; Schema: public; Owner: energy
--

CREATE TABLE public.users (
    id integer NOT NULL,
    username character varying(50) NOT NULL,
    hashed_password character varying(255) NOT NULL,
    full_name character varying(100),
    role character varying(20) DEFAULT 'observer'::character varying NOT NULL,
    is_active boolean DEFAULT true,
    created_at timestamp with time zone DEFAULT now(),
    last_login timestamp with time zone,
    CONSTRAINT users_role_check CHECK (((role)::text = ANY ((ARRAY['admin'::character varying, 'observer'::character varying])::text[])))
);


ALTER TABLE public.users OWNER TO energy;

--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: energy
--

CREATE SEQUENCE public.users_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.users_id_seq OWNER TO energy;

--
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: energy
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- Name: v_15min_power_profile; Type: VIEW; Schema: public; Owner: energy
--

CREATE VIEW public.v_15min_power_profile AS
 SELECT m."time",
    mc.name,
    mc.location,
    m.avg_power_15min_kw,
    mc.contracted_power_kw AS limit_kw,
    round((((m.avg_power_15min_kw / (NULLIF(mc.contracted_power_kw, (0)::numeric))::double precision) * (100)::double precision))::numeric, 1) AS usage_percent
   FROM (public.measurements m
     JOIN public.meters_config mc ON ((m.meter_id = mc.id)))
  ORDER BY m."time" DESC, mc.name;


ALTER VIEW public.v_15min_power_profile OWNER TO energy;

--
-- Name: v_daily_energy_cost; Type: VIEW; Schema: public; Owner: energy
--

CREATE VIEW public.v_daily_energy_cost AS
 WITH daily_energy AS (
         SELECT public.time_bucket('1 day'::interval, measurements."time") AS day,
            measurements.meter_id,
            (max(measurements.active_energy_import_kwh) - min(measurements.active_energy_import_kwh)) AS daily_kwh,
            (max(measurements.reactive_energy_ind_kvarh) - min(measurements.reactive_energy_ind_kvarh)) AS daily_kvarh_ind,
            (max(measurements.reactive_energy_cap_kvarh) - min(measurements.reactive_energy_cap_kvarh)) AS daily_kvarh_cap
           FROM public.measurements
          GROUP BY (public.time_bucket('1 day'::interval, measurements."time")), measurements.meter_id
        )
 SELECT de.day,
    mc.name,
    mc.location,
    round((de.daily_kwh)::numeric, 2) AS energy_kwh,
    round((de.daily_kvarh_ind)::numeric, 2) AS reactive_ind_kvarh,
    round((de.daily_kvarh_cap)::numeric, 2) AS reactive_cap_kvarh,
    round(((de.daily_kwh * (0.85)::double precision))::numeric, 2) AS estimated_cost_pln
   FROM (daily_energy de
     JOIN public.meters_config mc ON ((de.meter_id = mc.id)))
  ORDER BY de.day DESC, mc.name;


ALTER VIEW public.v_daily_energy_cost OWNER TO energy;

--
-- Name: v_live_status; Type: VIEW; Schema: public; Owner: energy
--

CREATE VIEW public.v_live_status AS
 SELECT mc.id AS meter_id,
    mc.name,
    (mc.ip_address)::text AS ip_address,
    mc.location,
    mc.contracted_power_kw AS limit_kw,
    COALESCE(latest.active_power_kw, (0)::double precision) AS current_power_kw,
    latest."time" AS last_reading_time,
    round((((COALESCE(latest.active_power_kw, (0)::double precision) / (NULLIF(mc.contracted_power_kw, (0)::numeric))::double precision) * (100)::double precision))::numeric, 1) AS usage_percent,
        CASE
            WHEN (latest.active_power_kw IS NULL) THEN 'OFFLINE'::text
            WHEN (latest."time" < (now() - '00:02:00'::interval)) THEN 'STALE'::text
            WHEN ((latest.active_power_kw / (NULLIF(mc.contracted_power_kw, (0)::numeric))::double precision) > (0.95)::double precision) THEN 'CRITICAL'::text
            WHEN ((latest.active_power_kw / (NULLIF(mc.contracted_power_kw, (0)::numeric))::double precision) > (0.90)::double precision) THEN 'WARNING'::text
            ELSE 'OK'::text
        END AS status
   FROM (public.meters_config mc
     LEFT JOIN LATERAL ( SELECT pr.active_power_kw,
            pr."time"
           FROM public.power_readings pr
          WHERE (pr.meter_id = mc.id)
          ORDER BY pr."time" DESC
         LIMIT 1) latest ON (true))
  WHERE (mc.is_active = true)
  ORDER BY mc.name;


ALTER VIEW public.v_live_status OWNER TO energy;

--
-- Name: v_recent_alerts; Type: VIEW; Schema: public; Owner: energy
--

CREATE VIEW public.v_recent_alerts AS
 SELECT id,
    "time",
    meter_name,
    current_power_kw,
    forecast_energy_kwh,
    contracted_limit_kw,
    alert_type,
        CASE
            WHEN (notified_email AND notified_telegram) THEN 'ALL'::text
            WHEN notified_email THEN 'EMAIL'::text
            WHEN notified_telegram THEN 'TELEGRAM'::text
            ELSE 'NONE'::text
        END AS notification_status,
    acknowledged
   FROM public.power_guard_alerts
  WHERE ("time" > (now() - '7 days'::interval))
  ORDER BY "time" DESC;


ALTER VIEW public.v_recent_alerts OWNER TO energy;

--
-- Name: _hyper_2_10_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_10_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_11_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_11_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_12_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_12_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_13_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_13_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_14_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_14_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_15_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_15_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_16_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_16_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_17_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_17_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_18_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_18_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_19_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_19_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_20_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_20_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_21_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_21_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_22_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_22_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_23_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_23_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_24_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_24_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_25_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_25_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_26_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_26_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_27_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_27_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_2_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_2_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_3_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_3_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_4_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_4_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_5_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_5_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_6_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_6_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_7_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_7_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_8_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_8_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_2_9_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_9_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: _hyper_5_35_chunk time; Type: DEFAULT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_5_35_chunk ALTER COLUMN "time" SET DEFAULT now();


--
-- Name: meter_groups id; Type: DEFAULT; Schema: public; Owner: energy
--

ALTER TABLE ONLY public.meter_groups ALTER COLUMN id SET DEFAULT nextval('public.meter_groups_id_seq'::regclass);


--
-- Name: meters_config id; Type: DEFAULT; Schema: public; Owner: energy
--

ALTER TABLE ONLY public.meters_config ALTER COLUMN id SET DEFAULT nextval('public.meters_config_id_seq'::regclass);


--
-- Name: power_guard_alerts id; Type: DEFAULT; Schema: public; Owner: energy
--

ALTER TABLE ONLY public.power_guard_alerts ALTER COLUMN id SET DEFAULT nextval('public.power_guard_alerts_id_seq'::regclass);


--
-- Name: users id; Type: DEFAULT; Schema: public; Owner: energy
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- Data for Name: hypertable; Type: TABLE DATA; Schema: _timescaledb_catalog; Owner: energy
--

COPY _timescaledb_catalog.hypertable (id, schema_name, table_name, associated_schema_name, associated_table_prefix, num_dimensions, chunk_sizing_func_schema, chunk_sizing_func_name, chunk_target_size, compression_state, compressed_hypertable_id, status) FROM stdin;
1	public	measurements	_timescaledb_internal	_hyper_1	1	_timescaledb_functions	calculate_chunk_interval	0	0	\N	0
2	public	power_readings	_timescaledb_internal	_hyper_2	1	_timescaledb_functions	calculate_chunk_interval	0	0	\N	0
5	public	system_events	_timescaledb_internal	_hyper_5	1	_timescaledb_functions	calculate_chunk_interval	0	0	\N	0
\.


--
-- Data for Name: bgw_job; Type: TABLE DATA; Schema: _timescaledb_catalog; Owner: energy
--

COPY _timescaledb_catalog.bgw_job (id, application_name, schedule_interval, max_runtime, max_retries, retry_period, proc_schema, proc_name, owner, scheduled, fixed_schedule, initial_start, hypertable_id, config, check_schema, check_name, timezone) FROM stdin;
1000	Retention Policy [1000]	1 day	00:05:00	-1	00:05:00	_timescaledb_functions	policy_retention	energy	t	f	\N	2	{"drop_after": "30 days", "hypertable_id": 2}	_timescaledb_functions	policy_retention_check	\N
1001	Retention Policy [1001]	1 day	00:05:00	-1	00:05:00	_timescaledb_functions	policy_retention	energy	t	f	\N	1	{"drop_after": "5 years", "hypertable_id": 1}	_timescaledb_functions	policy_retention_check	\N
\.


--
-- Data for Name: chunk; Type: TABLE DATA; Schema: _timescaledb_catalog; Owner: energy
--

COPY _timescaledb_catalog.chunk (id, hypertable_id, schema_name, table_name, compressed_chunk_id, dropped, status, osm_chunk, creation_time) FROM stdin;
1	1	_timescaledb_internal	_hyper_1_1_chunk	\N	f	0	f	2026-02-14 21:00:32.283215+00
2	2	_timescaledb_internal	_hyper_2_2_chunk	\N	f	0	f	2026-02-14 21:00:32.436392+00
3	2	_timescaledb_internal	_hyper_2_3_chunk	\N	f	0	f	2026-02-14 21:00:32.487034+00
4	2	_timescaledb_internal	_hyper_2_4_chunk	\N	f	0	f	2026-02-14 21:00:32.51453+00
5	2	_timescaledb_internal	_hyper_2_5_chunk	\N	f	0	f	2026-02-14 21:00:32.534987+00
6	2	_timescaledb_internal	_hyper_2_6_chunk	\N	f	0	f	2026-02-14 21:00:32.554562+00
7	2	_timescaledb_internal	_hyper_2_7_chunk	\N	f	0	f	2026-02-14 21:00:32.576928+00
8	2	_timescaledb_internal	_hyper_2_8_chunk	\N	f	0	f	2026-02-14 21:00:32.597259+00
9	2	_timescaledb_internal	_hyper_2_9_chunk	\N	f	0	f	2026-02-14 21:00:32.617367+00
10	2	_timescaledb_internal	_hyper_2_10_chunk	\N	f	0	f	2026-02-14 21:00:32.638235+00
11	2	_timescaledb_internal	_hyper_2_11_chunk	\N	f	0	f	2026-02-14 21:00:32.659951+00
12	2	_timescaledb_internal	_hyper_2_12_chunk	\N	f	0	f	2026-02-14 21:00:32.682008+00
13	2	_timescaledb_internal	_hyper_2_13_chunk	\N	f	0	f	2026-02-14 21:00:32.705664+00
14	2	_timescaledb_internal	_hyper_2_14_chunk	\N	f	0	f	2026-02-14 21:00:32.732497+00
15	2	_timescaledb_internal	_hyper_2_15_chunk	\N	f	0	f	2026-02-14 21:00:32.759854+00
16	2	_timescaledb_internal	_hyper_2_16_chunk	\N	f	0	f	2026-02-14 21:00:32.786271+00
17	2	_timescaledb_internal	_hyper_2_17_chunk	\N	f	0	f	2026-02-14 21:00:32.813271+00
18	2	_timescaledb_internal	_hyper_2_18_chunk	\N	f	0	f	2026-02-14 21:00:32.843262+00
19	2	_timescaledb_internal	_hyper_2_19_chunk	\N	f	0	f	2026-02-14 21:00:32.907919+00
20	2	_timescaledb_internal	_hyper_2_20_chunk	\N	f	0	f	2026-02-14 21:00:32.969539+00
21	2	_timescaledb_internal	_hyper_2_21_chunk	\N	f	0	f	2026-02-14 21:00:33.00793+00
22	2	_timescaledb_internal	_hyper_2_22_chunk	\N	f	0	f	2026-02-14 21:00:33.03072+00
23	2	_timescaledb_internal	_hyper_2_23_chunk	\N	f	0	f	2026-02-14 21:00:33.053521+00
24	2	_timescaledb_internal	_hyper_2_24_chunk	\N	f	0	f	2026-02-14 21:00:33.076179+00
25	2	_timescaledb_internal	_hyper_2_25_chunk	\N	f	0	f	2026-02-14 21:00:33.099347+00
26	2	_timescaledb_internal	_hyper_2_26_chunk	\N	f	0	f	2026-02-14 21:00:33.122302+00
27	2	_timescaledb_internal	_hyper_2_27_chunk	\N	f	0	f	2026-02-14 22:06:06.357535+00
35	5	_timescaledb_internal	_hyper_5_35_chunk	\N	f	0	f	2026-02-14 22:35:57.140637+00
\.


--
-- Data for Name: chunk_column_stats; Type: TABLE DATA; Schema: _timescaledb_catalog; Owner: energy
--

COPY _timescaledb_catalog.chunk_column_stats (id, hypertable_id, chunk_id, column_name, range_start, range_end, valid) FROM stdin;
\.


--
-- Data for Name: dimension; Type: TABLE DATA; Schema: _timescaledb_catalog; Owner: energy
--

COPY _timescaledb_catalog.dimension (id, hypertable_id, column_name, column_type, aligned, num_slices, partitioning_func_schema, partitioning_func, interval_length, compress_interval_length, integer_now_func_schema, integer_now_func) FROM stdin;
1	1	time	timestamp with time zone	t	\N	\N	\N	604800000000	\N	\N	\N
2	2	time	timestamp with time zone	t	\N	\N	\N	3600000000	\N	\N	\N
5	5	time	timestamp with time zone	t	\N	\N	\N	604800000000	\N	\N	\N
\.


--
-- Data for Name: dimension_slice; Type: TABLE DATA; Schema: _timescaledb_catalog; Owner: energy
--

COPY _timescaledb_catalog.dimension_slice (id, dimension_id, range_start, range_end) FROM stdin;
1	1	1770854400000000	1771459200000000
2	2	1771016400000000	1771020000000000
3	2	1771020000000000	1771023600000000
4	2	1771023600000000	1771027200000000
5	2	1771027200000000	1771030800000000
6	2	1771030800000000	1771034400000000
7	2	1771034400000000	1771038000000000
8	2	1771038000000000	1771041600000000
9	2	1771041600000000	1771045200000000
10	2	1771045200000000	1771048800000000
11	2	1771048800000000	1771052400000000
12	2	1771052400000000	1771056000000000
13	2	1771056000000000	1771059600000000
14	2	1771059600000000	1771063200000000
15	2	1771063200000000	1771066800000000
16	2	1771066800000000	1771070400000000
17	2	1771070400000000	1771074000000000
18	2	1771074000000000	1771077600000000
19	2	1771077600000000	1771081200000000
20	2	1771081200000000	1771084800000000
21	2	1771084800000000	1771088400000000
22	2	1771088400000000	1771092000000000
23	2	1771092000000000	1771095600000000
24	2	1771095600000000	1771099200000000
25	2	1771099200000000	1771102800000000
26	2	1771102800000000	1771106400000000
27	2	1771106400000000	1771110000000000
35	5	1770854400000000	1771459200000000
\.


--
-- Data for Name: chunk_constraint; Type: TABLE DATA; Schema: _timescaledb_catalog; Owner: energy
--

COPY _timescaledb_catalog.chunk_constraint (chunk_id, dimension_slice_id, constraint_name, hypertable_constraint_name) FROM stdin;
1	1	constraint_1	\N
1	\N	1_1_measurements_meter_id_fkey	measurements_meter_id_fkey
1	\N	1_2_measurements_pkey	measurements_pkey
2	2	constraint_2	\N
2	\N	2_3_power_readings_meter_id_fkey	power_readings_meter_id_fkey
2	\N	2_4_power_readings_pkey	power_readings_pkey
3	3	constraint_3	\N
3	\N	3_5_power_readings_meter_id_fkey	power_readings_meter_id_fkey
3	\N	3_6_power_readings_pkey	power_readings_pkey
4	4	constraint_4	\N
4	\N	4_7_power_readings_meter_id_fkey	power_readings_meter_id_fkey
4	\N	4_8_power_readings_pkey	power_readings_pkey
5	5	constraint_5	\N
5	\N	5_9_power_readings_meter_id_fkey	power_readings_meter_id_fkey
5	\N	5_10_power_readings_pkey	power_readings_pkey
6	6	constraint_6	\N
6	\N	6_11_power_readings_meter_id_fkey	power_readings_meter_id_fkey
6	\N	6_12_power_readings_pkey	power_readings_pkey
7	7	constraint_7	\N
7	\N	7_13_power_readings_meter_id_fkey	power_readings_meter_id_fkey
7	\N	7_14_power_readings_pkey	power_readings_pkey
8	8	constraint_8	\N
8	\N	8_15_power_readings_meter_id_fkey	power_readings_meter_id_fkey
8	\N	8_16_power_readings_pkey	power_readings_pkey
9	9	constraint_9	\N
9	\N	9_17_power_readings_meter_id_fkey	power_readings_meter_id_fkey
9	\N	9_18_power_readings_pkey	power_readings_pkey
10	10	constraint_10	\N
10	\N	10_19_power_readings_meter_id_fkey	power_readings_meter_id_fkey
10	\N	10_20_power_readings_pkey	power_readings_pkey
11	11	constraint_11	\N
11	\N	11_21_power_readings_meter_id_fkey	power_readings_meter_id_fkey
11	\N	11_22_power_readings_pkey	power_readings_pkey
12	12	constraint_12	\N
12	\N	12_23_power_readings_meter_id_fkey	power_readings_meter_id_fkey
12	\N	12_24_power_readings_pkey	power_readings_pkey
13	13	constraint_13	\N
13	\N	13_25_power_readings_meter_id_fkey	power_readings_meter_id_fkey
13	\N	13_26_power_readings_pkey	power_readings_pkey
14	14	constraint_14	\N
14	\N	14_27_power_readings_meter_id_fkey	power_readings_meter_id_fkey
14	\N	14_28_power_readings_pkey	power_readings_pkey
15	15	constraint_15	\N
15	\N	15_29_power_readings_meter_id_fkey	power_readings_meter_id_fkey
15	\N	15_30_power_readings_pkey	power_readings_pkey
16	16	constraint_16	\N
16	\N	16_31_power_readings_meter_id_fkey	power_readings_meter_id_fkey
16	\N	16_32_power_readings_pkey	power_readings_pkey
17	17	constraint_17	\N
17	\N	17_33_power_readings_meter_id_fkey	power_readings_meter_id_fkey
17	\N	17_34_power_readings_pkey	power_readings_pkey
18	18	constraint_18	\N
18	\N	18_35_power_readings_meter_id_fkey	power_readings_meter_id_fkey
18	\N	18_36_power_readings_pkey	power_readings_pkey
19	19	constraint_19	\N
19	\N	19_37_power_readings_meter_id_fkey	power_readings_meter_id_fkey
19	\N	19_38_power_readings_pkey	power_readings_pkey
20	20	constraint_20	\N
20	\N	20_39_power_readings_meter_id_fkey	power_readings_meter_id_fkey
20	\N	20_40_power_readings_pkey	power_readings_pkey
21	21	constraint_21	\N
21	\N	21_41_power_readings_meter_id_fkey	power_readings_meter_id_fkey
21	\N	21_42_power_readings_pkey	power_readings_pkey
22	22	constraint_22	\N
22	\N	22_43_power_readings_meter_id_fkey	power_readings_meter_id_fkey
22	\N	22_44_power_readings_pkey	power_readings_pkey
23	23	constraint_23	\N
23	\N	23_45_power_readings_meter_id_fkey	power_readings_meter_id_fkey
23	\N	23_46_power_readings_pkey	power_readings_pkey
24	24	constraint_24	\N
24	\N	24_47_power_readings_meter_id_fkey	power_readings_meter_id_fkey
24	\N	24_48_power_readings_pkey	power_readings_pkey
25	25	constraint_25	\N
25	\N	25_49_power_readings_meter_id_fkey	power_readings_meter_id_fkey
25	\N	25_50_power_readings_pkey	power_readings_pkey
26	26	constraint_26	\N
26	\N	26_51_power_readings_meter_id_fkey	power_readings_meter_id_fkey
26	\N	26_52_power_readings_pkey	power_readings_pkey
27	27	constraint_27	\N
27	\N	27_53_power_readings_meter_id_fkey	power_readings_meter_id_fkey
27	\N	27_54_power_readings_pkey	power_readings_pkey
35	35	constraint_35	\N
\.


--
-- Data for Name: compression_chunk_size; Type: TABLE DATA; Schema: _timescaledb_catalog; Owner: energy
--

COPY _timescaledb_catalog.compression_chunk_size (chunk_id, compressed_chunk_id, uncompressed_heap_size, uncompressed_toast_size, uncompressed_index_size, compressed_heap_size, compressed_toast_size, compressed_index_size, numrows_pre_compression, numrows_post_compression, numrows_frozen_immediately) FROM stdin;
\.


--
-- Data for Name: compression_settings; Type: TABLE DATA; Schema: _timescaledb_catalog; Owner: energy
--

COPY _timescaledb_catalog.compression_settings (relid, compress_relid, segmentby, orderby, orderby_desc, orderby_nullsfirst, index) FROM stdin;
\.


--
-- Data for Name: continuous_agg; Type: TABLE DATA; Schema: _timescaledb_catalog; Owner: energy
--

COPY _timescaledb_catalog.continuous_agg (mat_hypertable_id, raw_hypertable_id, parent_mat_hypertable_id, user_view_schema, user_view_name, partial_view_schema, partial_view_name, direct_view_schema, direct_view_name, materialized_only) FROM stdin;
\.


--
-- Data for Name: continuous_agg_migrate_plan; Type: TABLE DATA; Schema: _timescaledb_catalog; Owner: energy
--

COPY _timescaledb_catalog.continuous_agg_migrate_plan (mat_hypertable_id, start_ts, end_ts, user_view_definition) FROM stdin;
\.


--
-- Data for Name: continuous_agg_migrate_plan_step; Type: TABLE DATA; Schema: _timescaledb_catalog; Owner: energy
--

COPY _timescaledb_catalog.continuous_agg_migrate_plan_step (mat_hypertable_id, step_id, status, start_ts, end_ts, type, config) FROM stdin;
\.


--
-- Data for Name: continuous_aggs_bucket_function; Type: TABLE DATA; Schema: _timescaledb_catalog; Owner: energy
--

COPY _timescaledb_catalog.continuous_aggs_bucket_function (mat_hypertable_id, bucket_func, bucket_width, bucket_origin, bucket_offset, bucket_timezone, bucket_fixed_width) FROM stdin;
\.


--
-- Data for Name: continuous_aggs_hypertable_invalidation_log; Type: TABLE DATA; Schema: _timescaledb_catalog; Owner: energy
--

COPY _timescaledb_catalog.continuous_aggs_hypertable_invalidation_log (hypertable_id, lowest_modified_value, greatest_modified_value) FROM stdin;
\.


--
-- Data for Name: continuous_aggs_invalidation_threshold; Type: TABLE DATA; Schema: _timescaledb_catalog; Owner: energy
--

COPY _timescaledb_catalog.continuous_aggs_invalidation_threshold (hypertable_id, watermark) FROM stdin;
\.


--
-- Data for Name: continuous_aggs_materialization_invalidation_log; Type: TABLE DATA; Schema: _timescaledb_catalog; Owner: energy
--

COPY _timescaledb_catalog.continuous_aggs_materialization_invalidation_log (materialization_id, lowest_modified_value, greatest_modified_value) FROM stdin;
\.


--
-- Data for Name: continuous_aggs_materialization_ranges; Type: TABLE DATA; Schema: _timescaledb_catalog; Owner: energy
--

COPY _timescaledb_catalog.continuous_aggs_materialization_ranges (materialization_id, lowest_modified_value, greatest_modified_value) FROM stdin;
\.


--
-- Data for Name: continuous_aggs_watermark; Type: TABLE DATA; Schema: _timescaledb_catalog; Owner: energy
--

COPY _timescaledb_catalog.continuous_aggs_watermark (mat_hypertable_id, watermark) FROM stdin;
\.


--
-- Data for Name: metadata; Type: TABLE DATA; Schema: _timescaledb_catalog; Owner: energy
--

COPY _timescaledb_catalog.metadata (key, value, include_in_telemetry) FROM stdin;
install_timestamp	2026-02-14 20:14:48.699631+00	t
timescaledb_version	2.25.0	f
exported_uuid	82e4334d-1b5a-4b98-af60-7d8998d077ff	t
\.


--
-- Data for Name: tablespace; Type: TABLE DATA; Schema: _timescaledb_catalog; Owner: energy
--

COPY _timescaledb_catalog.tablespace (id, hypertable_id, tablespace_name) FROM stdin;
\.


--
-- Data for Name: _hyper_1_1_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_1_1_chunk ("time", meter_id, active_energy_import_kwh, reactive_energy_ind_kvarh, reactive_energy_cap_kvarh, avg_power_15min_kw, max_power_15min_kw) FROM stdin;
2026-02-13 21:00:00+00	1	12447.278017494502	1244.7278017494502	622.3639008747251	139.1887684283615	\N
2026-02-13 21:15:00+00	1	12480.157441357052	1248.0157441357053	624.0078720678526	131.51769545020363	\N
2026-02-13 21:30:00+00	1	12517.592398404844	1251.7592398404845	625.8796199202422	149.73982819116458	\N
2026-02-13 21:45:00+00	1	12550.290846247326	1255.0290846247326	627.5145423123663	130.79379136992503	\N
2026-02-13 22:00:00+00	1	12554.332461025791	1255.4332461025792	627.7166230512896	16.16645911386079	\N
2026-02-13 22:15:00+00	1	12558.41526147487	1255.841526147487	627.9207630737435	16.331201796312037	\N
2026-02-13 22:30:00+00	1	12562.485492669475	1256.2485492669475	628.1242746334738	16.280924778427373	\N
2026-02-13 22:45:00+00	1	12566.35560527162	1256.635560527162	628.317780263581	15.480450408576633	\N
2026-02-13 23:00:00+00	1	12570.114596221272	1257.0114596221274	628.5057298110637	15.035963798611515	\N
2026-02-13 23:15:00+00	1	12574.214246012361	1257.4214246012361	628.7107123006181	16.398599164359165	\N
2026-02-13 23:30:00+00	1	12577.804552411573	1257.7804552411574	628.8902276205787	14.36122559685037	\N
2026-02-13 23:45:00+00	1	12581.91576066729	1258.191576066729	629.0957880333646	16.44483302287317	\N
2026-02-14 00:00:00+00	1	12585.44593543631	1258.544593543631	629.2722967718155	14.120699076075715	\N
2026-02-14 00:15:00+00	1	12588.828651112113	1258.8828651112115	629.4414325556057	13.530862703214686	\N
2026-02-14 00:30:00+00	1	12592.743255229034	1259.2743255229034	629.6371627614517	15.658416467682482	\N
2026-02-14 00:45:00+00	1	12596.469300116873	1259.6469300116873	629.8234650058437	14.904179551352566	\N
2026-02-14 01:00:00+00	1	12600.17187631749	1260.017187631749	630.0085938158745	14.81030480247457	\N
2026-02-14 01:15:00+00	1	12604.24697746311	1260.424697746311	630.2123488731555	16.300404582478496	\N
2026-02-14 01:30:00+00	1	12607.801365338773	1260.7801365338773	630.3900682669387	14.217551502651906	\N
2026-02-14 01:45:00+00	1	12611.33779540514	1261.133779540514	630.566889770257	14.145720265464089	\N
2026-02-14 02:00:00+00	1	12615.360114772682	1261.5360114772684	630.7680057386342	16.08927747017302	\N
2026-02-14 02:15:00+00	1	12619.040384526756	1261.9040384526756	630.9520192263378	14.721079016291988	\N
2026-02-14 02:30:00+00	1	12623.162138375077	1262.3162138375078	631.1581069187539	16.487015393283624	\N
2026-02-14 02:45:00+00	1	12626.923971592754	1262.6923971592755	631.3461985796378	15.047332870708669	\N
2026-02-14 03:00:00+00	1	12630.343408802299	1263.03434088023	631.517170440115	13.677748838174837	\N
2026-02-14 03:15:00+00	1	12633.745664378299	1263.37456643783	631.687283218915	13.60902230400011	\N
2026-02-14 03:30:00+00	1	12637.651734187097	1263.7651734187098	631.8825867093549	15.624279235192054	\N
2026-02-14 03:45:00+00	1	12641.756135483447	1264.1756135483447	632.0878067741723	16.417605185401307	\N
2026-02-14 04:00:00+00	1	12645.283620602873	1264.5283620602875	632.2641810301437	14.109940477705608	\N
2026-02-14 04:15:00+00	1	12649.183363598468	1264.9183363598468	632.4591681799234	15.598971982378238	\N
2026-02-14 04:30:00+00	1	12652.88338935869	1265.2883389358692	632.6441694679346	14.800103040893136	\N
2026-02-14 04:45:00+00	1	12656.894987450412	1265.6894987450414	632.8447493725207	16.04639236688812	\N
2026-02-14 05:00:00+00	1	12660.814008513575	1266.0814008513576	633.0407004256788	15.676084252651242	\N
2026-02-14 05:15:00+00	1	12664.209836452874	1266.4209836452874	633.2104918226437	13.583311757196514	\N
2026-02-14 05:30:00+00	1	12668.323119295364	1266.8323119295364	633.4161559647682	16.453131369963373	\N
2026-02-14 05:45:00+00	1	12672.30966318064	1267.230966318064	633.615483159032	15.946175541106383	\N
2026-02-14 06:00:00+00	1	12707.111681751083	1270.7111681751085	635.3555840875542	139.20807428177034	\N
2026-02-14 06:15:00+00	1	12738.35654091572	1273.835654091572	636.917827045786	124.97943665854741	\N
2026-02-14 06:30:00+00	1	12771.406858387509	1277.1406858387509	638.5703429193754	132.20126988715634	\N
2026-02-14 06:45:00+00	1	12802.887698273775	1280.2887698273776	640.1443849136888	125.92335954506203	\N
2026-02-14 07:00:00+00	1	12834.053683902912	1283.4053683902912	641.7026841951456	124.66394251654685	\N
2026-02-14 07:15:00+00	1	12866.76065613427	1286.6760656134272	643.3380328067136	130.82788892543445	\N
2026-02-14 07:30:00+00	1	12896.907706769382	1289.6907706769382	644.8453853384691	120.58820254043913	\N
2026-02-14 07:45:00+00	1	12932.412411663077	1293.2412411663079	646.6206205831539	142.01881957478236	\N
2026-02-14 08:00:00+00	1	12961.938877051072	1296.1938877051073	648.0969438525536	118.10586155198283	\N
2026-02-14 08:15:00+00	1	12995.423928980286	1299.5423928980288	649.7711964490144	133.94020771685814	\N
2026-02-14 08:30:00+00	1	13029.775881993546	1302.9775881993546	651.4887940996773	137.40781205303995	\N
2026-02-14 08:45:00+00	1	13065.717103157556	1306.5717103157558	653.2858551578779	143.76488465603842	\N
2026-02-14 09:00:00+00	1	13100.085137641301	1310.0085137641302	655.0042568820651	137.4721379349791	\N
2026-02-14 09:15:00+00	1	13137.506910953312	1313.7506910953314	656.8753455476657	149.68709324804175	\N
2026-02-14 09:30:00+00	1	13170.810577474687	1317.0810577474688	658.5405288737344	133.21466608549764	\N
2026-02-14 09:45:00+00	1	13200.39257169567	1320.039257169567	660.0196285847835	118.3279768839266	\N
2026-02-14 10:00:00+00	1	13232.59503755859	1323.2595037558592	661.6297518779296	128.80986345168466	\N
2026-02-14 10:15:00+00	1	13267.04871319166	1326.7048713191662	663.3524356595831	137.81470253227673	\N
2026-02-14 10:30:00+00	1	13296.244337777822	1329.6244337777823	664.8122168888912	116.78249834465117	\N
2026-02-14 10:45:00+00	1	13325.141897398744	1332.5141897398744	666.2570948699372	115.59023848368871	\N
2026-02-14 11:00:00+00	1	13359.77564012213	1335.9775640122132	667.9887820061066	138.5349708935434	\N
2026-02-14 11:15:00+00	1	13391.430413715698	1339.1430413715698	669.5715206857849	126.6190943742663	\N
2026-02-14 11:30:00+00	1	13423.900323003412	1342.3900323003413	671.1950161501707	129.87963715085712	\N
2026-02-14 11:45:00+00	1	13461.61373195506	1346.161373195506	673.080686597753	150.85363580659381	\N
2026-02-14 12:00:00+00	1	13495.975767547325	1349.5975767547325	674.7987883773662	137.448142369057	\N
2026-02-14 12:15:00+00	1	13527.254756071034	1352.7254756071034	676.3627378035517	125.11595409483495	\N
2026-02-14 12:30:00+00	1	13559.013866150643	1355.9013866150644	677.9506933075322	127.03644031843284	\N
2026-02-14 12:45:00+00	1	13593.194538365391	1359.3194538365392	679.6597269182696	136.72268885899268	\N
2026-02-14 13:00:00+00	1	13625.207705039787	1362.5207705039788	681.2603852519894	128.0526666975839	\N
2026-02-14 13:15:00+00	1	13659.396433425218	1365.9396433425218	682.9698216712609	136.7549135417226	\N
2026-02-14 13:30:00+00	1	13692.650727483157	1369.2650727483158	684.6325363741579	133.01717623175765	\N
2026-02-14 13:45:00+00	1	13722.351809677115	1372.2351809677116	686.1175904838558	118.80432877583061	\N
2026-02-14 14:00:00+00	1	13752.485150941675	1375.2485150941675	687.6242575470837	120.53336505823789	\N
2026-02-14 14:15:00+00	1	13783.562871450227	1378.3562871450229	689.1781435725114	124.3108820342066	\N
2026-02-14 14:30:00+00	1	13814.69389698471	1381.469389698471	690.7346948492356	124.52410213793274	\N
2026-02-14 14:45:00+00	1	13845.640037783773	1384.5640037783774	692.2820018891887	123.78456319624895	\N
2026-02-14 15:00:00+00	1	13879.641335603339	1387.964133560334	693.982066780167	136.00519127826595	\N
2026-02-14 15:15:00+00	1	13909.668598667455	1390.9668598667456	695.4834299333728	120.10905225646279	\N
2026-02-14 15:30:00+00	1	13938.898454577411	1393.889845457741	696.9449227288706	116.91942363982241	\N
2026-02-14 15:45:00+00	1	13970.08977218646	1397.0089772186461	698.5044886093231	124.76527043619379	\N
2026-02-14 16:00:00+00	1	14002.538382681716	1400.2538382681716	700.1269191340858	129.79444198102075	\N
2026-02-14 16:15:00+00	1	14033.719632786015	1403.3719632786015	701.6859816393007	124.72500041719358	\N
2026-02-14 16:30:00+00	1	14066.082932696749	1406.608293269675	703.3041466348375	129.4531996429335	\N
2026-02-14 16:45:00+00	1	14096.575679835503	1409.6575679835505	704.8287839917753	121.97098855502115	\N
2026-02-14 17:00:00+00	1	14131.72590601621	1413.172590601621	706.5862953008105	140.6009047228326	\N
2026-02-14 17:15:00+00	1	14163.47570854786	1416.347570854786	708.173785427393	126.99921012659449	\N
2026-02-14 17:30:00+00	1	14198.988698248018	1419.898869824802	709.949434912401	142.05195880063812	\N
2026-02-14 17:45:00+00	1	14230.586728357895	1423.0586728357896	711.5293364178948	126.39212043950636	\N
2026-02-14 18:00:00+00	1	14263.754207186927	1426.3754207186928	713.1877103593464	132.6699153161244	\N
2026-02-14 18:15:00+00	1	14292.890257416735	1429.2890257416736	714.6445128708368	116.5442009192357	\N
2026-02-14 18:30:00+00	1	14326.876520378493	1432.6876520378494	716.3438260189247	135.94505184703536	\N
2026-02-14 18:45:00+00	1	14358.410607570391	1435.8410607570393	717.9205303785196	126.13634876759521	\N
2026-02-14 19:00:00+00	1	14387.560795651247	1438.7560795651248	719.3780397825624	116.60075232342092	\N
2026-02-14 19:15:00+00	1	14421.527281533292	1442.1527281533292	721.0763640766646	135.86594352818	\N
2026-02-14 19:30:00+00	1	14456.327726091342	1445.6327726091342	722.8163863045671	139.20177823219692	\N
2026-02-14 19:45:00+00	1	14486.048579173814	1448.6048579173814	724.3024289586907	118.88341232988853	\N
2026-02-14 20:00:00+00	1	14520.822373134355	1452.0822373134356	726.0411186567178	139.09517584216394	\N
2026-02-14 20:15:00+00	1	14551.40262512687	1455.140262512687	727.5701312563435	122.32100797006069	\N
2026-02-14 20:30:00+00	1	14583.410112228086	1458.3410112228087	729.1705056114043	128.02994840486562	\N
2026-02-14 20:45:00+00	1	14619.937754903125	1461.9937754903126	730.9968877451563	146.1105707001549	\N
2026-02-14 21:00:00+00	1	14653.700846067493	1465.3700846067495	732.6850423033748	135.05236465747092	\N
2026-02-13 21:00:00+00	2	12397.307370510383	1239.7307370510384	619.8653685255192	35.644357360175896	\N
2026-02-13 21:15:00+00	2	12406.203037392617	1240.6203037392618	620.3101518696309	35.582667528933236	\N
2026-02-13 21:30:00+00	2	12415.195678653528	1241.5195678653529	620.7597839326764	35.970565043641045	\N
2026-02-13 21:45:00+00	2	12423.428661705999	1242.3428661706	621.1714330853	32.931932209880976	\N
2026-02-13 22:00:00+00	2	12431.604041723556	1243.1604041723558	621.5802020861779	32.70152007023132	\N
2026-02-13 22:15:00+00	2	12439.730048137533	1243.9730048137535	621.9865024068768	32.504025655905686	\N
2026-02-13 22:30:00+00	2	12447.815498883043	1244.7815498883044	622.3907749441522	32.34180298203688	\N
2026-02-13 22:45:00+00	2	12456.27802229918	1245.6278022299182	622.8139011149591	33.85009366454955	\N
2026-02-13 23:00:00+00	2	12464.50563582819	1246.450563582819	623.2252817914095	32.910454116043276	\N
2026-02-13 23:15:00+00	2	12473.61884460594	1247.3618844605942	623.6809422302971	36.45283511100155	\N
2026-02-13 23:30:00+00	2	12482.319982140833	1248.2319982140834	624.1159991070417	34.80455013956576	\N
2026-02-13 23:45:00+00	2	12491.623632697341	1249.1623632697342	624.5811816348671	37.214602226032035	\N
2026-02-14 00:00:00+00	2	12501.111528447998	1250.1111528448	625.0555764224	37.951583002630116	\N
2026-02-14 00:15:00+00	2	12510.176012485394	1251.0176012485394	625.5088006242697	36.25793614957965	\N
2026-02-14 00:30:00+00	2	12518.682730611798	1251.86827306118	625.93413653059	34.02687250561569	\N
2026-02-14 00:45:00+00	2	12527.43446630464	1252.743446630464	626.371723315232	35.006942771370106	\N
2026-02-14 01:00:00+00	2	12535.711405370479	1253.571140537048	626.785570268524	33.10775626336153	\N
2026-02-14 01:15:00+00	2	12543.639744087117	1254.3639744087118	627.1819872043559	31.713354866548695	\N
2026-02-14 01:30:00+00	2	12552.223612759963	1255.2223612759963	627.6111806379981	34.33547469138455	\N
2026-02-14 01:45:00+00	2	12560.181325357777	1256.0181325357778	628.0090662678889	31.830850391254746	\N
2026-02-14 02:00:00+00	2	12568.302542554122	1256.8302542554122	628.4151271277061	32.48486878538002	\N
2026-02-14 02:15:00+00	2	12576.59944788335	1257.6599447883352	628.8299723941676	33.18762131691898	\N
2026-02-14 02:30:00+00	2	12585.165579758652	1258.5165579758652	629.2582789879326	34.26452750120663	\N
2026-02-14 02:45:00+00	2	12594.054728183712	1259.4054728183712	629.7027364091856	35.5565937002421	\N
2026-02-14 03:00:00+00	2	12602.272175348267	1260.2272175348269	630.1136087674134	32.869788658226085	\N
2026-02-14 03:15:00+00	2	12611.60644894925	1261.160644894925	630.5803224474625	37.33709440392631	\N
2026-02-14 03:30:00+00	2	12621.058728924492	1262.1058728924493	631.0529364462246	37.8091199009715	\N
2026-02-14 03:45:00+00	2	12629.184773005913	1262.9184773005913	631.4592386502957	32.50417632568386	\N
2026-02-14 04:00:00+00	2	12637.445063192696	1263.7445063192697	631.8722531596349	33.041160747130746	\N
2026-02-14 04:15:00+00	2	12646.80982796454	1264.6809827964541	632.3404913982271	37.45905908737809	\N
2026-02-14 04:30:00+00	2	12656.317599819673	1265.6317599819674	632.8158799909837	38.031087420530085	\N
2026-02-14 04:45:00+00	2	12664.664862611497	1266.4664862611498	633.2332431305749	33.38905116729772	\N
2026-02-14 05:00:00+00	2	12673.156817302779	1267.315681730278	633.657840865139	33.9678187651333	\N
2026-02-14 05:15:00+00	2	12681.03858180508	1268.103858180508	634.051929090254	31.5270580092003	\N
2026-02-14 05:30:00+00	2	12690.05631700271	1269.0056317002711	634.5028158501356	36.07094079052209	\N
2026-02-14 05:45:00+00	2	12698.232646995913	1269.8232646995914	634.9116323497957	32.70531997281158	\N
2026-02-14 06:00:00+00	2	12706.194576268284	1270.6194576268285	635.3097288134143	31.84771708948611	\N
2026-02-14 06:15:00+00	2	12714.308753615842	1271.4308753615842	635.7154376807921	32.456709390230706	\N
2026-02-14 06:30:00+00	2	12723.185605745199	1272.31856057452	636.15928028726	35.5074085174291	\N
2026-02-14 06:45:00+00	2	12732.064975761223	1273.2064975761223	636.6032487880611	35.51748006409834	\N
2026-02-14 07:00:00+00	2	12741.50658746114	1274.150658746114	637.075329373057	37.766446799665545	\N
2026-02-14 07:15:00+00	2	12749.850030844003	1274.9850030844004	637.4925015422002	33.373773531457054	\N
2026-02-14 07:30:00+00	2	12757.905200276675	1275.7905200276675	637.8952600138338	32.22067773068602	\N
2026-02-14 07:45:00+00	2	12766.169188037356	1276.6169188037356	638.3084594018678	33.055951042726605	\N
2026-02-14 08:00:00+00	2	12775.138946759389	1277.513894675939	638.7569473379695	35.87903488813075	\N
2026-02-14 08:15:00+00	2	12784.104728860315	1278.4104728860316	639.2052364430158	35.86312840370057	\N
2026-02-14 08:30:00+00	2	12793.381334781609	1279.338133478161	639.6690667390804	37.10642368517678	\N
2026-02-14 08:45:00+00	2	12801.910116375519	1280.191011637552	640.095505818776	34.115126375639484	\N
2026-02-14 09:00:00+00	2	12811.074860545616	1281.1074860545616	640.5537430272808	36.65897668038581	\N
2026-02-14 09:15:00+00	2	12819.485941685267	1281.9485941685268	640.9742970842634	33.6443245586043	\N
2026-02-14 09:30:00+00	2	12827.544798314191	1282.7544798314193	641.3772399157097	32.23542651570094	\N
2026-02-14 09:45:00+00	2	12835.717171942306	1283.5717171942306	641.7858585971153	32.689494512461934	\N
2026-02-14 10:00:00+00	2	12845.26877637197	1284.526877637197	642.2634388185985	38.20641771865759	\N
2026-02-14 10:15:00+00	2	12854.662562313935	1285.4662562313936	642.7331281156968	37.57514376786625	\N
2026-02-14 10:30:00+00	2	12864.21216217514	1286.421216217514	643.210608108757	38.19839944481793	\N
2026-02-14 10:45:00+00	2	12872.474710805049	1287.247471080505	643.6237355402525	33.05019451963738	\N
2026-02-14 11:00:00+00	2	12881.257462984773	1288.1257462984775	644.0628731492387	35.13100871889512	\N
2026-02-14 11:15:00+00	2	12889.14054030698	1288.914054030698	644.457027015349	31.53230928882813	\N
2026-02-14 11:30:00+00	2	12898.537072739424	1289.8537072739425	644.9268536369713	37.58612972977426	\N
2026-02-14 11:45:00+00	2	12907.574197677211	1290.7574197677213	645.3787098838607	36.148499751147405	\N
2026-02-14 12:00:00+00	2	12915.68614155619	1291.5686141556191	645.7843070778096	32.44777551591412	\N
2026-02-14 12:15:00+00	2	12924.39972658284	1292.4399726582842	646.2199863291421	34.8543401066002	\N
2026-02-14 12:30:00+00	2	12932.465448671008	1293.246544867101	646.6232724335505	32.262888352672164	\N
2026-02-14 12:45:00+00	2	12940.821023510547	1294.0821023510548	647.0410511755274	33.422299358155776	\N
2026-02-14 13:00:00+00	2	12949.573962900547	1294.957396290055	647.4786981450275	35.01175756000078	\N
2026-02-14 13:15:00+00	2	12958.461068963312	1295.8461068963313	647.9230534481657	35.54842425106096	\N
2026-02-14 13:30:00+00	2	12967.331795874512	1296.7331795874513	648.3665897937257	35.48290764479901	\N
2026-02-14 13:45:00+00	2	12976.83393169002	1297.683393169002	648.841696584501	38.00854326203196	\N
2026-02-14 14:00:00+00	2	12985.209193717921	1298.5209193717922	649.2604596858961	33.50104811160406	\N
2026-02-14 14:15:00+00	2	12993.852867443175	1299.3852867443175	649.6926433721587	34.57469490101316	\N
2026-02-14 14:30:00+00	2	13002.992356820914	1300.2992356820914	650.1496178410457	36.55795751095697	\N
2026-02-14 14:45:00+00	2	13011.156586386624	1301.1156586386624	650.5578293193312	32.65691826283915	\N
2026-02-14 15:00:00+00	2	13020.304172643195	1302.0304172643196	651.0152086321598	36.59034502628358	\N
2026-02-14 15:15:00+00	2	13029.928138698318	1302.992813869832	651.496406934916	38.49586422049614	\N
2026-02-14 15:30:00+00	2	13039.147639133562	1303.9147639133562	651.9573819566781	36.878001740973176	\N
2026-02-14 15:45:00+00	2	13048.758588642722	1304.8758588642722	652.4379294321361	38.44379803664363	\N
2026-02-14 16:00:00+00	2	13056.938000796834	1305.6938000796836	652.8469000398418	32.717648616443675	\N
2026-02-14 16:15:00+00	2	13065.507950352096	1306.5507950352096	653.2753975176048	34.27979822104896	\N
2026-02-14 16:30:00+00	2	13074.812782139596	1307.4812782139597	653.7406391069799	37.21932715000116	\N
2026-02-14 16:45:00+00	2	13083.009373908322	1308.3009373908324	654.1504686954162	32.786367074908895	\N
2026-02-14 17:00:00+00	2	13091.608136930454	1309.1608136930454	654.5804068465227	34.39505208852684	\N
2026-02-14 17:15:00+00	2	13100.228769004918	1310.0228769004918	655.0114384502459	34.48252829785593	\N
2026-02-14 17:30:00+00	2	13108.286326193724	1310.8286326193725	655.4143163096862	32.2302287552248	\N
2026-02-14 17:45:00+00	2	13116.903819320216	1311.6903819320216	655.8451909660108	34.46997250596788	\N
2026-02-14 18:00:00+00	2	13125.878724527456	1312.5878724527456	656.2939362263728	35.899620828964295	\N
2026-02-14 18:15:00+00	2	13134.38731081686	1313.438731081686	656.719365540843	34.03434515760888	\N
2026-02-14 18:30:00+00	2	13142.439168841034	1314.2439168841036	657.1219584420518	32.20743209670344	\N
2026-02-14 18:45:00+00	2	13152.053107520826	1315.2053107520826	657.6026553760413	38.45575471916609	\N
2026-02-14 19:00:00+00	2	13160.855608208027	1316.0855608208028	658.0427804104014	35.21000274880775	\N
2026-02-14 19:15:00+00	2	13168.922951638027	1316.8922951638028	658.4461475819014	32.269373720001845	\N
2026-02-14 19:30:00+00	2	13177.63007886493	1317.7630078864931	658.8815039432466	34.82850890761084	\N
2026-02-14 19:45:00+00	2	13187.067792250386	1318.7067792250386	659.3533896125193	37.75085354182719	\N
2026-02-14 20:00:00+00	2	13195.872022852105	1319.5872022852107	659.7936011426053	35.2169224068797	\N
2026-02-14 20:15:00+00	2	13204.243057684314	1320.4243057684316	660.2121528842158	33.48413932883709	\N
2026-02-14 20:30:00+00	2	13212.571204789814	1321.2571204789815	660.6285602394908	33.31258842199822	\N
2026-02-14 20:45:00+00	2	13221.120680176316	1322.1120680176318	661.0560340088159	34.19790154600958	\N
2026-02-14 21:00:00+00	2	13229.12256796796	1322.912256796796	661.456128398398	32.00755116657127	\N
2026-02-13 21:00:00+00	3	21437.70364214147	2143.7703642141473	1071.8851821070737	2.089796724188235	\N
2026-02-13 21:15:00+00	3	21438.185453007423	2143.8185453007422	1071.9092726503711	1.9272434638164546	\N
2026-02-13 21:30:00+00	3	21438.727443656895	2143.8727443656894	1071.9363721828447	2.1679625978933204	\N
2026-02-13 21:45:00+00	3	21439.272767125607	2143.927276712561	1071.9636383562804	2.1812938748541963	\N
2026-02-13 22:00:00+00	3	21439.815749318514	2143.9815749318514	1071.9907874659257	2.1719287716306837	\N
2026-02-13 22:15:00+00	3	21440.271190100135	2144.0271190100134	1072.0135595050067	1.8217631264804837	\N
2026-02-13 22:30:00+00	3	21440.746574326953	2144.0746574326954	1072.0373287163477	1.9015369072696877	\N
2026-02-13 22:45:00+00	3	21441.264551317698	2144.12645513177	1072.063227565885	2.071907962984473	\N
2026-02-13 23:00:00+00	3	21441.73073480662	2144.173073480662	1072.086536740331	1.8647339556875853	\N
2026-02-13 23:15:00+00	3	21442.280606652184	2144.2280606652184	1072.1140303326092	2.19948738225933	\N
2026-02-13 23:30:00+00	3	21442.763682807778	2144.2763682807777	1072.1381841403888	1.9323046223725269	\N
2026-02-13 23:45:00+00	3	21443.307409903828	2144.3307409903828	1072.1653704951914	2.1749083841995347	\N
2026-02-14 00:00:00+00	3	21443.779044410818	2144.3779044410817	1072.1889522205408	1.8865380279560913	\N
2026-02-14 00:15:00+00	3	21444.23266072197	2144.423266072197	1072.2116330360984	1.8144652446102052	\N
2026-02-14 00:30:00+00	3	21444.775456344232	2144.477545634423	1072.2387728172116	2.171182489053483	\N
2026-02-14 00:45:00+00	3	21445.314374761492	2144.531437476149	1072.2657187380746	2.1556736690417	\N
2026-02-14 01:00:00+00	3	21445.81114762915	2144.581114762915	1072.2905573814576	1.9870914706257576	\N
2026-02-14 01:15:00+00	3	21446.33709055058	2144.6337090550583	1072.3168545275291	2.1037716857313864	\N
2026-02-14 01:30:00+00	3	21446.81641757171	2144.6816417571713	1072.3408208785856	1.9173080845175083	\N
2026-02-14 01:45:00+00	3	21447.29223356581	2144.7292233565813	1072.3646116782907	1.903263976410106	\N
2026-02-14 02:00:00+00	3	21447.83154120148	2144.783154120148	1072.391577060074	2.1572305426886467	\N
2026-02-14 02:15:00+00	3	21448.338368353503	2144.83383683535	1072.416918417675	2.027308608082545	\N
2026-02-14 02:30:00+00	3	21448.87951446556	2144.887951446556	1072.443975723278	2.1645844482288985	\N
2026-02-14 02:45:00+00	3	21449.38327752149	2144.9383277521492	1072.4691638760746	2.0150522237195885	\N
2026-02-14 03:00:00+00	3	21449.874044997512	2144.9874044997514	1072.4937022498757	1.963069904091519	\N
2026-02-14 03:15:00+00	3	21450.391872272678	2145.039187227268	1072.519593613634	2.0713091006585045	\N
2026-02-14 03:30:00+00	3	21450.933521216484	2145.0933521216484	1072.5466760608242	2.1665957752306237	\N
2026-02-14 03:45:00+00	3	21451.48297995993	2145.148297995993	1072.5741489979964	2.1978349737801475	\N
2026-02-14 04:00:00+00	3	21452.024668806902	2145.2024668806903	1072.6012334403451	2.166755387900483	\N
2026-02-14 04:15:00+00	3	21452.56691514757	2145.256691514757	1072.6283457573786	2.168985362675531	\N
2026-02-14 04:30:00+00	3	21453.033689220585	2145.303368922059	1072.6516844610294	1.8670962920572893	\N
2026-02-14 04:45:00+00	3	21453.505656174224	2145.3505656174225	1072.6752828087112	1.8878678145596666	\N
2026-02-14 05:00:00+00	3	21453.988300294306	2145.398830029431	1072.6994150147154	1.9305764803355325	\N
2026-02-14 05:15:00+00	3	21454.506548783593	2145.4506548783593	1072.7253274391796	2.072993957152739	\N
2026-02-14 05:30:00+00	3	21455.03203618819	2145.503203618819	1072.7516018094095	2.1019496183801825	\N
2026-02-14 05:45:00+00	3	21455.51949185989	2145.551949185989	1072.7759745929945	1.9498226868054842	\N
2026-02-14 06:00:00+00	3	21456.007419592428	2145.600741959243	1072.8003709796214	1.951710930151866	\N
2026-02-14 06:15:00+00	3	21456.543499270792	2145.6543499270792	1072.8271749635396	2.144318713459083	\N
2026-02-14 06:30:00+00	3	21457.00184627524	2145.7001846275243	1072.8500923137622	1.8333880177955801	\N
2026-02-14 06:45:00+00	3	21457.505729843168	2145.750572984317	1072.8752864921585	2.0155342717109233	\N
2026-02-14 07:00:00+00	3	21457.95923709815	2145.7959237098153	1072.8979618549076	1.8140290199308848	\N
2026-02-14 07:15:00+00	3	21458.431865576422	2145.843186557642	1072.921593278821	1.890513913084737	\N
2026-02-14 07:30:00+00	3	21458.92076001268	2145.892076001268	1072.946038000634	1.9555777450256577	\N
2026-02-14 07:45:00+00	3	21459.433122204347	2145.943312220435	1072.9716561102175	2.0494487666781374	\N
2026-02-14 08:00:00+00	3	21460.69147836945	2146.069147836945	1073.0345739184725	5.033424660402078	\N
2026-02-14 08:15:00+00	3	21462.633754601506	2146.2633754601507	1073.1316877300753	7.769104928229205	\N
2026-02-14 08:30:00+00	3	21465.05391112258	2146.505391112258	1073.252695556129	9.680626084303356	\N
2026-02-14 08:45:00+00	3	21467.991102464646	2146.799110246465	1073.3995551232324	11.748765368261749	\N
2026-02-14 09:00:00+00	3	21471.113857997454	2147.1113857997457	1073.5556928998728	12.491022131233237	\N
2026-02-14 09:15:00+00	3	21475.067873633758	2147.5067873633757	1073.7533936816878	15.816062545211315	\N
2026-02-14 09:30:00+00	3	21479.51433333243	2147.951433333243	1073.9757166666216	17.785838794695454	\N
2026-02-14 09:45:00+00	3	21484.66744925768	2148.466744925768	1074.233372462884	20.612463700996845	\N
2026-02-14 10:00:00+00	3	21489.941895889213	2148.9941895889215	1074.4970947944607	21.09778652613839	\N
2026-02-14 10:15:00+00	3	21496.0712297264	2149.60712297264	1074.80356148632	24.517335348752024	\N
2026-02-14 10:30:00+00	3	21501.98136817162	2150.198136817162	1075.099068408581	23.640553780882005	\N
2026-02-14 10:45:00+00	3	21508.60864708229	2150.8608647082287	1075.4304323541144	26.509115642681515	\N
2026-02-14 11:00:00+00	3	21514.793027564916	2151.4793027564915	1075.7396513782458	24.737521930512745	\N
2026-02-14 11:15:00+00	3	21522.11804940931	2152.211804940931	1076.1059024704655	29.3000873775683	\N
2026-02-14 11:30:00+00	3	21528.558461468318	2152.855846146832	1076.427923073416	25.761648236025263	\N
2026-02-14 11:45:00+00	3	21536.44245820572	2153.6442458205725	1076.8221229102862	31.53598694961573	\N
2026-02-14 12:00:00+00	3	21544.532623862528	2154.453262386253	1077.2266311931264	32.36066262721786	\N
2026-02-14 12:15:00+00	3	21551.73832032538	2155.173832032538	1077.586916016269	28.822785851414345	\N
2026-02-14 12:30:00+00	3	21559.49738316716	2155.949738316716	1077.974869158358	31.036251367119327	\N
2026-02-14 12:45:00+00	3	21566.567687362305	2156.656768736231	1078.3283843681154	28.28121678058141	\N
2026-02-14 13:00:00+00	3	21574.500523496343	2157.4500523496345	1078.7250261748172	31.731344536147986	\N
2026-02-14 13:15:00+00	3	21581.987592823058	2158.1987592823057	1079.0993796411528	29.94827730685282	\N
2026-02-14 13:30:00+00	3	21588.99072103558	2158.8990721035584	1079.4495360517792	28.012512850092605	\N
2026-02-14 13:45:00+00	3	21595.34198411472	2159.534198411472	1079.767099205736	25.405052316543046	\N
2026-02-14 14:00:00+00	3	21602.147989304896	2160.21479893049	1080.107399465245	27.224020760716215	\N
2026-02-14 14:15:00+00	3	21608.50911860117	2160.8509118601173	1080.4254559300587	25.44451718508987	\N
2026-02-14 14:30:00+00	3	21615.03012861014	2161.5030128610138	1080.7515064305069	26.084040035873677	\N
2026-02-14 14:45:00+00	3	21620.875917511858	2162.0875917511858	1081.0437958755929	23.383155606873846	\N
2026-02-14 15:00:00+00	3	21625.855688083884	2162.5855688083884	1081.2927844041942	19.919082288102704	\N
2026-02-14 15:15:00+00	3	21631.009245120524	2163.1009245120526	1081.5504622560263	20.614228146560674	\N
2026-02-14 15:30:00+00	3	21635.247266964805	2163.5247266964807	1081.7623633482403	16.952087377119486	\N
2026-02-14 15:45:00+00	3	21639.034514895462	2163.903451489546	1081.951725744773	15.148991722630997	\N
2026-02-14 16:00:00+00	3	21642.421395486163	2164.2421395486163	1082.1210697743081	13.547522362794943	\N
2026-02-14 16:15:00+00	3	21645.333213378653	2164.5333213378653	1082.2666606689327	11.647271569960171	\N
2026-02-14 16:30:00+00	3	21647.786251872927	2164.7786251872926	1082.3893125936463	9.81215397709578	\N
2026-02-14 16:45:00+00	3	21649.603939616212	2164.9603939616213	1082.4801969808107	7.270750973146302	\N
2026-02-14 17:00:00+00	3	21650.102500069566	2165.0102500069565	1082.5051250034783	1.9942418134140967	\N
2026-02-14 17:15:00+00	3	21650.57507442658	2165.057507442658	1082.528753721329	1.8902974280516665	\N
2026-02-14 17:30:00+00	3	21651.02799105413	2165.102799105413	1082.5513995527065	1.8116665101956868	\N
2026-02-14 17:45:00+00	3	21651.52004965998	2165.152004965998	1082.576002482999	1.9682344233985063	\N
2026-02-14 18:00:00+00	3	21651.978291376752	2165.1978291376754	1082.5989145688377	1.832966867089551	\N
2026-02-14 18:15:00+00	3	21652.496622218547	2165.2496622218546	1082.6248311109273	2.073323367174868	\N
2026-02-14 18:30:00+00	3	21652.998188848826	2165.299818884883	1082.6499094424414	2.0062665211080675	\N
2026-02-14 18:45:00+00	3	21653.47573346409	2165.347573346409	1082.6737866732044	1.9101784610476917	\N
2026-02-14 19:00:00+00	3	21653.933785967525	2165.3933785967524	1082.6966892983762	1.832210013751923	\N
2026-02-14 19:15:00+00	3	21654.395707968157	2165.4395707968156	1082.7197853984078	1.847688002527084	\N
2026-02-14 19:30:00+00	3	21654.85109558964	2165.4851095589643	1082.7425547794821	1.8215504859421083	\N
2026-02-14 19:45:00+00	3	21655.38026573668	2165.538026573668	1082.769013286834	2.116680588158319	\N
2026-02-14 20:00:00+00	3	21655.909409877673	2165.590940987767	1082.7954704938836	2.1165765639753267	\N
2026-02-14 20:15:00+00	3	21656.38304075694	2165.638304075694	1082.819152037847	1.894523517068107	\N
2026-02-14 20:30:00+00	3	21656.899911245207	2165.689991124521	1082.8449955622605	2.0674819530730697	\N
2026-02-14 20:45:00+00	3	21657.420770486726	2165.742077048673	1082.8710385243364	2.0834369660674037	\N
2026-02-14 21:00:00+00	3	21657.945140097654	2165.7945140097654	1082.8972570048827	2.097478443717681	\N
2026-02-13 21:00:00+00	4	38376.16010863829	3837.6160108638287	1918.8080054319144	11.61811340903282	\N
2026-02-13 21:15:00+00	4	38378.875185116194	3837.8875185116194	1918.9437592558097	10.860305911627826	\N
2026-02-13 21:30:00+00	4	38381.69620904417	3838.1696209044167	1919.0848104522083	11.284095711884875	\N
2026-02-13 21:45:00+00	4	38384.70690544357	3838.4706905443572	1919.2353452721786	12.042785597613939	\N
2026-02-13 22:00:00+00	4	38387.669016271364	3838.7669016271366	1919.3834508135683	11.848443311162054	\N
2026-02-13 22:15:00+00	4	38390.7125097737	3839.0712509773703	1919.5356254886851	12.173974009355135	\N
2026-02-13 22:30:00+00	4	38393.71764341507	3839.371764341507	1919.6858821707535	12.020534565480489	\N
2026-02-13 22:45:00+00	4	38396.93703353507	3839.693703353507	1919.8468516767534	12.877560479997715	\N
2026-02-13 23:00:00+00	4	38400.03751430953	3840.0037514309533	1920.0018757154767	12.401923097850663	\N
2026-02-13 23:15:00+00	4	38403.320291701544	3840.332029170155	1920.1660145850774	13.131109568059049	\N
2026-02-13 23:30:00+00	4	38406.19677763078	3840.619677763078	1920.309838881539	11.505943716945717	\N
2026-02-13 23:45:00+00	4	38409.31874705677	3840.9318747056773	1920.4659373528386	12.487877703962106	\N
2026-02-14 00:00:00+00	4	38412.17876273278	3841.2178762732783	1920.6089381366392	11.440062704026746	\N
2026-02-14 00:15:00+00	4	38415.04810280019	3841.5048102800192	1920.7524051400096	11.47736026964372	\N
2026-02-14 00:30:00+00	4	38418.15104245706	3841.815104245706	1920.907552122853	12.411758627473635	\N
2026-02-14 00:45:00+00	4	38421.161169075895	3842.1161169075895	1921.0580584537947	12.040506475347563	\N
2026-02-14 01:00:00+00	4	38423.890252133715	3842.3890252133715	1921.1945126066857	10.916332231275483	\N
2026-02-14 01:15:00+00	4	38426.859003604965	3842.685900360497	1921.3429501802484	11.875005885000359	\N
2026-02-14 01:30:00+00	4	38429.74615377578	3842.9746153775777	1921.4873076887889	11.548600683249838	\N
2026-02-14 01:45:00+00	4	38432.88460107555	3843.2884601075552	1921.6442300537776	12.55378919909245	\N
2026-02-14 02:00:00+00	4	38435.88251461731	3843.5882514617315	1921.7941257308657	11.991654167050996	\N
2026-02-14 02:15:00+00	4	38438.661125431514	3843.8661125431518	1921.9330562715759	11.114443256815486	\N
2026-02-14 02:30:00+00	4	38441.43190133296	3844.1431901332962	1922.0715950666481	11.083103605765775	\N
2026-02-14 02:45:00+00	4	38444.54153872316	3844.4541538723165	1922.2270769361583	12.438549560811477	\N
2026-02-14 03:00:00+00	4	38447.32666128474	3844.7326661284737	1922.3663330642369	11.140490246303528	\N
2026-02-14 03:15:00+00	4	38450.03271094266	3845.003271094266	1922.501635547133	10.824198631685395	\N
2026-02-14 03:30:00+00	4	38453.07022876682	3845.307022876682	1922.653511438341	12.150071296643098	\N
2026-02-14 03:45:00+00	4	38456.278872667244	3845.6278872667244	1922.8139436333622	12.834575601708805	\N
2026-02-14 04:00:00+00	4	38459.138353465365	3845.913835346537	1922.9569176732684	11.4379231924969	\N
2026-02-14 04:15:00+00	4	38462.07692906569	3846.2076929065693	1923.1038464532846	11.754302401286466	\N
2026-02-14 04:30:00+00	4	38464.98425139897	3846.4984251398973	1923.2492125699487	11.629289333135237	\N
2026-02-14 04:45:00+00	4	38467.95436689337	3846.7954366893373	1923.3977183446686	11.880461977578204	\N
2026-02-14 05:00:00+00	4	38471.04592281587	3847.1045922815874	1923.5522961407937	12.366223690009846	\N
2026-02-14 05:15:00+00	4	38473.868964607405	3847.386896460741	1923.6934482303704	11.292167166132943	\N
2026-02-14 05:30:00+00	4	38476.57938644335	3847.6579386443354	1923.8289693221677	10.84168734377516	\N
2026-02-14 05:45:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	12.073532477568776	\N
2026-02-14 06:00:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 06:15:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 06:30:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 06:45:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 07:00:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 07:15:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 07:30:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 07:45:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 08:00:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 08:15:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 08:30:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 08:45:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 09:00:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 09:15:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 09:30:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 09:45:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 10:00:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 10:15:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 10:30:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 10:45:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 11:00:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 11:15:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 11:30:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 11:45:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 12:00:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 12:15:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 12:30:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 12:45:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 13:00:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 13:15:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 13:30:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 13:45:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 14:00:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 14:15:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 14:30:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 14:45:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 15:00:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 15:15:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 15:30:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 15:45:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 16:00:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 16:15:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 16:30:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 16:45:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 17:00:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 17:15:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 17:30:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 17:45:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 18:00:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 18:15:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 18:30:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 18:45:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 19:00:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 19:15:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 19:30:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 19:45:00+00	4	38479.597769562744	3847.9597769562747	1923.9798884781374	0	\N
2026-02-14 20:00:00+00	4	38482.394564607595	3848.23945646076	1924.11972823038	11.187180179389948	\N
2026-02-14 20:15:00+00	4	38485.39247785137	3848.539247785137	1924.2696238925685	11.991652975079264	\N
2026-02-14 20:30:00+00	4	38488.15218907492	3848.815218907492	1924.407609453746	11.038844894209909	\N
2026-02-14 20:45:00+00	4	38490.89440836693	3849.089440836693	1924.5447204183465	10.968877168033599	\N
2026-02-14 21:00:00+00	4	38494.11600100183	3849.411600100183	1924.7058000500915	12.88637053960747	\N
2026-02-13 21:00:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-13 21:15:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-13 21:30:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-13 21:45:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-13 22:00:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-13 22:15:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-13 22:30:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-13 22:45:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-13 23:00:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-13 23:15:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-13 23:30:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-13 23:45:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 00:00:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 00:15:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 00:30:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 00:45:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 01:00:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 01:15:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 01:30:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 01:45:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 02:00:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 02:15:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 02:30:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 02:45:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 03:00:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 03:15:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 03:30:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 03:45:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 04:00:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 04:15:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 04:30:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 04:45:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 05:00:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 05:15:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 05:30:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 05:45:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 06:00:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 06:15:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 06:30:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 06:45:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 07:00:00+00	5	48846.1105369261	4884.61105369261	2442.305526846305	0	\N
2026-02-14 07:15:00+00	5	48852.1660606291	4885.21660606291	2442.608303031455	24.222094812004947	\N
2026-02-14 07:30:00+00	5	48852.1660606291	4885.21660606291	2442.608303031455	0	\N
2026-02-14 07:45:00+00	5	48866.85807134959	4886.685807134959	2443.3429035674794	58.768042881980996	\N
2026-02-14 08:00:00+00	5	48866.85807134959	4886.685807134959	2443.3429035674794	0	\N
2026-02-14 08:15:00+00	5	48866.85807134959	4886.685807134959	2443.3429035674794	0	\N
2026-02-14 08:30:00+00	5	48881.84741438661	4888.184741438661	2444.0923707193306	59.95737214809017	\N
2026-02-14 08:45:00+00	5	48898.20292750202	4889.820292750202	2444.910146375101	65.42205246162115	\N
2026-02-14 09:00:00+00	5	48898.20292750202	4889.820292750202	2444.910146375101	0	\N
2026-02-14 09:15:00+00	5	48908.273741103825	4890.827374110383	2445.4136870551915	40.28325440722837	\N
2026-02-14 09:30:00+00	5	48908.273741103825	4890.827374110383	2445.4136870551915	0	\N
2026-02-14 09:45:00+00	5	48908.273741103825	4890.827374110383	2445.4136870551915	0	\N
2026-02-14 10:00:00+00	5	48908.273741103825	4890.827374110383	2445.4136870551915	0	\N
2026-02-14 10:15:00+00	5	48924.88060750424	4892.488060750424	2446.244030375212	66.42746560164895	\N
2026-02-14 10:30:00+00	5	48924.88060750424	4892.488060750424	2446.244030375212	0	\N
2026-02-14 10:45:00+00	5	48924.88060750424	4892.488060750424	2446.244030375212	0	\N
2026-02-14 11:00:00+00	5	48933.54108130132	4893.354108130133	2446.6770540650664	34.641895188351505	\N
2026-02-14 11:15:00+00	5	48933.54108130132	4893.354108130133	2446.6770540650664	0	\N
2026-02-14 11:30:00+00	5	48933.54108130132	4893.354108130133	2446.6770540650664	0	\N
2026-02-14 11:45:00+00	5	48933.54108130132	4893.354108130133	2446.6770540650664	0	\N
2026-02-14 12:00:00+00	5	48933.54108130132	4893.354108130133	2446.6770540650664	0	\N
2026-02-14 12:15:00+00	5	48949.42356673263	4894.942356673263	2447.4711783366315	63.5299417252349	\N
2026-02-14 12:30:00+00	5	48955.40967591448	4895.540967591448	2447.770483795724	23.944436727398152	\N
2026-02-14 12:45:00+00	5	48955.40967591448	4895.540967591448	2447.770483795724	0	\N
2026-02-14 13:00:00+00	5	48955.40967591448	4895.540967591448	2447.770483795724	0	\N
2026-02-14 13:15:00+00	5	48967.211287513004	4896.721128751301	2448.3605643756505	47.20644639410061	\N
2026-02-14 13:30:00+00	5	48967.211287513004	4896.721128751301	2448.3605643756505	0	\N
2026-02-14 13:45:00+00	5	48976.882856904194	4897.688285690419	2448.8441428452097	38.68627756474922	\N
2026-02-14 14:00:00+00	5	48976.882856904194	4897.688285690419	2448.8441428452097	0	\N
2026-02-14 14:15:00+00	5	48986.78999691719	4898.67899969172	2449.33949984586	39.6285600520018	\N
2026-02-14 14:30:00+00	5	48986.78999691719	4898.67899969172	2449.33949984586	0	\N
2026-02-14 14:45:00+00	5	49004.12156684316	4900.412156684316	2450.206078342158	69.32627970388077	\N
2026-02-14 15:00:00+00	5	49021.140840954715	4902.114084095471	2451.0570420477356	68.07709644620493	\N
2026-02-14 15:15:00+00	5	49034.79515450141	4903.479515450141	2451.7397577250704	54.61725418676449	\N
2026-02-14 15:30:00+00	5	49034.79515450141	4903.479515450141	2451.7397577250704	0	\N
2026-02-14 15:45:00+00	5	49034.79515450141	4903.479515450141	2451.7397577250704	0	\N
2026-02-14 16:00:00+00	5	49034.79515450141	4903.479515450141	2451.7397577250704	0	\N
2026-02-14 16:15:00+00	5	49034.79515450141	4903.479515450141	2451.7397577250704	0	\N
2026-02-14 16:30:00+00	5	49051.038545464755	4905.103854546475	2452.5519272732377	64.97356385338537	\N
2026-02-14 16:45:00+00	5	49051.038545464755	4905.103854546475	2452.5519272732377	0	\N
2026-02-14 17:00:00+00	5	49051.038545464755	4905.103854546475	2452.5519272732377	0	\N
2026-02-14 17:15:00+00	5	49056.20732321005	4905.620732321006	2452.810366160503	20.67511098119496	\N
2026-02-14 17:30:00+00	5	49070.15809618662	4907.015809618662	2453.507904809331	55.80309190626049	\N
2026-02-14 17:45:00+00	5	49070.15809618662	4907.015809618662	2453.507904809331	0	\N
2026-02-14 18:00:00+00	5	49084.63529494742	4908.463529494742	2454.231764747371	57.90879504319936	\N
2026-02-14 18:15:00+00	5	49084.63529494742	4908.463529494742	2454.231764747371	0	\N
2026-02-14 18:30:00+00	5	49084.63529494742	4908.463529494742	2454.231764747371	0	\N
2026-02-14 18:45:00+00	5	49098.543201523906	4909.854320152391	2454.9271600761954	55.63162630597	\N
2026-02-14 19:00:00+00	5	49098.543201523906	4909.854320152391	2454.9271600761954	0	\N
2026-02-14 19:15:00+00	5	49098.543201523906	4909.854320152391	2454.9271600761954	0	\N
2026-02-14 19:30:00+00	5	49098.543201523906	4909.854320152391	2454.9271600761954	0	\N
2026-02-14 19:45:00+00	5	49098.543201523906	4909.854320152391	2454.9271600761954	0	\N
2026-02-14 20:00:00+00	5	49098.543201523906	4909.854320152391	2454.9271600761954	0	\N
2026-02-14 20:15:00+00	5	49098.543201523906	4909.854320152391	2454.9271600761954	0	\N
2026-02-14 20:30:00+00	5	49098.543201523906	4909.854320152391	2454.9271600761954	0	\N
2026-02-14 20:45:00+00	5	49098.543201523906	4909.854320152391	2454.9271600761954	0	\N
2026-02-14 21:00:00+00	5	49098.543201523906	4909.854320152391	2454.9271600761954	0	\N
\.


--
-- Data for Name: _hyper_2_10_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_10_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 05:00:00+00	1	15.658763617237232
2026-02-14 05:02:00+00	1	15.975057174372331
2026-02-14 05:04:00+00	1	17.346117349005063
2026-02-14 05:06:00+00	1	14.479614981323659
2026-02-14 05:08:00+00	1	15.93309331133386
2026-02-14 05:10:00+00	1	18.785765679733043
2026-02-14 05:12:00+00	1	19.101317086843775
2026-02-14 05:14:00+00	1	14.595225882000681
2026-02-14 05:15:00+00	1	12.833277822652187
2026-02-14 05:17:00+00	1	14.115767121950407
2026-02-14 05:19:00+00	1	12.424340463146121
2026-02-14 05:21:00+00	1	15.403374396334286
2026-02-14 05:23:00+00	1	14.207251086572974
2026-02-14 05:25:00+00	1	14.534042627876659
2026-02-14 05:27:00+00	1	15.620668017433713
2026-02-14 05:29:00+00	1	15.701356854773657
2026-02-14 05:30:00+00	1	19.758488042604498
2026-02-14 05:32:00+00	1	18.668583521950822
2026-02-14 05:34:00+00	1	20.465415240139077
2026-02-14 05:36:00+00	1	16.2123310863896
2026-02-14 05:38:00+00	1	19.43671835587178
2026-02-14 05:40:00+00	1	19.670162275996702
2026-02-14 05:42:00+00	1	19.60776654636743
2026-02-14 05:44:00+00	1	14.702683386987331
2026-02-14 05:45:00+00	1	14.540888698412394
2026-02-14 05:47:00+00	1	17.203603777143314
2026-02-14 05:49:00+00	1	14.355844903205414
2026-02-14 05:51:00+00	1	14.592025151010274
2026-02-14 05:53:00+00	1	15.927396043761123
2026-02-14 05:55:00+00	1	15.273713414247831
2026-02-14 05:57:00+00	1	17.93591494794157
2026-02-14 05:59:00+00	1	16.067463055196562
2026-02-14 05:00:00+00	2	29.184177938511528
2026-02-14 05:02:00+00	2	31.56916132449734
2026-02-14 05:04:00+00	2	39.835203967536046
2026-02-14 05:06:00+00	2	30.840848058591902
2026-02-14 05:08:00+00	2	40.21862413682494
2026-02-14 05:10:00+00	2	31.005916885592352
2026-02-14 05:12:00+00	2	40.00335725733836
2026-02-14 05:14:00+00	2	31.072238295675714
2026-02-14 05:15:00+00	2	32.75608750561459
2026-02-14 05:17:00+00	2	33.26717799061863
2026-02-14 05:19:00+00	2	27.06784195885755
2026-02-14 05:21:00+00	2	30.378770316579487
2026-02-14 05:23:00+00	2	37.25244984458568
2026-02-14 05:25:00+00	2	32.55490759464953
2026-02-14 05:27:00+00	2	36.013176706221564
2026-02-14 05:29:00+00	2	36.448600721945
2026-02-14 05:30:00+00	2	38.893239314188584
2026-02-14 05:32:00+00	2	41.748240058418176
2026-02-14 05:34:00+00	2	38.63862309581722
2026-02-14 05:36:00+00	2	44.899854813353635
2026-02-14 05:38:00+00	2	34.86414931478674
2026-02-14 05:40:00+00	2	37.67200124295449
2026-02-14 05:42:00+00	2	38.909941665624274
2026-02-14 05:44:00+00	2	44.805959118950646
2026-02-14 05:45:00+00	2	31.07754709279261
2026-02-14 05:47:00+00	2	29.383932761926474
2026-02-14 05:49:00+00	2	37.395758360699524
2026-02-14 05:51:00+00	2	33.71682739709432
2026-02-14 05:53:00+00	2	36.17619463342435
2026-02-14 05:55:00+00	2	40.20130240904387
2026-02-14 05:57:00+00	2	34.6179484608174
2026-02-14 05:59:00+00	2	33.73087665838035
2026-02-14 05:00:00+00	3	2.322503696920867
2026-02-14 05:02:00+00	3	1.8169449963924242
2026-02-14 05:04:00+00	3	2.1211091746259285
2026-02-14 05:06:00+00	3	1.941571814097031
2026-02-14 05:08:00+00	3	2.1744147049948257
2026-02-14 05:10:00+00	3	2.180037353635103
2026-02-14 05:12:00+00	3	1.838120600773089
2026-02-14 05:14:00+00	3	2.376773340964282
2026-02-14 05:15:00+00	3	2.1188629123217857
2026-02-14 05:17:00+00	3	2.582467205804208
2026-02-14 05:19:00+00	3	2.335384970236755
2026-02-14 05:21:00+00	3	2.09954119949821
2026-02-14 05:23:00+00	3	1.9508180342118198
2026-02-14 05:25:00+00	3	1.8808557745294125
2026-02-14 05:27:00+00	3	2.3615889427929826
2026-02-14 05:29:00+00	3	2.011571124695207
2026-02-14 05:30:00+00	3	2.357688213860613
2026-02-14 05:32:00+00	3	1.8459293675996875
2026-02-14 05:34:00+00	3	1.980161574515229
2026-02-14 05:36:00+00	3	2.5295525012412945
2026-02-14 05:38:00+00	3	1.839003081404156
2026-02-14 05:40:00+00	3	2.0601088710005313
2026-02-14 05:42:00+00	3	1.8804010507238906
2026-02-14 05:44:00+00	3	2.389381532203697
2026-02-14 05:45:00+00	3	1.8105789823807694
2026-02-14 05:47:00+00	3	1.8710895377866505
2026-02-14 05:49:00+00	3	2.2171992185610416
2026-02-14 05:51:00+00	3	2.377798250256561
2026-02-14 05:53:00+00	3	1.8590787929545174
2026-02-14 05:55:00+00	3	2.4257525346561732
2026-02-14 05:57:00+00	3	2.430978685015884
2026-02-14 05:59:00+00	3	2.0457180548496514
2026-02-14 05:00:00+00	4	14.521254354674992
2026-02-14 05:02:00+00	4	13.576277548823354
2026-02-14 05:04:00+00	4	15.387914539677283
2026-02-14 05:06:00+00	4	13.674262040403288
2026-02-14 05:08:00+00	4	14.182493850976416
2026-02-14 05:10:00+00	4	14.816986170185107
2026-02-14 05:12:00+00	4	10.775242692851913
2026-02-14 05:14:00+00	4	14.081775183389974
2026-02-14 05:15:00+00	4	12.787875216330235
2026-02-14 05:17:00+00	4	13.033135753772191
2026-02-14 05:19:00+00	4	11.055252871801462
2026-02-14 05:21:00+00	4	13.957780885842975
2026-02-14 05:23:00+00	4	13.42394818828957
2026-02-14 05:25:00+00	4	13.844144175849642
2026-02-14 05:27:00+00	4	12.246386143564973
2026-02-14 05:29:00+00	4	10.037374057759125
2026-02-14 05:30:00+00	4	11.887459759909245
2026-02-14 05:32:00+00	4	11.779995522707623
2026-02-14 05:34:00+00	4	12.866779120993957
2026-02-14 05:36:00+00	4	9.23325216783486
2026-02-14 05:38:00+00	4	10.74814976520583
2026-02-14 05:40:00+00	4	11.14381333826548
2026-02-14 05:42:00+00	4	11.01567239694225
2026-02-14 05:44:00+00	4	11.130307105730482
2026-02-14 05:45:00+00	4	12.078556356720783
2026-02-14 05:47:00+00	4	11.725716401032399
2026-02-14 05:49:00+00	4	14.42108098099903
2026-02-14 05:51:00+00	4	12.268127098670247
2026-02-14 05:53:00+00	4	14.512842066986325
2026-02-14 05:55:00+00	4	14.323442127634374
2026-02-14 05:57:00+00	4	10.64421799100299
2026-02-14 05:59:00+00	4	14.211810741801973
2026-02-14 05:00:00+00	5	0
2026-02-14 05:02:00+00	5	0
2026-02-14 05:04:00+00	5	0
2026-02-14 05:06:00+00	5	0
2026-02-14 05:08:00+00	5	0
2026-02-14 05:10:00+00	5	0
2026-02-14 05:12:00+00	5	0
2026-02-14 05:14:00+00	5	0
2026-02-14 05:15:00+00	5	0
2026-02-14 05:17:00+00	5	0
2026-02-14 05:19:00+00	5	0
2026-02-14 05:21:00+00	5	0
2026-02-14 05:23:00+00	5	0
2026-02-14 05:25:00+00	5	0
2026-02-14 05:27:00+00	5	0
2026-02-14 05:29:00+00	5	0
2026-02-14 05:30:00+00	5	0
2026-02-14 05:32:00+00	5	0
2026-02-14 05:34:00+00	5	0
2026-02-14 05:36:00+00	5	0
2026-02-14 05:38:00+00	5	0
2026-02-14 05:40:00+00	5	0
2026-02-14 05:42:00+00	5	0
2026-02-14 05:44:00+00	5	0
2026-02-14 05:45:00+00	5	0
2026-02-14 05:47:00+00	5	0
2026-02-14 05:49:00+00	5	0
2026-02-14 05:51:00+00	5	0
2026-02-14 05:53:00+00	5	0
2026-02-14 05:55:00+00	5	0
2026-02-14 05:57:00+00	5	0
2026-02-14 05:59:00+00	5	0
\.


--
-- Data for Name: _hyper_2_11_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_11_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 06:00:00+00	1	159.75667844727056
2026-02-14 06:02:00+00	1	136.74474408472167
2026-02-14 06:04:00+00	1	163.28329266209414
2026-02-14 06:06:00+00	1	138.19827890445274
2026-02-14 06:08:00+00	1	163.48817135442502
2026-02-14 06:10:00+00	1	133.9763323563026
2026-02-14 06:12:00+00	1	132.51470780899132
2026-02-14 06:14:00+00	1	122.48506080737846
2026-02-14 06:15:00+00	1	150.72824899526802
2026-02-14 06:17:00+00	1	138.76377849169086
2026-02-14 06:19:00+00	1	120.48909683525517
2026-02-14 06:21:00+00	1	127.51228652123994
2026-02-14 06:23:00+00	1	139.78640391780846
2026-02-14 06:25:00+00	1	108.69397559680758
2026-02-14 06:27:00+00	1	154.74669004286224
2026-02-14 06:29:00+00	1	117.68614269327351
2026-02-14 06:30:00+00	1	121.66978439484265
2026-02-14 06:32:00+00	1	161.9281350249466
2026-02-14 06:34:00+00	1	151.5799791997982
2026-02-14 06:36:00+00	1	137.14087036754628
2026-02-14 06:38:00+00	1	135.42361213656744
2026-02-14 06:40:00+00	1	142.96725672217005
2026-02-14 06:42:00+00	1	124.1076806464625
2026-02-14 06:44:00+00	1	149.01745944136783
2026-02-14 06:45:00+00	1	129.41967048644915
2026-02-14 06:47:00+00	1	111.67946162261029
2026-02-14 06:49:00+00	1	118.71046530365727
2026-02-14 06:51:00+00	1	135.41184139339367
2026-02-14 06:53:00+00	1	150.21624019335098
2026-02-14 06:55:00+00	1	134.89962952442067
2026-02-14 06:57:00+00	1	110.4760907879083
2026-02-14 06:59:00+00	1	148.02002401748095
2026-02-14 06:00:00+00	2	39.48394674196558
2026-02-14 06:02:00+00	2	35.96467763492833
2026-02-14 06:04:00+00	2	36.76152829626767
2026-02-14 06:06:00+00	2	37.71317935129534
2026-02-14 06:08:00+00	2	37.95282083837183
2026-02-14 06:10:00+00	2	34.17625728800109
2026-02-14 06:12:00+00	2	34.574190226801605
2026-02-14 06:14:00+00	2	27.344260044046415
2026-02-14 06:15:00+00	2	27.639502086520732
2026-02-14 06:17:00+00	2	36.57395559109161
2026-02-14 06:19:00+00	2	34.555127479563254
2026-02-14 06:21:00+00	2	34.93221746583806
2026-02-14 06:23:00+00	2	29.26312863715227
2026-02-14 06:25:00+00	2	37.91611228021967
2026-02-14 06:27:00+00	2	30.561741335536432
2026-02-14 06:29:00+00	2	39.84710001633764
2026-02-14 06:30:00+00	2	36.840883231527194
2026-02-14 06:32:00+00	2	40.49884317349519
2026-02-14 06:34:00+00	2	43.21540109047247
2026-02-14 06:36:00+00	2	35.99750537225733
2026-02-14 06:38:00+00	2	32.07215625723861
2026-02-14 06:40:00+00	2	36.1837704571957
2026-02-14 06:42:00+00	2	36.74071781095863
2026-02-14 06:44:00+00	2	33.8480382980664
2026-02-14 06:45:00+00	2	43.7524903456245
2026-02-14 06:47:00+00	2	31.45033732127558
2026-02-14 06:49:00+00	2	38.496839412297696
2026-02-14 06:51:00+00	2	31.631517874849546
2026-02-14 06:53:00+00	2	44.33113228924654
2026-02-14 06:55:00+00	2	40.94846520904595
2026-02-14 06:57:00+00	2	35.72661719445552
2026-02-14 06:59:00+00	2	31.056284632632735
2026-02-14 06:00:00+00	3	2.3544951054639602
2026-02-14 06:02:00+00	3	1.9110819789116547
2026-02-14 06:04:00+00	3	2.058173824938239
2026-02-14 06:06:00+00	3	1.8574464458636102
2026-02-14 06:08:00+00	3	2.24825663305144
2026-02-14 06:10:00+00	3	1.7486836262542322
2026-02-14 06:12:00+00	3	2.3775597240095165
2026-02-14 06:14:00+00	3	1.8275935088707098
2026-02-14 06:15:00+00	3	2.443495777272926
2026-02-14 06:17:00+00	3	1.9052676208971644
2026-02-14 06:19:00+00	3	1.95146950080708
2026-02-14 06:21:00+00	3	1.8364089316772572
2026-02-14 06:23:00+00	3	2.0197843836027802
2026-02-14 06:25:00+00	3	2.0882018588624986
2026-02-14 06:27:00+00	3	2.433403723673487
2026-02-14 06:29:00+00	3	1.9353656045968985
2026-02-14 06:30:00+00	3	2.1912051739549065
2026-02-14 06:32:00+00	3	1.579298702727653
2026-02-14 06:34:00+00	3	1.914007435052792
2026-02-14 06:36:00+00	3	2.013672588325084
2026-02-14 06:38:00+00	3	1.8589025307536
2026-02-14 06:40:00+00	3	1.6021112260102122
2026-02-14 06:42:00+00	3	1.6701433318056296
2026-02-14 06:44:00+00	3	1.8145704992084364
2026-02-14 06:45:00+00	3	2.2207892981010318
2026-02-14 06:47:00+00	3	2.2142250819591593
2026-02-14 06:49:00+00	3	2.3396744804065155
2026-02-14 06:51:00+00	3	2.3343602706731312
2026-02-14 06:53:00+00	3	2.48596591134151
2026-02-14 06:55:00+00	3	2.0512004419660803
2026-02-14 06:57:00+00	3	2.5100666197751895
2026-02-14 06:59:00+00	3	2.1682361097868066
2026-02-14 06:00:00+00	4	0
2026-02-14 06:02:00+00	4	0
2026-02-14 06:04:00+00	4	0
2026-02-14 06:06:00+00	4	0
2026-02-14 06:08:00+00	4	0
2026-02-14 06:10:00+00	4	0
2026-02-14 06:12:00+00	4	0
2026-02-14 06:14:00+00	4	0
2026-02-14 06:15:00+00	4	0
2026-02-14 06:17:00+00	4	0
2026-02-14 06:19:00+00	4	0
2026-02-14 06:21:00+00	4	0
2026-02-14 06:23:00+00	4	0
2026-02-14 06:25:00+00	4	0
2026-02-14 06:27:00+00	4	0
2026-02-14 06:29:00+00	4	0
2026-02-14 06:30:00+00	4	0
2026-02-14 06:32:00+00	4	0
2026-02-14 06:34:00+00	4	0
2026-02-14 06:36:00+00	4	0
2026-02-14 06:38:00+00	4	0
2026-02-14 06:40:00+00	4	0
2026-02-14 06:42:00+00	4	0
2026-02-14 06:44:00+00	4	0
2026-02-14 06:45:00+00	4	0
2026-02-14 06:47:00+00	4	0
2026-02-14 06:49:00+00	4	0
2026-02-14 06:51:00+00	4	0
2026-02-14 06:53:00+00	4	0
2026-02-14 06:55:00+00	4	0
2026-02-14 06:57:00+00	4	0
2026-02-14 06:59:00+00	4	0
2026-02-14 06:00:00+00	5	0
2026-02-14 06:02:00+00	5	0
2026-02-14 06:04:00+00	5	0
2026-02-14 06:06:00+00	5	0
2026-02-14 06:08:00+00	5	0
2026-02-14 06:10:00+00	5	0
2026-02-14 06:12:00+00	5	0
2026-02-14 06:14:00+00	5	0
2026-02-14 06:15:00+00	5	0
2026-02-14 06:17:00+00	5	0
2026-02-14 06:19:00+00	5	0
2026-02-14 06:21:00+00	5	0
2026-02-14 06:23:00+00	5	0
2026-02-14 06:25:00+00	5	0
2026-02-14 06:27:00+00	5	0
2026-02-14 06:29:00+00	5	0
2026-02-14 06:30:00+00	5	0
2026-02-14 06:32:00+00	5	0
2026-02-14 06:34:00+00	5	0
2026-02-14 06:36:00+00	5	0
2026-02-14 06:38:00+00	5	0
2026-02-14 06:40:00+00	5	0
2026-02-14 06:42:00+00	5	0
2026-02-14 06:44:00+00	5	0
2026-02-14 06:45:00+00	5	0
2026-02-14 06:47:00+00	5	0
2026-02-14 06:49:00+00	5	0
2026-02-14 06:51:00+00	5	0
2026-02-14 06:53:00+00	5	0
2026-02-14 06:55:00+00	5	0
2026-02-14 06:57:00+00	5	0
2026-02-14 06:59:00+00	5	0
\.


--
-- Data for Name: _hyper_2_12_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_12_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 07:00:00+00	1	134.9144108416863
2026-02-14 07:02:00+00	1	121.25383744956206
2026-02-14 07:04:00+00	1	123.3872902600896
2026-02-14 07:06:00+00	1	145.58648381646734
2026-02-14 07:08:00+00	1	143.1277664803564
2026-02-14 07:10:00+00	1	133.92417129474794
2026-02-14 07:12:00+00	1	139.1549692739755
2026-02-14 07:14:00+00	1	123.26598748304626
2026-02-14 07:15:00+00	1	111.7244173354532
2026-02-14 07:17:00+00	1	138.26416612928557
2026-02-14 07:19:00+00	1	131.73592976118348
2026-02-14 07:21:00+00	1	149.16777322495824
2026-02-14 07:23:00+00	1	156.8677851998328
2026-02-14 07:25:00+00	1	140.9702207267929
2026-02-14 07:27:00+00	1	111.80326594872884
2026-02-14 07:29:00+00	1	151.1885320775435
2026-02-14 07:30:00+00	1	104.219012275825
2026-02-14 07:32:00+00	1	138.11065055401002
2026-02-14 07:34:00+00	1	125.46781370379935
2026-02-14 07:36:00+00	1	109.54417464411785
2026-02-14 07:38:00+00	1	142.2277698532618
2026-02-14 07:40:00+00	1	121.30420807715737
2026-02-14 07:42:00+00	1	119.0574037239868
2026-02-14 07:44:00+00	1	135.3807062871623
2026-02-14 07:45:00+00	1	165.74673045589864
2026-02-14 07:47:00+00	1	137.1222957129965
2026-02-14 07:49:00+00	1	169.05368626992757
2026-02-14 07:51:00+00	1	167.30970390934513
2026-02-14 07:53:00+00	1	145.53319786976257
2026-02-14 07:55:00+00	1	154.64447004951413
2026-02-14 07:57:00+00	1	127.76638288740502
2026-02-14 07:59:00+00	1	138.28975183776546
2026-02-14 07:00:00+00	2	38.5070667288634
2026-02-14 07:02:00+00	2	44.05339462456075
2026-02-14 07:04:00+00	2	42.305727840256544
2026-02-14 07:06:00+00	2	35.79312255696544
2026-02-14 07:08:00+00	2	38.2123290669815
2026-02-14 07:10:00+00	2	41.24010397628982
2026-02-14 07:12:00+00	2	34.89554234247454
2026-02-14 07:14:00+00	2	38.5827479120726
2026-02-14 07:15:00+00	2	31.597746845061785
2026-02-14 07:17:00+00	2	30.62888903748023
2026-02-14 07:19:00+00	2	34.61400228559578
2026-02-14 07:21:00+00	2	30.21361491290106
2026-02-14 07:23:00+00	2	34.96804680231834
2026-02-14 07:25:00+00	2	35.341429368088264
2026-02-14 07:27:00+00	2	39.829090129501246
2026-02-14 07:29:00+00	2	40.12892572174011
2026-02-14 07:30:00+00	2	38.06200070646183
2026-02-14 07:32:00+00	2	33.191904321939724
2026-02-14 07:34:00+00	2	28.526447178227226
2026-02-14 07:36:00+00	2	27.879355108116357
2026-02-14 07:38:00+00	2	38.70626968483724
2026-02-14 07:40:00+00	2	31.55011007563521
2026-02-14 07:42:00+00	2	36.74095657290994
2026-02-14 07:44:00+00	2	33.260781218488546
2026-02-14 07:45:00+00	2	37.149511985735074
2026-02-14 07:47:00+00	2	29.1434198931843
2026-02-14 07:49:00+00	2	41.1527590012408
2026-02-14 07:51:00+00	2	34.691628175648525
2026-02-14 07:53:00+00	2	29.75319002719113
2026-02-14 07:55:00+00	2	33.52128169719267
2026-02-14 07:57:00+00	2	35.471695438363156
2026-02-14 07:59:00+00	2	39.96930722134264
2026-02-14 07:00:00+00	3	1.6518879494723178
2026-02-14 07:02:00+00	3	2.0275274046814786
2026-02-14 07:04:00+00	3	1.726011438638493
2026-02-14 07:06:00+00	3	1.6763892219508498
2026-02-14 07:08:00+00	3	1.6470449688001807
2026-02-14 07:10:00+00	3	1.9382864782926732
2026-02-14 07:12:00+00	3	2.160141741356037
2026-02-14 07:14:00+00	3	1.8596152297160622
2026-02-14 07:15:00+00	3	1.7641845488541512
2026-02-14 07:17:00+00	3	1.6216164877483625
2026-02-14 07:19:00+00	3	2.251525475518264
2026-02-14 07:21:00+00	3	2.0392223156503997
2026-02-14 07:23:00+00	3	1.9201367409724044
2026-02-14 07:25:00+00	3	1.7176811933724376
2026-02-14 07:27:00+00	3	1.7850700760565177
2026-02-14 07:29:00+00	3	2.0653890250616227
2026-02-14 07:30:00+00	3	2.2548315413654483
2026-02-14 07:32:00+00	3	2.229368018866012
2026-02-14 07:34:00+00	3	2.1988211585546993
2026-02-14 07:36:00+00	3	1.8665207058932132
2026-02-14 07:38:00+00	3	1.9454105252679423
2026-02-14 07:40:00+00	3	1.920573542650072
2026-02-14 07:42:00+00	3	2.070121121090657
2026-02-14 07:44:00+00	3	2.3864522343349814
2026-02-14 07:45:00+00	3	2.0746957384339484
2026-02-14 07:47:00+00	3	2.191347835590386
2026-02-14 07:49:00+00	3	2.233634035855192
2026-02-14 07:51:00+00	3	1.7819361305989831
2026-02-14 07:53:00+00	3	2.3398327311286313
2026-02-14 07:55:00+00	3	2.155149953924323
2026-02-14 07:57:00+00	3	2.268414870118097
2026-02-14 07:59:00+00	3	2.0767240337514052
2026-02-14 07:00:00+00	4	0
2026-02-14 07:02:00+00	4	0
2026-02-14 07:04:00+00	4	0
2026-02-14 07:06:00+00	4	0
2026-02-14 07:08:00+00	4	0
2026-02-14 07:10:00+00	4	0
2026-02-14 07:12:00+00	4	0
2026-02-14 07:14:00+00	4	0
2026-02-14 07:15:00+00	4	0
2026-02-14 07:17:00+00	4	0
2026-02-14 07:19:00+00	4	0
2026-02-14 07:21:00+00	4	0
2026-02-14 07:23:00+00	4	0
2026-02-14 07:25:00+00	4	0
2026-02-14 07:27:00+00	4	0
2026-02-14 07:29:00+00	4	0
2026-02-14 07:30:00+00	4	0
2026-02-14 07:32:00+00	4	0
2026-02-14 07:34:00+00	4	0
2026-02-14 07:36:00+00	4	0
2026-02-14 07:38:00+00	4	0
2026-02-14 07:40:00+00	4	0
2026-02-14 07:42:00+00	4	0
2026-02-14 07:44:00+00	4	0
2026-02-14 07:45:00+00	4	0
2026-02-14 07:47:00+00	4	0
2026-02-14 07:49:00+00	4	0
2026-02-14 07:51:00+00	4	0
2026-02-14 07:53:00+00	4	0
2026-02-14 07:55:00+00	4	0
2026-02-14 07:57:00+00	4	0
2026-02-14 07:59:00+00	4	0
2026-02-14 07:00:00+00	5	0
2026-02-14 07:02:00+00	5	0
2026-02-14 07:04:00+00	5	0
2026-02-14 07:06:00+00	5	0
2026-02-14 07:08:00+00	5	0
2026-02-14 07:10:00+00	5	0
2026-02-14 07:12:00+00	5	0
2026-02-14 07:14:00+00	5	0
2026-02-14 07:15:00+00	5	22.141528329507235
2026-02-14 07:17:00+00	5	21.384830109695024
2026-02-14 07:19:00+00	5	27.971020510240887
2026-02-14 07:21:00+00	5	28.18138542783103
2026-02-14 07:23:00+00	5	30.074401092871863
2026-02-14 07:25:00+00	5	27.39203788722772
2026-02-14 07:27:00+00	5	28.95904360558991
2026-02-14 07:29:00+00	5	23.81969370286028
2026-02-14 07:30:00+00	5	0
2026-02-14 07:32:00+00	5	0
2026-02-14 07:34:00+00	5	0
2026-02-14 07:36:00+00	5	0
2026-02-14 07:38:00+00	5	0
2026-02-14 07:40:00+00	5	0
2026-02-14 07:42:00+00	5	0
2026-02-14 07:44:00+00	5	0
2026-02-14 07:45:00+00	5	64.24715408504004
2026-02-14 07:47:00+00	5	72.79016434419155
2026-02-14 07:49:00+00	5	57.415238051208355
2026-02-14 07:51:00+00	5	65.55641441252504
2026-02-14 07:53:00+00	5	68.86430283335974
2026-02-14 07:55:00+00	5	73.117739555062
2026-02-14 07:57:00+00	5	71.2684269456899
2026-02-14 07:59:00+00	5	60.93352870126042
\.


--
-- Data for Name: _hyper_2_13_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_13_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 08:00:00+00	1	138.99355257991937
2026-02-14 08:02:00+00	1	135.44529603903578
2026-02-14 08:04:00+00	1	141.59097935376275
2026-02-14 08:06:00+00	1	102.28574829816323
2026-02-14 08:08:00+00	1	107.18522927540342
2026-02-14 08:10:00+00	1	134.02102532447992
2026-02-14 08:12:00+00	1	130.25360490312457
2026-02-14 08:14:00+00	1	127.83064634676249
2026-02-14 08:15:00+00	1	121.57802388292183
2026-02-14 08:17:00+00	1	133.1365839987117
2026-02-14 08:19:00+00	1	152.3738586991449
2026-02-14 08:21:00+00	1	131.62691372209193
2026-02-14 08:23:00+00	1	165.4336035572683
2026-02-14 08:25:00+00	1	141.54253875613352
2026-02-14 08:27:00+00	1	155.60652715502917
2026-02-14 08:29:00+00	1	164.48548789579874
2026-02-14 08:30:00+00	1	164.3674365212124
2026-02-14 08:32:00+00	1	144.74584707219844
2026-02-14 08:34:00+00	1	126.68693819490545
2026-02-14 08:36:00+00	1	129.207198920676
2026-02-14 08:38:00+00	1	118.15602628733862
2026-02-14 08:40:00+00	1	140.63103563912716
2026-02-14 08:42:00+00	1	119.17255569097138
2026-02-14 08:44:00+00	1	150.109445536866
2026-02-14 08:45:00+00	1	156.17069415147995
2026-02-14 08:47:00+00	1	166.4503760866972
2026-02-14 08:49:00+00	1	129.24336202596362
2026-02-14 08:51:00+00	1	140.29481805750376
2026-02-14 08:53:00+00	1	124.6269896715156
2026-02-14 08:55:00+00	1	154.18052552826887
2026-02-14 08:57:00+00	1	157.7594475943862
2026-02-14 08:59:00+00	1	167.4533784707779
2026-02-14 08:00:00+00	2	31.183183080445136
2026-02-14 08:02:00+00	2	43.40786319970349
2026-02-14 08:04:00+00	2	30.625883488595633
2026-02-14 08:06:00+00	2	41.69021706027293
2026-02-14 08:08:00+00	2	41.89102934974389
2026-02-14 08:10:00+00	2	41.052679300871766
2026-02-14 08:12:00+00	2	33.67006442850297
2026-02-14 08:14:00+00	2	33.03748764586558
2026-02-14 08:15:00+00	2	34.78448534290526
2026-02-14 08:17:00+00	2	38.46370962497131
2026-02-14 08:19:00+00	2	40.3113353658332
2026-02-14 08:21:00+00	2	35.71038728383683
2026-02-14 08:23:00+00	2	36.069441784549625
2026-02-14 08:25:00+00	2	34.65528065389047
2026-02-14 08:27:00+00	2	42.20101750240823
2026-02-14 08:29:00+00	2	33.369942976333945
2026-02-14 08:30:00+00	2	31.9208457136218
2026-02-14 08:32:00+00	2	34.765730721812865
2026-02-14 08:34:00+00	2	39.725279599342834
2026-02-14 08:36:00+00	2	38.830406149888645
2026-02-14 08:38:00+00	2	38.856824464499944
2026-02-14 08:40:00+00	2	33.696573441554875
2026-02-14 08:42:00+00	2	36.52366857234919
2026-02-14 08:44:00+00	2	43.308581885422804
2026-02-14 08:45:00+00	2	32.37415853516541
2026-02-14 08:47:00+00	2	30.47262296752015
2026-02-14 08:49:00+00	2	40.36655988770101
2026-02-14 08:51:00+00	2	30.07756190854603
2026-02-14 08:53:00+00	2	42.1749177436165
2026-02-14 08:55:00+00	2	32.83211281929197
2026-02-14 08:57:00+00	2	31.62342880994976
2026-02-14 08:59:00+00	2	31.833598260641622
2026-02-14 08:00:00+00	3	6.187725948168828
2026-02-14 08:02:00+00	3	5.662978140306281
2026-02-14 08:04:00+00	3	5.181233601962167
2026-02-14 08:06:00+00	3	4.799486733737505
2026-02-14 08:08:00+00	3	4.430808665933323
2026-02-14 08:10:00+00	3	5.310980462974953
2026-02-14 08:12:00+00	3	5.202723652551781
2026-02-14 08:14:00+00	3	5.0700740978479715
2026-02-14 08:15:00+00	3	8.527758924859578
2026-02-14 08:17:00+00	3	7.120694696595246
2026-02-14 08:19:00+00	3	7.564017977541707
2026-02-14 08:21:00+00	3	9.308866590187144
2026-02-14 08:23:00+00	3	8.201990547573622
2026-02-14 08:25:00+00	3	6.831349382478623
2026-02-14 08:27:00+00	3	8.281456968558807
2026-02-14 08:29:00+00	3	9.680802687271905
2026-02-14 08:30:00+00	3	9.865060185672931
2026-02-14 08:32:00+00	3	9.767262322149909
2026-02-14 08:34:00+00	3	9.472677269447512
2026-02-14 08:36:00+00	3	11.161866829173633
2026-02-14 08:38:00+00	3	11.511413413226206
2026-02-14 08:40:00+00	3	10.69389966242706
2026-02-14 08:42:00+00	3	10.162357724635903
2026-02-14 08:44:00+00	3	10.488184702687903
2026-02-14 08:45:00+00	3	11.684696761526395
2026-02-14 08:47:00+00	3	14.645829010880671
2026-02-14 08:49:00+00	3	13.736697087164176
2026-02-14 08:51:00+00	3	11.855108035349938
2026-02-14 08:53:00+00	3	10.393273202032992
2026-02-14 08:55:00+00	3	10.398346276065164
2026-02-14 08:57:00+00	3	13.358925034829136
2026-02-14 08:59:00+00	3	10.20274910955159
2026-02-14 08:00:00+00	4	0
2026-02-14 08:02:00+00	4	0
2026-02-14 08:04:00+00	4	0
2026-02-14 08:06:00+00	4	0
2026-02-14 08:08:00+00	4	0
2026-02-14 08:10:00+00	4	0
2026-02-14 08:12:00+00	4	0
2026-02-14 08:14:00+00	4	0
2026-02-14 08:15:00+00	4	0
2026-02-14 08:17:00+00	4	0
2026-02-14 08:19:00+00	4	0
2026-02-14 08:21:00+00	4	0
2026-02-14 08:23:00+00	4	0
2026-02-14 08:25:00+00	4	0
2026-02-14 08:27:00+00	4	0
2026-02-14 08:29:00+00	4	0
2026-02-14 08:30:00+00	4	0
2026-02-14 08:32:00+00	4	0
2026-02-14 08:34:00+00	4	0
2026-02-14 08:36:00+00	4	0
2026-02-14 08:38:00+00	4	0
2026-02-14 08:40:00+00	4	0
2026-02-14 08:42:00+00	4	0
2026-02-14 08:44:00+00	4	0
2026-02-14 08:45:00+00	4	0
2026-02-14 08:47:00+00	4	0
2026-02-14 08:49:00+00	4	0
2026-02-14 08:51:00+00	4	0
2026-02-14 08:53:00+00	4	0
2026-02-14 08:55:00+00	4	0
2026-02-14 08:57:00+00	4	0
2026-02-14 08:59:00+00	4	0
2026-02-14 08:00:00+00	5	0
2026-02-14 08:02:00+00	5	0
2026-02-14 08:04:00+00	5	0
2026-02-14 08:06:00+00	5	0
2026-02-14 08:08:00+00	5	0
2026-02-14 08:10:00+00	5	0
2026-02-14 08:12:00+00	5	0
2026-02-14 08:14:00+00	5	0
2026-02-14 08:15:00+00	5	0
2026-02-14 08:17:00+00	5	0
2026-02-14 08:19:00+00	5	0
2026-02-14 08:21:00+00	5	0
2026-02-14 08:23:00+00	5	0
2026-02-14 08:25:00+00	5	0
2026-02-14 08:27:00+00	5	0
2026-02-14 08:29:00+00	5	0
2026-02-14 08:30:00+00	5	66.7436748627042
2026-02-14 08:32:00+00	5	60.00289256109927
2026-02-14 08:34:00+00	5	60.33000844880958
2026-02-14 08:36:00+00	5	69.82038763939065
2026-02-14 08:38:00+00	5	66.59208287730513
2026-02-14 08:40:00+00	5	67.19222734978972
2026-02-14 08:42:00+00	5	51.90534095907361
2026-02-14 08:44:00+00	5	55.65130071651867
2026-02-14 08:45:00+00	5	65.20398202134308
2026-02-14 08:47:00+00	5	63.48451457653502
2026-02-14 08:49:00+00	5	72.79310358426494
2026-02-14 08:51:00+00	5	76.57134793450942
2026-02-14 08:53:00+00	5	63.211336062374805
2026-02-14 08:55:00+00	5	58.02740886267197
2026-02-14 08:57:00+00	5	57.51664822212335
2026-02-14 08:59:00+00	5	71.55185402597421
\.


--
-- Data for Name: _hyper_2_14_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_14_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 09:00:00+00	1	135.12165328107864
2026-02-14 09:02:00+00	1	160.3419802752191
2026-02-14 09:04:00+00	1	119.01378459113262
2026-02-14 09:06:00+00	1	134.94238758356968
2026-02-14 09:08:00+00	1	154.19864338079367
2026-02-14 09:10:00+00	1	127.27148719637034
2026-02-14 09:12:00+00	1	138.53634750052427
2026-02-14 09:14:00+00	1	130.5992014811027
2026-02-14 09:15:00+00	1	160.6633782020922
2026-02-14 09:17:00+00	1	138.26167850017387
2026-02-14 09:19:00+00	1	135.13879957089483
2026-02-14 09:21:00+00	1	174.25704340017418
2026-02-14 09:23:00+00	1	185.4769296363922
2026-02-14 09:25:00+00	1	143.909041773839
2026-02-14 09:27:00+00	1	160.45814215251545
2026-02-14 09:29:00+00	1	140.41946486195522
2026-02-14 09:30:00+00	1	142.41030599458767
2026-02-14 09:32:00+00	1	146.8073303136551
2026-02-14 09:34:00+00	1	119.68575256776124
2026-02-14 09:36:00+00	1	118.14136114200069
2026-02-14 09:38:00+00	1	125.0601854098547
2026-02-14 09:40:00+00	1	159.96775872207098
2026-02-14 09:42:00+00	1	161.58487007793525
2026-02-14 09:44:00+00	1	131.65622828932771
2026-02-14 09:45:00+00	1	108.34654062425835
2026-02-14 09:47:00+00	1	139.01852447797228
2026-02-14 09:49:00+00	1	106.5482029057135
2026-02-14 09:51:00+00	1	118.57660816600003
2026-02-14 09:53:00+00	1	127.47972176342535
2026-02-14 09:55:00+00	1	102.9409461675674
2026-02-14 09:57:00+00	1	105.27105568908281
2026-02-14 09:59:00+00	1	134.8189628535502
2026-02-14 09:00:00+00	2	39.8986262237144
2026-02-14 09:02:00+00	2	32.65257395986655
2026-02-14 09:04:00+00	2	43.496425868148265
2026-02-14 09:06:00+00	2	33.26757452068854
2026-02-14 09:08:00+00	2	31.934616466216056
2026-02-14 09:10:00+00	2	31.635040807527673
2026-02-14 09:12:00+00	2	37.036099359931214
2026-02-14 09:14:00+00	2	39.975813149609756
2026-02-14 09:15:00+00	2	40.05705615842938
2026-02-14 09:17:00+00	2	40.1400451803438
2026-02-14 09:19:00+00	2	31.262453981115986
2026-02-14 09:21:00+00	2	38.16436838406552
2026-02-14 09:23:00+00	2	37.93865027630199
2026-02-14 09:25:00+00	2	31.50855258953098
2026-02-14 09:27:00+00	2	41.23526194955363
2026-02-14 09:29:00+00	2	37.71175100500881
2026-02-14 09:30:00+00	2	39.91121654320178
2026-02-14 09:32:00+00	2	39.848136798586914
2026-02-14 09:34:00+00	2	39.39434838446081
2026-02-14 09:36:00+00	2	32.316007720947304
2026-02-14 09:38:00+00	2	31.931399926207476
2026-02-14 09:40:00+00	2	33.07515274941095
2026-02-14 09:42:00+00	2	32.65253809000529
2026-02-14 09:44:00+00	2	36.42750395224488
2026-02-14 09:45:00+00	2	31.88652684097737
2026-02-14 09:47:00+00	2	28.72031530881225
2026-02-14 09:49:00+00	2	34.75528319807509
2026-02-14 09:51:00+00	2	34.3305801641891
2026-02-14 09:53:00+00	2	38.79734501866518
2026-02-14 09:55:00+00	2	32.31267498946208
2026-02-14 09:57:00+00	2	37.56967109101014
2026-02-14 09:59:00+00	2	38.21798772652346
2026-02-14 09:00:00+00	3	12.561796561302671
2026-02-14 09:02:00+00	3	14.418704479222303
2026-02-14 09:04:00+00	3	12.799182021698007
2026-02-14 09:06:00+00	3	12.136358072485299
2026-02-14 09:08:00+00	3	14.614716510912638
2026-02-14 09:10:00+00	3	13.05953447945162
2026-02-14 09:12:00+00	3	12.368181930283363
2026-02-14 09:14:00+00	3	15.332615953843137
2026-02-14 09:15:00+00	3	14.734009206411825
2026-02-14 09:17:00+00	3	18.188227479573413
2026-02-14 09:19:00+00	3	19.12118359503306
2026-02-14 09:21:00+00	3	19.012162861279464
2026-02-14 09:23:00+00	3	17.274768884591882
2026-02-14 09:25:00+00	3	16.740741971066857
2026-02-14 09:27:00+00	3	14.876152494894754
2026-02-14 09:29:00+00	3	16.189475319222073
2026-02-14 09:30:00+00	3	21.0058300624716
2026-02-14 09:32:00+00	3	15.375002686074133
2026-02-14 09:34:00+00	3	17.050421903658414
2026-02-14 09:36:00+00	3	18.787670574765077
2026-02-14 09:38:00+00	3	21.577438489669753
2026-02-14 09:40:00+00	3	19.765855849608098
2026-02-14 09:42:00+00	3	19.707690104889117
2026-02-14 09:44:00+00	3	18.996256997667246
2026-02-14 09:45:00+00	3	20.783581305593703
2026-02-14 09:47:00+00	3	20.83744228395282
2026-02-14 09:49:00+00	3	24.30656241600961
2026-02-14 09:51:00+00	3	18.368916153358168
2026-02-14 09:53:00+00	3	22.913158389291944
2026-02-14 09:55:00+00	3	20.467627509945114
2026-02-14 09:57:00+00	3	21.384977761469276
2026-02-14 09:59:00+00	3	22.2504843221464
2026-02-14 09:00:00+00	4	0
2026-02-14 09:02:00+00	4	0
2026-02-14 09:04:00+00	4	0
2026-02-14 09:06:00+00	4	0
2026-02-14 09:08:00+00	4	0
2026-02-14 09:10:00+00	4	0
2026-02-14 09:12:00+00	4	0
2026-02-14 09:14:00+00	4	0
2026-02-14 09:15:00+00	4	0
2026-02-14 09:17:00+00	4	0
2026-02-14 09:19:00+00	4	0
2026-02-14 09:21:00+00	4	0
2026-02-14 09:23:00+00	4	0
2026-02-14 09:25:00+00	4	0
2026-02-14 09:27:00+00	4	0
2026-02-14 09:29:00+00	4	0
2026-02-14 09:30:00+00	4	0
2026-02-14 09:32:00+00	4	0
2026-02-14 09:34:00+00	4	0
2026-02-14 09:36:00+00	4	0
2026-02-14 09:38:00+00	4	0
2026-02-14 09:40:00+00	4	0
2026-02-14 09:42:00+00	4	0
2026-02-14 09:44:00+00	4	0
2026-02-14 09:45:00+00	4	0
2026-02-14 09:47:00+00	4	0
2026-02-14 09:49:00+00	4	0
2026-02-14 09:51:00+00	4	0
2026-02-14 09:53:00+00	4	0
2026-02-14 09:55:00+00	4	0
2026-02-14 09:57:00+00	4	0
2026-02-14 09:59:00+00	4	0
2026-02-14 09:00:00+00	5	0
2026-02-14 09:02:00+00	5	0
2026-02-14 09:04:00+00	5	0
2026-02-14 09:06:00+00	5	0
2026-02-14 09:08:00+00	5	0
2026-02-14 09:10:00+00	5	0
2026-02-14 09:12:00+00	5	0
2026-02-14 09:14:00+00	5	0
2026-02-14 09:15:00+00	5	36.11507661814212
2026-02-14 09:17:00+00	5	37.59868875792794
2026-02-14 09:19:00+00	5	36.49307911265064
2026-02-14 09:21:00+00	5	43.51745657387707
2026-02-14 09:23:00+00	5	49.76529728361708
2026-02-14 09:25:00+00	5	46.072459107690364
2026-02-14 09:27:00+00	5	41.137994660448804
2026-02-14 09:29:00+00	5	41.75004536896538
2026-02-14 09:30:00+00	5	0
2026-02-14 09:32:00+00	5	0
2026-02-14 09:34:00+00	5	0
2026-02-14 09:36:00+00	5	0
2026-02-14 09:38:00+00	5	0
2026-02-14 09:40:00+00	5	0
2026-02-14 09:42:00+00	5	0
2026-02-14 09:44:00+00	5	0
2026-02-14 09:45:00+00	5	0
2026-02-14 09:47:00+00	5	0
2026-02-14 09:49:00+00	5	0
2026-02-14 09:51:00+00	5	0
2026-02-14 09:53:00+00	5	0
2026-02-14 09:55:00+00	5	0
2026-02-14 09:57:00+00	5	0
2026-02-14 09:59:00+00	5	0
\.


--
-- Data for Name: _hyper_2_15_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_15_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 10:00:00+00	1	110.0742918526296
2026-02-14 10:02:00+00	1	130.0868119971061
2026-02-14 10:04:00+00	1	160.2577592238768
2026-02-14 10:06:00+00	1	147.89962555868527
2026-02-14 10:08:00+00	1	150.82432236445044
2026-02-14 10:10:00+00	1	133.78885149237956
2026-02-14 10:12:00+00	1	159.95582207153515
2026-02-14 10:14:00+00	1	131.27217729966478
2026-02-14 10:15:00+00	1	128.20155794144904
2026-02-14 10:17:00+00	1	161.92565686515712
2026-02-14 10:19:00+00	1	117.93610646511418
2026-02-14 10:21:00+00	1	126.03797408303915
2026-02-14 10:23:00+00	1	134.91639885686308
2026-02-14 10:25:00+00	1	166.72092439996007
2026-02-14 10:27:00+00	1	135.88815177234738
2026-02-14 10:29:00+00	1	156.1056532785357
2026-02-14 10:30:00+00	1	119.15952870613512
2026-02-14 10:32:00+00	1	121.28842566805513
2026-02-14 10:34:00+00	1	136.58379326406862
2026-02-14 10:36:00+00	1	122.93771431272417
2026-02-14 10:38:00+00	1	136.60474687597954
2026-02-14 10:40:00+00	1	130.38590620289887
2026-02-14 10:42:00+00	1	135.50031987148583
2026-02-14 10:44:00+00	1	116.93922983468963
2026-02-14 10:45:00+00	1	134.1209293733294
2026-02-14 10:47:00+00	1	138.05399006015836
2026-02-14 10:49:00+00	1	108.82821215053426
2026-02-14 10:51:00+00	1	129.50015608723524
2026-02-14 10:53:00+00	1	138.70386021932134
2026-02-14 10:55:00+00	1	120.89293535040896
2026-02-14 10:57:00+00	1	112.25796726865448
2026-02-14 10:59:00+00	1	136.8094467232029
2026-02-14 10:00:00+00	2	41.59078599988793
2026-02-14 10:02:00+00	2	46.77657987979668
2026-02-14 10:04:00+00	2	38.30201263760653
2026-02-14 10:06:00+00	2	33.21182909588527
2026-02-14 10:08:00+00	2	32.763196718295276
2026-02-14 10:10:00+00	2	38.52542388058817
2026-02-14 10:12:00+00	2	35.76144285918599
2026-02-14 10:14:00+00	2	36.30400372250782
2026-02-14 10:15:00+00	2	34.68577504241623
2026-02-14 10:17:00+00	2	39.93626191436846
2026-02-14 10:19:00+00	2	42.11050583703382
2026-02-14 10:21:00+00	2	34.316843120697186
2026-02-14 10:23:00+00	2	45.472542824715
2026-02-14 10:25:00+00	2	35.947264699403995
2026-02-14 10:27:00+00	2	44.30869909425571
2026-02-14 10:29:00+00	2	40.19818032770719
2026-02-14 10:30:00+00	2	42.844696182867715
2026-02-14 10:32:00+00	2	45.08444275214643
2026-02-14 10:34:00+00	2	43.83242437440783
2026-02-14 10:36:00+00	2	45.21627754958059
2026-02-14 10:38:00+00	2	39.30562355309807
2026-02-14 10:40:00+00	2	34.88745261556722
2026-02-14 10:42:00+00	2	37.96599009642461
2026-02-14 10:44:00+00	2	42.675734422289004
2026-02-14 10:45:00+00	2	39.024908993156075
2026-02-14 10:47:00+00	2	35.91305295798591
2026-02-14 10:49:00+00	2	38.57314418432888
2026-02-14 10:51:00+00	2	35.66294404771833
2026-02-14 10:53:00+00	2	30.614197997157312
2026-02-14 10:55:00+00	2	35.66335292506235
2026-02-14 10:57:00+00	2	35.843931683355315
2026-02-14 10:59:00+00	2	38.7958326493725
2026-02-14 10:00:00+00	3	25.12489796295549
2026-02-14 10:02:00+00	3	25.520721103726622
2026-02-14 10:04:00+00	3	24.74844793214228
2026-02-14 10:06:00+00	3	18.595406073006842
2026-02-14 10:08:00+00	3	26.0194416950323
2026-02-14 10:10:00+00	3	21.246784643712004
2026-02-14 10:12:00+00	3	26.02167114828326
2026-02-14 10:14:00+00	3	25.80255199670283
2026-02-14 10:15:00+00	3	26.020849298066725
2026-02-14 10:17:00+00	3	27.048498826196585
2026-02-14 10:19:00+00	3	26.795469187389518
2026-02-14 10:21:00+00	3	29.995667102440684
2026-02-14 10:23:00+00	3	22.740642321027583
2026-02-14 10:25:00+00	3	24.248110847686657
2026-02-14 10:27:00+00	3	29.613376643514925
2026-02-14 10:29:00+00	3	30.130301589746466
2026-02-14 10:30:00+00	3	20.978626540321233
2026-02-14 10:32:00+00	3	24.27781017485363
2026-02-14 10:34:00+00	3	22.114867691224255
2026-02-14 10:36:00+00	3	27.373223824085155
2026-02-14 10:38:00+00	3	24.830130094472718
2026-02-14 10:40:00+00	3	27.130050675350553
2026-02-14 10:42:00+00	3	22.631752097344492
2026-02-14 10:44:00+00	3	22.02089432718286
2026-02-14 10:45:00+00	3	24.206967637550388
2026-02-14 10:47:00+00	3	31.40780663838898
2026-02-14 10:49:00+00	3	27.108433186818655
2026-02-14 10:51:00+00	3	26.959947590524408
2026-02-14 10:53:00+00	3	32.31232719095606
2026-02-14 10:55:00+00	3	23.570573799718197
2026-02-14 10:57:00+00	3	25.997099712289074
2026-02-14 10:59:00+00	3	28.558561770930762
2026-02-14 10:00:00+00	4	0
2026-02-14 10:02:00+00	4	0
2026-02-14 10:04:00+00	4	0
2026-02-14 10:06:00+00	4	0
2026-02-14 10:08:00+00	4	0
2026-02-14 10:10:00+00	4	0
2026-02-14 10:12:00+00	4	0
2026-02-14 10:14:00+00	4	0
2026-02-14 10:15:00+00	4	0
2026-02-14 10:17:00+00	4	0
2026-02-14 10:19:00+00	4	0
2026-02-14 10:21:00+00	4	0
2026-02-14 10:23:00+00	4	0
2026-02-14 10:25:00+00	4	0
2026-02-14 10:27:00+00	4	0
2026-02-14 10:29:00+00	4	0
2026-02-14 10:30:00+00	4	0
2026-02-14 10:32:00+00	4	0
2026-02-14 10:34:00+00	4	0
2026-02-14 10:36:00+00	4	0
2026-02-14 10:38:00+00	4	0
2026-02-14 10:40:00+00	4	0
2026-02-14 10:42:00+00	4	0
2026-02-14 10:44:00+00	4	0
2026-02-14 10:45:00+00	4	0
2026-02-14 10:47:00+00	4	0
2026-02-14 10:49:00+00	4	0
2026-02-14 10:51:00+00	4	0
2026-02-14 10:53:00+00	4	0
2026-02-14 10:55:00+00	4	0
2026-02-14 10:57:00+00	4	0
2026-02-14 10:59:00+00	4	0
2026-02-14 10:00:00+00	5	0
2026-02-14 10:02:00+00	5	0
2026-02-14 10:04:00+00	5	0
2026-02-14 10:06:00+00	5	0
2026-02-14 10:08:00+00	5	0
2026-02-14 10:10:00+00	5	0
2026-02-14 10:12:00+00	5	0
2026-02-14 10:14:00+00	5	0
2026-02-14 10:15:00+00	5	82.1643684907401
2026-02-14 10:17:00+00	5	58.2877738155738
2026-02-14 10:19:00+00	5	64.97119129959549
2026-02-14 10:21:00+00	5	81.8719823129284
2026-02-14 10:23:00+00	5	60.686921274445936
2026-02-14 10:25:00+00	5	67.1196672948177
2026-02-14 10:27:00+00	5	79.0042708706645
2026-02-14 10:29:00+00	5	56.97175479405431
2026-02-14 10:30:00+00	5	0
2026-02-14 10:32:00+00	5	0
2026-02-14 10:34:00+00	5	0
2026-02-14 10:36:00+00	5	0
2026-02-14 10:38:00+00	5	0
2026-02-14 10:40:00+00	5	0
2026-02-14 10:42:00+00	5	0
2026-02-14 10:44:00+00	5	0
2026-02-14 10:45:00+00	5	0
2026-02-14 10:47:00+00	5	0
2026-02-14 10:49:00+00	5	0
2026-02-14 10:51:00+00	5	0
2026-02-14 10:53:00+00	5	0
2026-02-14 10:55:00+00	5	0
2026-02-14 10:57:00+00	5	0
2026-02-14 10:59:00+00	5	0
\.


--
-- Data for Name: _hyper_2_16_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_16_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 11:00:00+00	1	153.06819480678746
2026-02-14 11:02:00+00	1	159.80673311678808
2026-02-14 11:04:00+00	1	124.29042494574871
2026-02-14 11:06:00+00	1	131.21758227603297
2026-02-14 11:08:00+00	1	142.29076417780053
2026-02-14 11:10:00+00	1	150.8253497773554
2026-02-14 11:12:00+00	1	154.18802932821657
2026-02-14 11:14:00+00	1	121.59745225747402
2026-02-14 11:15:00+00	1	121.7515793784996
2026-02-14 11:17:00+00	1	130.61451382287115
2026-02-14 11:19:00+00	1	157.9200111016424
2026-02-14 11:21:00+00	1	132.8714313273099
2026-02-14 11:23:00+00	1	114.89833145466822
2026-02-14 11:25:00+00	1	148.18000271748886
2026-02-14 11:27:00+00	1	146.6061831429237
2026-02-14 11:29:00+00	1	141.18007388446506
2026-02-14 11:30:00+00	1	152.6824664111391
2026-02-14 11:32:00+00	1	113.78843820884042
2026-02-14 11:34:00+00	1	161.83157597906433
2026-02-14 11:36:00+00	1	137.49994475651332
2026-02-14 11:38:00+00	1	115.38515605521
2026-02-14 11:40:00+00	1	132.66509147710224
2026-02-14 11:42:00+00	1	115.79015526434533
2026-02-14 11:44:00+00	1	149.22482103466157
2026-02-14 11:45:00+00	1	155.975490904549
2026-02-14 11:47:00+00	1	158.32968121895996
2026-02-14 11:49:00+00	1	156.78065895816482
2026-02-14 11:51:00+00	1	151.01035268171003
2026-02-14 11:53:00+00	1	182.98330677329085
2026-02-14 11:55:00+00	1	166.36012428339504
2026-02-14 11:57:00+00	1	146.49090510910779
2026-02-14 11:59:00+00	1	139.13202624507034
2026-02-14 11:00:00+00	2	43.32543138345441
2026-02-14 11:02:00+00	2	31.756923506891557
2026-02-14 11:04:00+00	2	30.993534718151082
2026-02-14 11:06:00+00	2	39.79031702159624
2026-02-14 11:08:00+00	2	39.82771450144296
2026-02-14 11:10:00+00	2	34.891505769640624
2026-02-14 11:12:00+00	2	39.29599251268916
2026-02-14 11:14:00+00	2	30.072469734723978
2026-02-14 11:15:00+00	2	30.047797694726043
2026-02-14 11:17:00+00	2	27.570837058665283
2026-02-14 11:19:00+00	2	35.685927561732505
2026-02-14 11:21:00+00	2	28.28104571673988
2026-02-14 11:23:00+00	2	30.47819095866071
2026-02-14 11:25:00+00	2	35.93041376636921
2026-02-14 11:27:00+00	2	30.263855570020027
2026-02-14 11:29:00+00	2	39.240250599267306
2026-02-14 11:30:00+00	2	33.84183131797048
2026-02-14 11:32:00+00	2	38.342333984097124
2026-02-14 11:34:00+00	2	33.216620992331634
2026-02-14 11:36:00+00	2	41.952979233985
2026-02-14 11:38:00+00	2	46.14515417397784
2026-02-14 11:40:00+00	2	33.93882541749108
2026-02-14 11:42:00+00	2	33.19947040451632
2026-02-14 11:44:00+00	2	40.02252765202279
2026-02-14 11:45:00+00	2	39.52120998251123
2026-02-14 11:47:00+00	2	36.19275019615171
2026-02-14 11:49:00+00	2	45.1260677319127
2026-02-14 11:51:00+00	2	44.032315584889794
2026-02-14 11:53:00+00	2	30.96652041438262
2026-02-14 11:55:00+00	2	41.21362017006948
2026-02-14 11:57:00+00	2	36.39495903910017
2026-02-14 11:59:00+00	2	43.401080861806086
2026-02-14 11:00:00+00	3	24.1958596995668
2026-02-14 11:02:00+00	3	21.76293793900191
2026-02-14 11:04:00+00	3	27.960282827907896
2026-02-14 11:06:00+00	3	26.36518181849353
2026-02-14 11:08:00+00	3	22.967384731079488
2026-02-14 11:10:00+00	3	25.393118096081295
2026-02-14 11:12:00+00	3	27.21739302495358
2026-02-14 11:14:00+00	3	23.747676161757656
2026-02-14 11:15:00+00	3	31.100711365263702
2026-02-14 11:17:00+00	3	25.385841712826064
2026-02-14 11:19:00+00	3	27.202327569597752
2026-02-14 11:21:00+00	3	35.43147452739275
2026-02-14 11:23:00+00	3	25.149731225854364
2026-02-14 11:25:00+00	3	32.20656682208652
2026-02-14 11:27:00+00	3	28.083659105698697
2026-02-14 11:29:00+00	3	32.92106218463239
2026-02-14 11:30:00+00	3	27.532139596407028
2026-02-14 11:32:00+00	3	25.296706306548412
2026-02-14 11:34:00+00	3	31.263820089291567
2026-02-14 11:36:00+00	3	26.319291961572397
2026-02-14 11:38:00+00	3	22.185135215029455
2026-02-14 11:40:00+00	3	29.042896886642016
2026-02-14 11:42:00+00	3	25.134237938943293
2026-02-14 11:44:00+00	3	22.86563418336189
2026-02-14 11:45:00+00	3	35.005241132448475
2026-02-14 11:47:00+00	3	33.800182677645594
2026-02-14 11:49:00+00	3	27.671117824652224
2026-02-14 11:51:00+00	3	33.874909545882474
2026-02-14 11:53:00+00	3	39.24585204866591
2026-02-14 11:55:00+00	3	39.09576829711969
2026-02-14 11:57:00+00	3	32.56847622423856
2026-02-14 11:59:00+00	3	32.86615940898813
2026-02-14 11:00:00+00	4	0
2026-02-14 11:02:00+00	4	0
2026-02-14 11:04:00+00	4	0
2026-02-14 11:06:00+00	4	0
2026-02-14 11:08:00+00	4	0
2026-02-14 11:10:00+00	4	0
2026-02-14 11:12:00+00	4	0
2026-02-14 11:14:00+00	4	0
2026-02-14 11:15:00+00	4	0
2026-02-14 11:17:00+00	4	0
2026-02-14 11:19:00+00	4	0
2026-02-14 11:21:00+00	4	0
2026-02-14 11:23:00+00	4	0
2026-02-14 11:25:00+00	4	0
2026-02-14 11:27:00+00	4	0
2026-02-14 11:29:00+00	4	0
2026-02-14 11:30:00+00	4	0
2026-02-14 11:32:00+00	4	0
2026-02-14 11:34:00+00	4	0
2026-02-14 11:36:00+00	4	0
2026-02-14 11:38:00+00	4	0
2026-02-14 11:40:00+00	4	0
2026-02-14 11:42:00+00	4	0
2026-02-14 11:44:00+00	4	0
2026-02-14 11:45:00+00	4	0
2026-02-14 11:47:00+00	4	0
2026-02-14 11:49:00+00	4	0
2026-02-14 11:51:00+00	4	0
2026-02-14 11:53:00+00	4	0
2026-02-14 11:55:00+00	4	0
2026-02-14 11:57:00+00	4	0
2026-02-14 11:59:00+00	4	0
2026-02-14 11:00:00+00	5	41.69507089496624
2026-02-14 11:02:00+00	5	41.4297321692769
2026-02-14 11:04:00+00	5	42.96887867279418
2026-02-14 11:06:00+00	5	34.80891105384873
2026-02-14 11:08:00+00	5	36.41091876946085
2026-02-14 11:10:00+00	5	35.54966750455829
2026-02-14 11:12:00+00	5	40.64920485741253
2026-02-14 11:14:00+00	5	40.285945603392115
2026-02-14 11:15:00+00	5	0
2026-02-14 11:17:00+00	5	0
2026-02-14 11:19:00+00	5	0
2026-02-14 11:21:00+00	5	0
2026-02-14 11:23:00+00	5	0
2026-02-14 11:25:00+00	5	0
2026-02-14 11:27:00+00	5	0
2026-02-14 11:29:00+00	5	0
2026-02-14 11:30:00+00	5	0
2026-02-14 11:32:00+00	5	0
2026-02-14 11:34:00+00	5	0
2026-02-14 11:36:00+00	5	0
2026-02-14 11:38:00+00	5	0
2026-02-14 11:40:00+00	5	0
2026-02-14 11:42:00+00	5	0
2026-02-14 11:44:00+00	5	0
2026-02-14 11:45:00+00	5	0
2026-02-14 11:47:00+00	5	0
2026-02-14 11:49:00+00	5	0
2026-02-14 11:51:00+00	5	0
2026-02-14 11:53:00+00	5	0
2026-02-14 11:55:00+00	5	0
2026-02-14 11:57:00+00	5	0
2026-02-14 11:59:00+00	5	0
\.


--
-- Data for Name: _hyper_2_17_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_17_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 12:00:00+00	1	146.10998593351042
2026-02-14 12:02:00+00	1	150.30245799851136
2026-02-14 12:04:00+00	1	119.98883717872408
2026-02-14 12:06:00+00	1	166.6840432173235
2026-02-14 12:08:00+00	1	151.09103810452987
2026-02-14 12:10:00+00	1	126.89066523365635
2026-02-14 12:12:00+00	1	132.60486083454418
2026-02-14 12:14:00+00	1	125.43915053547175
2026-02-14 12:15:00+00	1	145.94409873897655
2026-02-14 12:17:00+00	1	123.9443541409881
2026-02-14 12:19:00+00	1	142.35126106080108
2026-02-14 12:21:00+00	1	107.98067915228177
2026-02-14 12:23:00+00	1	108.65350455449976
2026-02-14 12:25:00+00	1	123.69888570039737
2026-02-14 12:27:00+00	1	133.89329194894148
2026-02-14 12:29:00+00	1	123.34823070645301
2026-02-14 12:30:00+00	1	157.80469946116943
2026-02-14 12:32:00+00	1	154.28954480628488
2026-02-14 12:34:00+00	1	130.2365686785732
2026-02-14 12:36:00+00	1	129.91844591397492
2026-02-14 12:38:00+00	1	109.2673460786728
2026-02-14 12:40:00+00	1	139.48407676562525
2026-02-14 12:42:00+00	1	110.06574113914937
2026-02-14 12:44:00+00	1	138.08549964366614
2026-02-14 12:45:00+00	1	161.4143208567132
2026-02-14 12:47:00+00	1	158.26421046663506
2026-02-14 12:49:00+00	1	158.998167213522
2026-02-14 12:51:00+00	1	126.86885652195431
2026-02-14 12:53:00+00	1	132.77052292255527
2026-02-14 12:55:00+00	1	135.04674688406612
2026-02-14 12:57:00+00	1	156.05905973557896
2026-02-14 12:59:00+00	1	150.4550812228379
2026-02-14 12:00:00+00	2	35.88056142371122
2026-02-14 12:02:00+00	2	30.01156743544054
2026-02-14 12:04:00+00	2	33.88213398618934
2026-02-14 12:06:00+00	2	39.86010062959344
2026-02-14 12:08:00+00	2	33.21138133938911
2026-02-14 12:10:00+00	2	39.49973828330845
2026-02-14 12:12:00+00	2	32.24876473895923
2026-02-14 12:14:00+00	2	39.3588400185968
2026-02-14 12:15:00+00	2	41.238584868624564
2026-02-14 12:17:00+00	2	38.76511287228138
2026-02-14 12:19:00+00	2	40.50929507786263
2026-02-14 12:21:00+00	2	31.150048450787377
2026-02-14 12:23:00+00	2	40.724283707258415
2026-02-14 12:25:00+00	2	31.19043681586768
2026-02-14 12:27:00+00	2	31.826838256518755
2026-02-14 12:29:00+00	2	37.95547477273835
2026-02-14 12:30:00+00	2	30.50492824147488
2026-02-14 12:32:00+00	2	34.3135600708488
2026-02-14 12:34:00+00	2	32.78465361486611
2026-02-14 12:36:00+00	2	34.99892333179434
2026-02-14 12:38:00+00	2	28.459481050121326
2026-02-14 12:40:00+00	2	30.644864027782642
2026-02-14 12:42:00+00	2	35.63996377255615
2026-02-14 12:44:00+00	2	37.40266389339261
2026-02-14 12:45:00+00	2	30.026151333721863
2026-02-14 12:47:00+00	2	32.80521227605165
2026-02-14 12:49:00+00	2	35.34681435929467
2026-02-14 12:51:00+00	2	34.42079233418017
2026-02-14 12:53:00+00	2	39.940204512707915
2026-02-14 12:55:00+00	2	39.868868591100416
2026-02-14 12:57:00+00	2	32.366383205510644
2026-02-14 12:59:00+00	2	40.906662469489035
2026-02-14 12:00:00+00	3	37.75196573083844
2026-02-14 12:02:00+00	3	40.20982126023908
2026-02-14 12:04:00+00	3	37.0306813266617
2026-02-14 12:06:00+00	3	36.04346181995448
2026-02-14 12:08:00+00	3	29.37000299406226
2026-02-14 12:10:00+00	3	36.464060929445544
2026-02-14 12:12:00+00	3	33.0301797771051
2026-02-14 12:14:00+00	3	35.58940793867543
2026-02-14 12:15:00+00	3	24.766714271116076
2026-02-14 12:17:00+00	3	28.800839094724868
2026-02-14 12:19:00+00	3	31.749440360618355
2026-02-14 12:21:00+00	3	26.462699944944475
2026-02-14 12:23:00+00	3	30.822867909444764
2026-02-14 12:25:00+00	3	24.95750058190923
2026-02-14 12:27:00+00	3	30.232390613516273
2026-02-14 12:29:00+00	3	26.035618173307732
2026-02-14 12:30:00+00	3	32.46299257017955
2026-02-14 12:32:00+00	3	29.226998679456784
2026-02-14 12:34:00+00	3	32.95546495311883
2026-02-14 12:36:00+00	3	30.685326463323573
2026-02-14 12:38:00+00	3	37.68996179417893
2026-02-14 12:40:00+00	3	33.157718075877256
2026-02-14 12:42:00+00	3	34.751727850491406
2026-02-14 12:44:00+00	3	35.998574746239804
2026-02-14 12:45:00+00	3	28.847369347738926
2026-02-14 12:47:00+00	3	31.209714813290006
2026-02-14 12:49:00+00	3	29.868191505703933
2026-02-14 12:51:00+00	3	26.11487373460399
2026-02-14 12:53:00+00	3	29.727669890858586
2026-02-14 12:55:00+00	3	29.413788901688704
2026-02-14 12:57:00+00	3	35.30387169788498
2026-02-14 12:59:00+00	3	31.85030054668402
2026-02-14 12:00:00+00	4	0
2026-02-14 12:02:00+00	4	0
2026-02-14 12:04:00+00	4	0
2026-02-14 12:06:00+00	4	0
2026-02-14 12:08:00+00	4	0
2026-02-14 12:10:00+00	4	0
2026-02-14 12:12:00+00	4	0
2026-02-14 12:14:00+00	4	0
2026-02-14 12:15:00+00	4	0
2026-02-14 12:17:00+00	4	0
2026-02-14 12:19:00+00	4	0
2026-02-14 12:21:00+00	4	0
2026-02-14 12:23:00+00	4	0
2026-02-14 12:25:00+00	4	0
2026-02-14 12:27:00+00	4	0
2026-02-14 12:29:00+00	4	0
2026-02-14 12:30:00+00	4	0
2026-02-14 12:32:00+00	4	0
2026-02-14 12:34:00+00	4	0
2026-02-14 12:36:00+00	4	0
2026-02-14 12:38:00+00	4	0
2026-02-14 12:40:00+00	4	0
2026-02-14 12:42:00+00	4	0
2026-02-14 12:44:00+00	4	0
2026-02-14 12:45:00+00	4	0
2026-02-14 12:47:00+00	4	0
2026-02-14 12:49:00+00	4	0
2026-02-14 12:51:00+00	4	0
2026-02-14 12:53:00+00	4	0
2026-02-14 12:55:00+00	4	0
2026-02-14 12:57:00+00	4	0
2026-02-14 12:59:00+00	4	0
2026-02-14 12:00:00+00	5	0
2026-02-14 12:02:00+00	5	0
2026-02-14 12:04:00+00	5	0
2026-02-14 12:06:00+00	5	0
2026-02-14 12:08:00+00	5	0
2026-02-14 12:10:00+00	5	0
2026-02-14 12:12:00+00	5	0
2026-02-14 12:14:00+00	5	0
2026-02-14 12:15:00+00	5	74.62287011000686
2026-02-14 12:17:00+00	5	54.069146166421
2026-02-14 12:19:00+00	5	64.40362935985091
2026-02-14 12:21:00+00	5	70.24284826369636
2026-02-14 12:23:00+00	5	55.24556712044983
2026-02-14 12:25:00+00	5	58.07172492424354
2026-02-14 12:27:00+00	5	79.0856608692571
2026-02-14 12:29:00+00	5	60.754514873339524
2026-02-14 12:30:00+00	5	23.073095473410127
2026-02-14 12:32:00+00	5	21.892936972463335
2026-02-14 12:34:00+00	5	20.92220340405989
2026-02-14 12:36:00+00	5	25.242291370820638
2026-02-14 12:38:00+00	5	26.924137376698468
2026-02-14 12:40:00+00	5	21.99191822125971
2026-02-14 12:42:00+00	5	23.189528093688974
2026-02-14 12:44:00+00	5	23.194399620977414
2026-02-14 12:45:00+00	5	0
2026-02-14 12:47:00+00	5	0
2026-02-14 12:49:00+00	5	0
2026-02-14 12:51:00+00	5	0
2026-02-14 12:53:00+00	5	0
2026-02-14 12:55:00+00	5	0
2026-02-14 12:57:00+00	5	0
2026-02-14 12:59:00+00	5	0
\.


--
-- Data for Name: _hyper_2_18_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_18_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 13:00:00+00	1	128.79811373217365
2026-02-14 13:02:00+00	1	147.71831760756868
2026-02-14 13:04:00+00	1	153.1815372421972
2026-02-14 13:06:00+00	1	119.87658611442791
2026-02-14 13:08:00+00	1	141.39491845762012
2026-02-14 13:10:00+00	1	125.37470164167759
2026-02-14 13:12:00+00	1	132.28550256602665
2026-02-14 13:14:00+00	1	110.96016289715641
2026-02-14 13:15:00+00	1	157.03522512627697
2026-02-14 13:17:00+00	1	142.9942807131417
2026-02-14 13:19:00+00	1	147.08968056396782
2026-02-14 13:21:00+00	1	124.93416828873386
2026-02-14 13:23:00+00	1	123.80125779835159
2026-02-14 13:25:00+00	1	119.39422436778557
2026-02-14 13:27:00+00	1	116.36489109142346
2026-02-14 13:29:00+00	1	138.21874739360342
2026-02-14 13:30:00+00	1	120.82589189516314
2026-02-14 13:32:00+00	1	156.47429881139695
2026-02-14 13:34:00+00	1	164.2994711006724
2026-02-14 13:36:00+00	1	120.41043708329033
2026-02-14 13:38:00+00	1	128.14385922836547
2026-02-14 13:40:00+00	1	134.41813739306514
2026-02-14 13:42:00+00	1	152.09716623733672
2026-02-14 13:44:00+00	1	154.37317426097434
2026-02-14 13:45:00+00	1	104.90636752887697
2026-02-14 13:47:00+00	1	109.1685005227819
2026-02-14 13:49:00+00	1	136.65431420179746
2026-02-14 13:51:00+00	1	109.73073162092442
2026-02-14 13:53:00+00	1	128.67650592360755
2026-02-14 13:55:00+00	1	121.89153857666582
2026-02-14 13:57:00+00	1	102.37405268993778
2026-02-14 13:59:00+00	1	147.1079986269527
2026-02-14 13:00:00+00	2	36.77841187529198
2026-02-14 13:02:00+00	2	33.92585685161294
2026-02-14 13:04:00+00	2	42.57522945626698
2026-02-14 13:06:00+00	2	36.484508405211926
2026-02-14 13:08:00+00	2	31.368272151395246
2026-02-14 13:10:00+00	2	42.36485850636246
2026-02-14 13:12:00+00	2	39.91659115879366
2026-02-14 13:14:00+00	2	31.710565307327613
2026-02-14 13:15:00+00	2	37.1128653746397
2026-02-14 13:17:00+00	2	31.346742289143222
2026-02-14 13:19:00+00	2	34.93161410788532
2026-02-14 13:21:00+00	2	35.71929939400159
2026-02-14 13:23:00+00	2	42.843579559604
2026-02-14 13:25:00+00	2	35.34722639444212
2026-02-14 13:27:00+00	2	44.04780658698781
2026-02-14 13:29:00+00	2	35.24894946622731
2026-02-14 13:30:00+00	2	32.23096641485579
2026-02-14 13:32:00+00	2	35.30351011202302
2026-02-14 13:34:00+00	2	38.64311531128662
2026-02-14 13:36:00+00	2	33.124871748031445
2026-02-14 13:38:00+00	2	33.12503061440708
2026-02-14 13:40:00+00	2	38.21398076192932
2026-02-14 13:42:00+00	2	40.14055048917183
2026-02-14 13:44:00+00	2	37.28374979003294
2026-02-14 13:45:00+00	2	43.1157683511525
2026-02-14 13:47:00+00	2	36.12432446540084
2026-02-14 13:49:00+00	2	47.422197782591255
2026-02-14 13:51:00+00	2	37.0497243105113
2026-02-14 13:53:00+00	2	39.836479593856566
2026-02-14 13:55:00+00	2	32.89134866201656
2026-02-14 13:57:00+00	2	42.035204293615756
2026-02-14 13:59:00+00	2	43.68552270059
2026-02-14 13:00:00+00	3	37.2230083450209
2026-02-14 13:02:00+00	3	28.60649938077785
2026-02-14 13:04:00+00	3	35.43615863003981
2026-02-14 13:06:00+00	3	38.26077948702312
2026-02-14 13:08:00+00	3	37.83914616591289
2026-02-14 13:10:00+00	3	28.965409930018165
2026-02-14 13:12:00+00	3	34.87659988596606
2026-02-14 13:14:00+00	3	38.42006137816
2026-02-14 13:15:00+00	3	27.480308948009796
2026-02-14 13:17:00+00	3	28.188943415835368
2026-02-14 13:19:00+00	3	31.606649668349974
2026-02-14 13:21:00+00	3	30.672566964625176
2026-02-14 13:23:00+00	3	31.84944641518827
2026-02-14 13:25:00+00	3	29.722511769936887
2026-02-14 13:27:00+00	3	26.599523273155633
2026-02-14 13:29:00+00	3	31.781236883075728
2026-02-14 13:30:00+00	3	32.87257860427543
2026-02-14 13:32:00+00	3	29.544321528422568
2026-02-14 13:34:00+00	3	32.251160822063284
2026-02-14 13:36:00+00	3	33.474466434484334
2026-02-14 13:38:00+00	3	27.816972553169844
2026-02-14 13:40:00+00	3	24.866170848794635
2026-02-14 13:42:00+00	3	28.949840503718743
2026-02-14 13:44:00+00	3	26.535056845676774
2026-02-14 13:45:00+00	3	24.827796133704084
2026-02-14 13:47:00+00	3	23.938184694589136
2026-02-14 13:49:00+00	3	27.074031191615916
2026-02-14 13:51:00+00	3	28.810303417034223
2026-02-14 13:53:00+00	3	27.59262035613216
2026-02-14 13:55:00+00	3	21.701374467947954
2026-02-14 13:57:00+00	3	29.32802583249025
2026-02-14 13:59:00+00	3	25.296362913448586
2026-02-14 13:00:00+00	4	0
2026-02-14 13:02:00+00	4	0
2026-02-14 13:04:00+00	4	0
2026-02-14 13:06:00+00	4	0
2026-02-14 13:08:00+00	4	0
2026-02-14 13:10:00+00	4	0
2026-02-14 13:12:00+00	4	0
2026-02-14 13:14:00+00	4	0
2026-02-14 13:15:00+00	4	0
2026-02-14 13:17:00+00	4	0
2026-02-14 13:19:00+00	4	0
2026-02-14 13:21:00+00	4	0
2026-02-14 13:23:00+00	4	0
2026-02-14 13:25:00+00	4	0
2026-02-14 13:27:00+00	4	0
2026-02-14 13:29:00+00	4	0
2026-02-14 13:30:00+00	4	0
2026-02-14 13:32:00+00	4	0
2026-02-14 13:34:00+00	4	0
2026-02-14 13:36:00+00	4	0
2026-02-14 13:38:00+00	4	0
2026-02-14 13:40:00+00	4	0
2026-02-14 13:42:00+00	4	0
2026-02-14 13:44:00+00	4	0
2026-02-14 13:45:00+00	4	0
2026-02-14 13:47:00+00	4	0
2026-02-14 13:49:00+00	4	0
2026-02-14 13:51:00+00	4	0
2026-02-14 13:53:00+00	4	0
2026-02-14 13:55:00+00	4	0
2026-02-14 13:57:00+00	4	0
2026-02-14 13:59:00+00	4	0
2026-02-14 13:00:00+00	5	0
2026-02-14 13:02:00+00	5	0
2026-02-14 13:04:00+00	5	0
2026-02-14 13:06:00+00	5	0
2026-02-14 13:08:00+00	5	0
2026-02-14 13:10:00+00	5	0
2026-02-14 13:12:00+00	5	0
2026-02-14 13:14:00+00	5	0
2026-02-14 13:15:00+00	5	55.24899207277942
2026-02-14 13:17:00+00	5	46.71245334147275
2026-02-14 13:19:00+00	5	58.82731831266765
2026-02-14 13:21:00+00	5	58.7143920637274
2026-02-14 13:23:00+00	5	41.683410886360946
2026-02-14 13:25:00+00	5	45.028130047937736
2026-02-14 13:27:00+00	5	47.66468894501542
2026-02-14 13:29:00+00	5	57.22422902898506
2026-02-14 13:30:00+00	5	0
2026-02-14 13:32:00+00	5	0
2026-02-14 13:34:00+00	5	0
2026-02-14 13:36:00+00	5	0
2026-02-14 13:38:00+00	5	0
2026-02-14 13:40:00+00	5	0
2026-02-14 13:42:00+00	5	0
2026-02-14 13:44:00+00	5	0
2026-02-14 13:45:00+00	5	38.796204976474506
2026-02-14 13:47:00+00	5	45.273203739980765
2026-02-14 13:49:00+00	5	36.49192155402687
2026-02-14 13:51:00+00	5	40.081331898241
2026-02-14 13:53:00+00	5	35.12719936051407
2026-02-14 13:55:00+00	5	36.36139971538578
2026-02-14 13:57:00+00	5	42.3662880314516
2026-02-14 13:59:00+00	5	41.512016731804344
\.


--
-- Data for Name: _hyper_2_19_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_19_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 14:00:00+00	1	137.87959283948106
2026-02-14 14:02:00+00	1	115.18773334449807
2026-02-14 14:04:00+00	1	140.22305080845152
2026-02-14 14:06:00+00	1	109.49902035376557
2026-02-14 14:08:00+00	1	146.65908551777665
2026-02-14 14:10:00+00	1	129.9055229668377
2026-02-14 14:12:00+00	1	143.1825393714776
2026-02-14 14:14:00+00	1	144.80065643544395
2026-02-14 14:15:00+00	1	153.24292885221317
2026-02-14 14:17:00+00	1	126.81831941213579
2026-02-14 14:19:00+00	1	130.4138737617374
2026-02-14 14:21:00+00	1	123.97741958576603
2026-02-14 14:23:00+00	1	110.44247602980656
2026-02-14 14:25:00+00	1	140.73613459158233
2026-02-14 14:27:00+00	1	146.5191215236578
2026-02-14 14:29:00+00	1	120.09861710334627
2026-02-14 14:30:00+00	1	150.58961859943983
2026-02-14 14:32:00+00	1	143.23067275576562
2026-02-14 14:34:00+00	1	133.0677810091533
2026-02-14 14:36:00+00	1	119.29030088180853
2026-02-14 14:38:00+00	1	145.1971578751903
2026-02-14 14:40:00+00	1	135.40019499083755
2026-02-14 14:42:00+00	1	138.85304452068735
2026-02-14 14:44:00+00	1	124.88188076369617
2026-02-14 14:45:00+00	1	140.02842479589
2026-02-14 14:47:00+00	1	106.71570499840239
2026-02-14 14:49:00+00	1	113.45283817198582
2026-02-14 14:51:00+00	1	134.31132474136297
2026-02-14 14:53:00+00	1	115.44784896187358
2026-02-14 14:55:00+00	1	138.2465202545519
2026-02-14 14:57:00+00	1	144.23703038380776
2026-02-14 14:59:00+00	1	113.08004071815971
2026-02-14 14:00:00+00	2	35.90629078607924
2026-02-14 14:02:00+00	2	40.44322793038721
2026-02-14 14:04:00+00	2	40.84608234343819
2026-02-14 14:06:00+00	2	30.309200011996804
2026-02-14 14:08:00+00	2	40.34937234019669
2026-02-14 14:10:00+00	2	41.36977763214595
2026-02-14 14:12:00+00	2	40.09916101190279
2026-02-14 14:14:00+00	2	30.350565326897026
2026-02-14 14:15:00+00	2	40.01328661484235
2026-02-14 14:17:00+00	2	31.172416595607213
2026-02-14 14:19:00+00	2	42.412888148631204
2026-02-14 14:21:00+00	2	36.985685244227255
2026-02-14 14:23:00+00	2	36.138222359297416
2026-02-14 14:25:00+00	2	37.12299492317496
2026-02-14 14:27:00+00	2	35.80444298882907
2026-02-14 14:29:00+00	2	40.78117575549935
2026-02-14 14:30:00+00	2	36.474764370356
2026-02-14 14:32:00+00	2	44.137055878254316
2026-02-14 14:34:00+00	2	36.20029461197418
2026-02-14 14:36:00+00	2	32.43651502746866
2026-02-14 14:38:00+00	2	32.65571473442821
2026-02-14 14:40:00+00	2	45.14009694007674
2026-02-14 14:42:00+00	2	41.48569855841896
2026-02-14 14:44:00+00	2	39.90252333214055
2026-02-14 14:45:00+00	2	36.539367019585754
2026-02-14 14:47:00+00	2	30.65814599391078
2026-02-14 14:49:00+00	2	29.94125236649972
2026-02-14 14:51:00+00	2	39.92641303763369
2026-02-14 14:53:00+00	2	34.42196350804364
2026-02-14 14:55:00+00	2	38.52398363529216
2026-02-14 14:57:00+00	2	33.490307551608
2026-02-14 14:59:00+00	2	37.75914554430779
2026-02-14 14:00:00+00	3	23.497977223915054
2026-02-14 14:02:00+00	3	28.247144000265497
2026-02-14 14:04:00+00	3	31.11620491365491
2026-02-14 14:06:00+00	3	28.113886789890497
2026-02-14 14:08:00+00	3	28.968538441393328
2026-02-14 14:10:00+00	3	30.088566873818177
2026-02-14 14:12:00+00	3	31.84719767992981
2026-02-14 14:14:00+00	3	33.837128366972436
2026-02-14 14:15:00+00	3	30.083726096091063
2026-02-14 14:17:00+00	3	27.518928526100872
2026-02-14 14:19:00+00	3	29.48683543443461
2026-02-14 14:21:00+00	3	21.959035908471208
2026-02-14 14:23:00+00	3	24.315322344763498
2026-02-14 14:25:00+00	3	29.034145909554226
2026-02-14 14:27:00+00	3	31.67623774940053
2026-02-14 14:29:00+00	3	25.897033800915043
2026-02-14 14:30:00+00	3	30.52795200649304
2026-02-14 14:32:00+00	3	29.710409006959576
2026-02-14 14:34:00+00	3	31.77369213764567
2026-02-14 14:36:00+00	3	31.003452846711998
2026-02-14 14:38:00+00	3	32.18702093598505
2026-02-14 14:40:00+00	3	31.096460107954947
2026-02-14 14:42:00+00	3	29.844752231141527
2026-02-14 14:44:00+00	3	28.41206492630897
2026-02-14 14:45:00+00	3	26.105916061808166
2026-02-14 14:47:00+00	3	25.523120931213544
2026-02-14 14:49:00+00	3	20.13337061533937
2026-02-14 14:51:00+00	3	20.644729193370846
2026-02-14 14:53:00+00	3	24.984400944629336
2026-02-14 14:55:00+00	3	21.807177534534308
2026-02-14 14:57:00+00	3	24.824634661136365
2026-02-14 14:59:00+00	3	24.890698788726013
2026-02-14 14:00:00+00	4	0
2026-02-14 14:02:00+00	4	0
2026-02-14 14:04:00+00	4	0
2026-02-14 14:06:00+00	4	0
2026-02-14 14:08:00+00	4	0
2026-02-14 14:10:00+00	4	0
2026-02-14 14:12:00+00	4	0
2026-02-14 14:14:00+00	4	0
2026-02-14 14:15:00+00	4	0
2026-02-14 14:17:00+00	4	0
2026-02-14 14:19:00+00	4	0
2026-02-14 14:21:00+00	4	0
2026-02-14 14:23:00+00	4	0
2026-02-14 14:25:00+00	4	0
2026-02-14 14:27:00+00	4	0
2026-02-14 14:29:00+00	4	0
2026-02-14 14:30:00+00	4	0
2026-02-14 14:32:00+00	4	0
2026-02-14 14:34:00+00	4	0
2026-02-14 14:36:00+00	4	0
2026-02-14 14:38:00+00	4	0
2026-02-14 14:40:00+00	4	0
2026-02-14 14:42:00+00	4	0
2026-02-14 14:44:00+00	4	0
2026-02-14 14:45:00+00	4	0
2026-02-14 14:47:00+00	4	0
2026-02-14 14:49:00+00	4	0
2026-02-14 14:51:00+00	4	0
2026-02-14 14:53:00+00	4	0
2026-02-14 14:55:00+00	4	0
2026-02-14 14:57:00+00	4	0
2026-02-14 14:59:00+00	4	0
2026-02-14 14:00:00+00	5	0
2026-02-14 14:02:00+00	5	0
2026-02-14 14:04:00+00	5	0
2026-02-14 14:06:00+00	5	0
2026-02-14 14:08:00+00	5	0
2026-02-14 14:10:00+00	5	0
2026-02-14 14:12:00+00	5	0
2026-02-14 14:14:00+00	5	0
2026-02-14 14:15:00+00	5	48.94463406855928
2026-02-14 14:17:00+00	5	45.58757322892582
2026-02-14 14:19:00+00	5	43.32223714070879
2026-02-14 14:21:00+00	5	47.26771307843222
2026-02-14 14:23:00+00	5	33.94309801577827
2026-02-14 14:25:00+00	5	40.21288477297032
2026-02-14 14:27:00+00	5	40.2331833815234
2026-02-14 14:29:00+00	5	38.35037928023365
2026-02-14 14:30:00+00	5	0
2026-02-14 14:32:00+00	5	0
2026-02-14 14:34:00+00	5	0
2026-02-14 14:36:00+00	5	0
2026-02-14 14:38:00+00	5	0
2026-02-14 14:40:00+00	5	0
2026-02-14 14:42:00+00	5	0
2026-02-14 14:44:00+00	5	0
2026-02-14 14:45:00+00	5	68.70933765874108
2026-02-14 14:47:00+00	5	82.6186682271121
2026-02-14 14:49:00+00	5	76.23510585000783
2026-02-14 14:51:00+00	5	81.84891782719632
2026-02-14 14:53:00+00	5	84.40477928187123
2026-02-14 14:55:00+00	5	60.41141159638882
2026-02-14 14:57:00+00	5	59.911718274314886
2026-02-14 14:59:00+00	5	84.93540282263565
\.


--
-- Data for Name: _hyper_2_20_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_20_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 15:00:00+00	1	116.94263096420698
2026-02-14 15:02:00+00	1	155.72945529414966
2026-02-14 15:04:00+00	1	167.18542474015524
2026-02-14 15:06:00+00	1	144.64876696968344
2026-02-14 15:08:00+00	1	117.20367582738876
2026-02-14 15:10:00+00	1	131.05129004595392
2026-02-14 15:12:00+00	1	134.36883234392448
2026-02-14 15:14:00+00	1	142.045706737866
2026-02-14 15:15:00+00	1	133.45571694369642
2026-02-14 15:17:00+00	1	123.82667628949731
2026-02-14 15:19:00+00	1	121.57378705594495
2026-02-14 15:21:00+00	1	131.81134429675942
2026-02-14 15:23:00+00	1	135.07776771963947
2026-02-14 15:25:00+00	1	142.73154595692094
2026-02-14 15:27:00+00	1	146.97407441528537
2026-02-14 15:29:00+00	1	116.18979296580555
2026-02-14 15:30:00+00	1	101.93722396281102
2026-02-14 15:32:00+00	1	104.93330005474097
2026-02-14 15:34:00+00	1	112.13728638674378
2026-02-14 15:36:00+00	1	135.34049868779923
2026-02-14 15:38:00+00	1	116.52233204861703
2026-02-14 15:40:00+00	1	101.74645795649502
2026-02-14 15:42:00+00	1	131.19819723016877
2026-02-14 15:44:00+00	1	106.40199560275708
2026-02-14 15:45:00+00	1	119.41041567703667
2026-02-14 15:47:00+00	1	107.72983384948922
2026-02-14 15:49:00+00	1	132.6855401255588
2026-02-14 15:51:00+00	1	129.63380137814403
2026-02-14 15:53:00+00	1	126.0507745422118
2026-02-14 15:55:00+00	1	155.3800280361028
2026-02-14 15:57:00+00	1	144.46043610100764
2026-02-14 15:59:00+00	1	139.21184034793632
2026-02-14 15:00:00+00	2	37.242042766906415
2026-02-14 15:02:00+00	2	40.28703852573072
2026-02-14 15:04:00+00	2	42.80530174717311
2026-02-14 15:06:00+00	2	44.647493783355216
2026-02-14 15:08:00+00	2	31.426408950098626
2026-02-14 15:10:00+00	2	43.36548756832771
2026-02-14 15:12:00+00	2	31.912164334035833
2026-02-14 15:14:00+00	2	33.439768454595956
2026-02-14 15:15:00+00	2	44.283389270383886
2026-02-14 15:17:00+00	2	42.618990498326056
2026-02-14 15:19:00+00	2	34.7173744803077
2026-02-14 15:21:00+00	2	44.17142486513357
2026-02-14 15:23:00+00	2	38.424840434483045
2026-02-14 15:25:00+00	2	47.917962288060984
2026-02-14 15:27:00+00	2	34.6868498492937
2026-02-14 15:29:00+00	2	39.79528687129636
2026-02-14 15:30:00+00	2	32.72483505193654
2026-02-14 15:32:00+00	2	42.91783244083742
2026-02-14 15:34:00+00	2	32.224710076025936
2026-02-14 15:36:00+00	2	37.558449504318865
2026-02-14 15:38:00+00	2	38.36250102848493
2026-02-14 15:40:00+00	2	37.9291595029646
2026-02-14 15:42:00+00	2	32.94867765214693
2026-02-14 15:44:00+00	2	33.58031252752648
2026-02-14 15:45:00+00	2	42.15033859296984
2026-02-14 15:47:00+00	2	35.12651157820969
2026-02-14 15:49:00+00	2	45.58672776586306
2026-02-14 15:51:00+00	2	34.15087289919804
2026-02-14 15:53:00+00	2	32.885496030985536
2026-02-14 15:55:00+00	2	35.40235246891508
2026-02-14 15:57:00+00	2	32.737874652672915
2026-02-14 15:59:00+00	2	36.816356549043945
2026-02-14 15:00:00+00	3	19.60304564404734
2026-02-14 15:02:00+00	3	17.315617303277175
2026-02-14 15:04:00+00	3	21.12252302479557
2026-02-14 15:06:00+00	3	20.513561498484453
2026-02-14 15:08:00+00	3	24.392611571019742
2026-02-14 15:10:00+00	3	21.198833085395993
2026-02-14 15:12:00+00	3	23.64570649468671
2026-02-14 15:14:00+00	3	18.569574795148064
2026-02-14 15:15:00+00	3	20.18387373642488
2026-02-14 15:17:00+00	3	23.932236243327903
2026-02-14 15:19:00+00	3	23.908096619549905
2026-02-14 15:21:00+00	3	17.893273750247445
2026-02-14 15:23:00+00	3	20.72234956651394
2026-02-14 15:25:00+00	3	22.59441100731359
2026-02-14 15:27:00+00	3	21.450068745045957
2026-02-14 15:29:00+00	3	22.801046741401283
2026-02-14 15:30:00+00	3	15.239858411382743
2026-02-14 15:32:00+00	3	16.3606299862334
2026-02-14 15:34:00+00	3	16.801993884354456
2026-02-14 15:36:00+00	3	18.68335321996781
2026-02-14 15:38:00+00	3	14.948046136188356
2026-02-14 15:40:00+00	3	17.031853022647468
2026-02-14 15:42:00+00	3	20.102495157318284
2026-02-14 15:44:00+00	3	17.097597192127356
2026-02-14 15:45:00+00	3	17.769884110492626
2026-02-14 15:47:00+00	3	17.563991638243554
2026-02-14 15:49:00+00	3	15.294668602937474
2026-02-14 15:51:00+00	3	17.86383307888912
2026-02-14 15:53:00+00	3	13.157956894597575
2026-02-14 15:55:00+00	3	12.89396150376622
2026-02-14 15:57:00+00	3	17.5284319592391
2026-02-14 15:59:00+00	3	17.553842482895394
2026-02-14 15:00:00+00	4	0
2026-02-14 15:02:00+00	4	0
2026-02-14 15:04:00+00	4	0
2026-02-14 15:06:00+00	4	0
2026-02-14 15:08:00+00	4	0
2026-02-14 15:10:00+00	4	0
2026-02-14 15:12:00+00	4	0
2026-02-14 15:14:00+00	4	0
2026-02-14 15:15:00+00	4	0
2026-02-14 15:17:00+00	4	0
2026-02-14 15:19:00+00	4	0
2026-02-14 15:21:00+00	4	0
2026-02-14 15:23:00+00	4	0
2026-02-14 15:25:00+00	4	0
2026-02-14 15:27:00+00	4	0
2026-02-14 15:29:00+00	4	0
2026-02-14 15:30:00+00	4	0
2026-02-14 15:32:00+00	4	0
2026-02-14 15:34:00+00	4	0
2026-02-14 15:36:00+00	4	0
2026-02-14 15:38:00+00	4	0
2026-02-14 15:40:00+00	4	0
2026-02-14 15:42:00+00	4	0
2026-02-14 15:44:00+00	4	0
2026-02-14 15:45:00+00	4	0
2026-02-14 15:47:00+00	4	0
2026-02-14 15:49:00+00	4	0
2026-02-14 15:51:00+00	4	0
2026-02-14 15:53:00+00	4	0
2026-02-14 15:55:00+00	4	0
2026-02-14 15:57:00+00	4	0
2026-02-14 15:59:00+00	4	0
2026-02-14 15:00:00+00	5	84.2532168846956
2026-02-14 15:02:00+00	5	72.84282061613271
2026-02-14 15:04:00+00	5	62.639361931031665
2026-02-14 15:06:00+00	5	60.16129797953502
2026-02-14 15:08:00+00	5	80.49644453329618
2026-02-14 15:10:00+00	5	61.975896644478
2026-02-14 15:12:00+00	5	74.7239268824066
2026-02-14 15:14:00+00	5	60.33968268553597
2026-02-14 15:15:00+00	5	49.504883988144144
2026-02-14 15:17:00+00	5	50.370180946374205
2026-02-14 15:19:00+00	5	56.97471376835342
2026-02-14 15:21:00+00	5	57.86195397804502
2026-02-14 15:23:00+00	5	50.43352753213257
2026-02-14 15:25:00+00	5	53.57973207629604
2026-02-14 15:27:00+00	5	63.347731559810974
2026-02-14 15:29:00+00	5	64.79696350853361
2026-02-14 15:30:00+00	5	0
2026-02-14 15:32:00+00	5	0
2026-02-14 15:34:00+00	5	0
2026-02-14 15:36:00+00	5	0
2026-02-14 15:38:00+00	5	0
2026-02-14 15:40:00+00	5	0
2026-02-14 15:42:00+00	5	0
2026-02-14 15:44:00+00	5	0
2026-02-14 15:45:00+00	5	0
2026-02-14 15:47:00+00	5	0
2026-02-14 15:49:00+00	5	0
2026-02-14 15:51:00+00	5	0
2026-02-14 15:53:00+00	5	0
2026-02-14 15:55:00+00	5	0
2026-02-14 15:57:00+00	5	0
2026-02-14 15:59:00+00	5	0
\.


--
-- Data for Name: _hyper_2_21_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_21_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 16:00:00+00	1	150.4482990534102
2026-02-14 16:02:00+00	1	157.817923096823
2026-02-14 16:04:00+00	1	139.22734565637418
2026-02-14 16:06:00+00	1	157.76806710084563
2026-02-14 16:08:00+00	1	127.93935433467797
2026-02-14 16:10:00+00	1	120.08707204356263
2026-02-14 16:12:00+00	1	153.65073890161784
2026-02-14 16:14:00+00	1	150.11828892932056
2026-02-14 16:15:00+00	1	154.46902674973492
2026-02-14 16:17:00+00	1	132.00001259087375
2026-02-14 16:19:00+00	1	135.0288914770997
2026-02-14 16:21:00+00	1	111.35467631303257
2026-02-14 16:23:00+00	1	129.002269062808
2026-02-14 16:25:00+00	1	135.5460609990131
2026-02-14 16:27:00+00	1	115.46046806160443
2026-02-14 16:29:00+00	1	135.56074424798848
2026-02-14 16:30:00+00	1	154.71617080649582
2026-02-14 16:32:00+00	1	158.46705573500253
2026-02-14 16:34:00+00	1	159.65407383061506
2026-02-14 16:36:00+00	1	115.5420295514956
2026-02-14 16:38:00+00	1	119.50899465643728
2026-02-14 16:40:00+00	1	147.1116700769156
2026-02-14 16:42:00+00	1	120.34322814101957
2026-02-14 16:44:00+00	1	111.04533632066945
2026-02-14 16:45:00+00	1	113.33157770506261
2026-02-14 16:47:00+00	1	116.47497760433578
2026-02-14 16:49:00+00	1	134.79695447639332
2026-02-14 16:51:00+00	1	111.27544407010411
2026-02-14 16:53:00+00	1	104.82724852254813
2026-02-14 16:55:00+00	1	108.60340779982597
2026-02-14 16:57:00+00	1	131.65703798791958
2026-02-14 16:59:00+00	1	143.7972661264296
2026-02-14 16:00:00+00	2	36.65983230973026
2026-02-14 16:02:00+00	2	28.316699027488273
2026-02-14 16:04:00+00	2	33.9034457460948
2026-02-14 16:06:00+00	2	39.11446218218831
2026-02-14 16:08:00+00	2	31.509185147559236
2026-02-14 16:10:00+00	2	34.451551844158814
2026-02-14 16:12:00+00	2	28.71096644406713
2026-02-14 16:14:00+00	2	39.40490877959339
2026-02-14 16:15:00+00	2	36.953390483616474
2026-02-14 16:17:00+00	2	29.808153500202724
2026-02-14 16:19:00+00	2	37.855925260363385
2026-02-14 16:21:00+00	2	30.779944589374132
2026-02-14 16:23:00+00	2	38.07800839812912
2026-02-14 16:25:00+00	2	29.17574368074372
2026-02-14 16:27:00+00	2	37.094170583113694
2026-02-14 16:29:00+00	2	30.080946057639775
2026-02-14 16:30:00+00	2	46.21900949522383
2026-02-14 16:32:00+00	2	42.66275474557232
2026-02-14 16:34:00+00	2	34.45601163182087
2026-02-14 16:36:00+00	2	41.33265935337285
2026-02-14 16:38:00+00	2	40.11347241045062
2026-02-14 16:40:00+00	2	31.916384363037757
2026-02-14 16:42:00+00	2	40.64513070292894
2026-02-14 16:44:00+00	2	35.035073392917745
2026-02-14 16:45:00+00	2	40.20629268906981
2026-02-14 16:47:00+00	2	33.5273704313544
2026-02-14 16:49:00+00	2	34.20820610337824
2026-02-14 16:51:00+00	2	36.04052281720236
2026-02-14 16:53:00+00	2	29.490677246100873
2026-02-14 16:55:00+00	2	29.16715062252588
2026-02-14 16:57:00+00	2	36.88360874012151
2026-02-14 16:59:00+00	2	33.40556270043592
2026-02-14 16:00:00+00	3	11.752011261433086
2026-02-14 16:02:00+00	3	12.538370511807354
2026-02-14 16:04:00+00	3	16.716530869687844
2026-02-14 16:06:00+00	3	14.738868446207974
2026-02-14 16:08:00+00	3	15.70248538831661
2026-02-14 16:10:00+00	3	14.798342753748665
2026-02-14 16:12:00+00	3	13.999502429959428
2026-02-14 16:14:00+00	3	14.871627413422367
2026-02-14 16:15:00+00	3	10.537724705127037
2026-02-14 16:17:00+00	3	10.185699061418743
2026-02-14 16:19:00+00	3	12.359770140482796
2026-02-14 16:21:00+00	3	10.18438384300699
2026-02-14 16:23:00+00	3	14.368157368260647
2026-02-14 16:25:00+00	3	12.204054060482
2026-02-14 16:27:00+00	3	13.894354795912085
2026-02-14 16:29:00+00	3	11.269859354938161
2026-02-14 16:30:00+00	3	9.092892853013344
2026-02-14 16:32:00+00	3	11.311029822712877
2026-02-14 16:34:00+00	3	10.1252938888355
2026-02-14 16:36:00+00	3	8.694121924810185
2026-02-14 16:38:00+00	3	11.64396701705108
2026-02-14 16:40:00+00	3	8.885062561390834
2026-02-14 16:42:00+00	3	9.7945385333221
2026-02-14 16:44:00+00	3	8.482518336439046
2026-02-14 16:45:00+00	3	8.723829869246691
2026-02-14 16:47:00+00	3	7.946738832218915
2026-02-14 16:49:00+00	3	8.149135723096867
2026-02-14 16:51:00+00	3	8.610597240856936
2026-02-14 16:53:00+00	3	7.093306279734575
2026-02-14 16:55:00+00	3	6.296304987594416
2026-02-14 16:57:00+00	3	9.058909187235033
2026-02-14 16:59:00+00	3	7.907366138045561
2026-02-14 16:00:00+00	4	0
2026-02-14 16:02:00+00	4	0
2026-02-14 16:04:00+00	4	0
2026-02-14 16:06:00+00	4	0
2026-02-14 16:08:00+00	4	0
2026-02-14 16:10:00+00	4	0
2026-02-14 16:12:00+00	4	0
2026-02-14 16:14:00+00	4	0
2026-02-14 16:15:00+00	4	0
2026-02-14 16:17:00+00	4	0
2026-02-14 16:19:00+00	4	0
2026-02-14 16:21:00+00	4	0
2026-02-14 16:23:00+00	4	0
2026-02-14 16:25:00+00	4	0
2026-02-14 16:27:00+00	4	0
2026-02-14 16:29:00+00	4	0
2026-02-14 16:30:00+00	4	0
2026-02-14 16:32:00+00	4	0
2026-02-14 16:34:00+00	4	0
2026-02-14 16:36:00+00	4	0
2026-02-14 16:38:00+00	4	0
2026-02-14 16:40:00+00	4	0
2026-02-14 16:42:00+00	4	0
2026-02-14 16:44:00+00	4	0
2026-02-14 16:45:00+00	4	0
2026-02-14 16:47:00+00	4	0
2026-02-14 16:49:00+00	4	0
2026-02-14 16:51:00+00	4	0
2026-02-14 16:53:00+00	4	0
2026-02-14 16:55:00+00	4	0
2026-02-14 16:57:00+00	4	0
2026-02-14 16:59:00+00	4	0
2026-02-14 16:00:00+00	5	0
2026-02-14 16:02:00+00	5	0
2026-02-14 16:04:00+00	5	0
2026-02-14 16:06:00+00	5	0
2026-02-14 16:08:00+00	5	0
2026-02-14 16:10:00+00	5	0
2026-02-14 16:12:00+00	5	0
2026-02-14 16:14:00+00	5	0
2026-02-14 16:15:00+00	5	0
2026-02-14 16:17:00+00	5	0
2026-02-14 16:19:00+00	5	0
2026-02-14 16:21:00+00	5	0
2026-02-14 16:23:00+00	5	0
2026-02-14 16:25:00+00	5	0
2026-02-14 16:27:00+00	5	0
2026-02-14 16:29:00+00	5	0
2026-02-14 16:30:00+00	5	67.37515125810638
2026-02-14 16:32:00+00	5	77.64034930111609
2026-02-14 16:34:00+00	5	58.385389461229074
2026-02-14 16:36:00+00	5	63.358903220787695
2026-02-14 16:38:00+00	5	73.50570195919988
2026-02-14 16:40:00+00	5	62.263892021361684
2026-02-14 16:42:00+00	5	79.65268447786681
2026-02-14 16:44:00+00	5	76.6195484724972
2026-02-14 16:45:00+00	5	0
2026-02-14 16:47:00+00	5	0
2026-02-14 16:49:00+00	5	0
2026-02-14 16:51:00+00	5	0
2026-02-14 16:53:00+00	5	0
2026-02-14 16:55:00+00	5	0
2026-02-14 16:57:00+00	5	0
2026-02-14 16:59:00+00	5	0
\.


--
-- Data for Name: _hyper_2_22_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_22_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 17:00:00+00	1	145.34766891930624
2026-02-14 17:02:00+00	1	161.96046066846415
2026-02-14 17:04:00+00	1	167.92559932184545
2026-02-14 17:06:00+00	1	147.11002116918624
2026-02-14 17:08:00+00	1	163.61711812651416
2026-02-14 17:10:00+00	1	144.87050950247453
2026-02-14 17:12:00+00	1	125.4415843994168
2026-02-14 17:14:00+00	1	169.84566464803703
2026-02-14 17:15:00+00	1	143.76416517819516
2026-02-14 17:17:00+00	1	129.40248739660328
2026-02-14 17:19:00+00	1	144.22556784745788
2026-02-14 17:21:00+00	1	151.1120693050063
2026-02-14 17:23:00+00	1	148.75898024141907
2026-02-14 17:25:00+00	1	142.0238084456155
2026-02-14 17:27:00+00	1	121.33003117777112
2026-02-14 17:29:00+00	1	125.5325132345011
2026-02-14 17:30:00+00	1	175.37120572581662
2026-02-14 17:32:00+00	1	124.5168287997339
2026-02-14 17:34:00+00	1	140.5424211179882
2026-02-14 17:36:00+00	1	122.01813799290699
2026-02-14 17:38:00+00	1	176.8397760591893
2026-02-14 17:40:00+00	1	139.24516496720574
2026-02-14 17:42:00+00	1	143.38068441883573
2026-02-14 17:44:00+00	1	167.36382012110133
2026-02-14 17:45:00+00	1	109.98478067743378
2026-02-14 17:47:00+00	1	118.33518085790963
2026-02-14 17:49:00+00	1	138.0421000364868
2026-02-14 17:51:00+00	1	137.05090434489532
2026-02-14 17:53:00+00	1	138.86154564809345
2026-02-14 17:55:00+00	1	152.9814779241499
2026-02-14 17:57:00+00	1	125.05862565599409
2026-02-14 17:59:00+00	1	153.39927232251387
2026-02-14 17:00:00+00	2	40.40155270697384
2026-02-14 17:02:00+00	2	39.99696184042334
2026-02-14 17:04:00+00	2	31.023595803146357
2026-02-14 17:06:00+00	2	31.44976630756826
2026-02-14 17:08:00+00	2	31.41597721196336
2026-02-14 17:10:00+00	2	30.078335540430125
2026-02-14 17:12:00+00	2	41.53857347305918
2026-02-14 17:14:00+00	2	32.91398709263653
2026-02-14 17:15:00+00	2	38.535230526265465
2026-02-14 17:17:00+00	2	34.89800390057967
2026-02-14 17:19:00+00	2	34.14548748561878
2026-02-14 17:21:00+00	2	29.451582820390698
2026-02-14 17:23:00+00	2	35.94086561079326
2026-02-14 17:25:00+00	2	37.06427738433155
2026-02-14 17:27:00+00	2	35.680452225533486
2026-02-14 17:29:00+00	2	42.27239662053715
2026-02-14 17:30:00+00	2	36.054101137893994
2026-02-14 17:32:00+00	2	34.8284781944676
2026-02-14 17:34:00+00	2	30.60143256585594
2026-02-14 17:36:00+00	2	28.295899758137857
2026-02-14 17:38:00+00	2	36.77682808668707
2026-02-14 17:40:00+00	2	33.54733195196966
2026-02-14 17:42:00+00	2	29.229184429360817
2026-02-14 17:44:00+00	2	30.471792211483354
2026-02-14 17:45:00+00	2	41.115600041121496
2026-02-14 17:47:00+00	2	42.85643192606261
2026-02-14 17:49:00+00	2	39.10621666603056
2026-02-14 17:51:00+00	2	42.503416430737666
2026-02-14 17:53:00+00	2	39.958377788628724
2026-02-14 17:55:00+00	2	40.45103723528007
2026-02-14 17:57:00+00	2	30.63752391354385
2026-02-14 17:59:00+00	2	42.51825216582227
2026-02-14 17:00:00+00	3	2.411334062952212
2026-02-14 17:02:00+00	3	2.437111546188398
2026-02-14 17:04:00+00	3	2.194993499027259
2026-02-14 17:06:00+00	3	2.2111636939973915
2026-02-14 17:08:00+00	3	2.184231604110678
2026-02-14 17:10:00+00	3	2.316904814111115
2026-02-14 17:12:00+00	3	2.292961859938517
2026-02-14 17:14:00+00	3	1.8692654414484164
2026-02-14 17:15:00+00	3	1.7819047038103244
2026-02-14 17:17:00+00	3	2.1596967059923236
2026-02-14 17:19:00+00	3	2.3574105644322456
2026-02-14 17:21:00+00	3	1.8310344668017953
2026-02-14 17:23:00+00	3	1.8013804333937833
2026-02-14 17:25:00+00	3	1.774118995267135
2026-02-14 17:27:00+00	3	1.8243970145168464
2026-02-14 17:29:00+00	3	2.293801462570052
2026-02-14 17:30:00+00	3	2.199072225553975
2026-02-14 17:32:00+00	3	1.9267827728776905
2026-02-14 17:34:00+00	3	2.1114736341988727
2026-02-14 17:36:00+00	3	1.9539466426676002
2026-02-14 17:38:00+00	3	1.7815541511555184
2026-02-14 17:40:00+00	3	1.7318237818381352
2026-02-14 17:42:00+00	3	1.7250848160440095
2026-02-14 17:44:00+00	3	1.8276825964975796
2026-02-14 17:45:00+00	3	2.369583912175953
2026-02-14 17:47:00+00	3	1.8958760013804288
2026-02-14 17:49:00+00	3	1.9876185611252344
2026-02-14 17:51:00+00	3	1.9827732447010173
2026-02-14 17:53:00+00	3	2.248746233743528
2026-02-14 17:55:00+00	3	2.2039925197761536
2026-02-14 17:57:00+00	3	1.961385682905877
2026-02-14 17:59:00+00	3	2.073295088253524
2026-02-14 17:00:00+00	4	0
2026-02-14 17:02:00+00	4	0
2026-02-14 17:04:00+00	4	0
2026-02-14 17:06:00+00	4	0
2026-02-14 17:08:00+00	4	0
2026-02-14 17:10:00+00	4	0
2026-02-14 17:12:00+00	4	0
2026-02-14 17:14:00+00	4	0
2026-02-14 17:15:00+00	4	0
2026-02-14 17:17:00+00	4	0
2026-02-14 17:19:00+00	4	0
2026-02-14 17:21:00+00	4	0
2026-02-14 17:23:00+00	4	0
2026-02-14 17:25:00+00	4	0
2026-02-14 17:27:00+00	4	0
2026-02-14 17:29:00+00	4	0
2026-02-14 17:30:00+00	4	0
2026-02-14 17:32:00+00	4	0
2026-02-14 17:34:00+00	4	0
2026-02-14 17:36:00+00	4	0
2026-02-14 17:38:00+00	4	0
2026-02-14 17:40:00+00	4	0
2026-02-14 17:42:00+00	4	0
2026-02-14 17:44:00+00	4	0
2026-02-14 17:45:00+00	4	0
2026-02-14 17:47:00+00	4	0
2026-02-14 17:49:00+00	4	0
2026-02-14 17:51:00+00	4	0
2026-02-14 17:53:00+00	4	0
2026-02-14 17:55:00+00	4	0
2026-02-14 17:57:00+00	4	0
2026-02-14 17:59:00+00	4	0
2026-02-14 17:00:00+00	5	0
2026-02-14 17:02:00+00	5	0
2026-02-14 17:04:00+00	5	0
2026-02-14 17:06:00+00	5	0
2026-02-14 17:08:00+00	5	0
2026-02-14 17:10:00+00	5	0
2026-02-14 17:12:00+00	5	0
2026-02-14 17:14:00+00	5	0
2026-02-14 17:15:00+00	5	20.878448675642396
2026-02-14 17:17:00+00	5	17.851775193476236
2026-02-14 17:19:00+00	5	20.473436003110525
2026-02-14 17:21:00+00	5	20.974977221882313
2026-02-14 17:23:00+00	5	18.09287294233079
2026-02-14 17:25:00+00	5	21.556647045330312
2026-02-14 17:27:00+00	5	21.935952445365178
2026-02-14 17:29:00+00	5	19.788550574037323
2026-02-14 17:30:00+00	5	50.67366574707294
2026-02-14 17:32:00+00	5	50.13546922330738
2026-02-14 17:34:00+00	5	50.44153311293663
2026-02-14 17:36:00+00	5	66.4279580079015
2026-02-14 17:38:00+00	5	47.74687444600462
2026-02-14 17:40:00+00	5	61.32836112751366
2026-02-14 17:42:00+00	5	67.41852755208782
2026-02-14 17:44:00+00	5	68.11441272709568
2026-02-14 17:45:00+00	5	0
2026-02-14 17:47:00+00	5	0
2026-02-14 17:49:00+00	5	0
2026-02-14 17:51:00+00	5	0
2026-02-14 17:53:00+00	5	0
2026-02-14 17:55:00+00	5	0
2026-02-14 17:57:00+00	5	0
2026-02-14 17:59:00+00	5	0
\.


--
-- Data for Name: _hyper_2_23_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_23_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 18:00:00+00	1	114.59945003834274
2026-02-14 18:02:00+00	1	164.04986471997245
2026-02-14 18:04:00+00	1	141.55884617693326
2026-02-14 18:06:00+00	1	164.732863747124
2026-02-14 18:08:00+00	1	145.70752852818745
2026-02-14 18:10:00+00	1	117.23247874105299
2026-02-14 18:12:00+00	1	134.54880116857237
2026-02-14 18:14:00+00	1	128.90256881402033
2026-02-14 18:15:00+00	1	130.68701590889003
2026-02-14 18:17:00+00	1	113.27262615368166
2026-02-14 18:19:00+00	1	128.3667638227133
2026-02-14 18:21:00+00	1	139.9008267018085
2026-02-14 18:23:00+00	1	130.04613508204773
2026-02-14 18:25:00+00	1	116.83776178079874
2026-02-14 18:27:00+00	1	121.61748890932746
2026-02-14 18:29:00+00	1	103.05652284106657
2026-02-14 18:30:00+00	1	130.9996985927488
2026-02-14 18:32:00+00	1	150.18132094395546
2026-02-14 18:34:00+00	1	124.42627395326647
2026-02-14 18:36:00+00	1	152.94469637711518
2026-02-14 18:38:00+00	1	164.4136099572944
2026-02-14 18:40:00+00	1	117.59540959388409
2026-02-14 18:42:00+00	1	156.97580611179384
2026-02-14 18:44:00+00	1	120.39222417569972
2026-02-14 18:45:00+00	1	121.17069557953322
2026-02-14 18:47:00+00	1	143.7473360338906
2026-02-14 18:49:00+00	1	116.51554349742065
2026-02-14 18:51:00+00	1	125.59411109130521
2026-02-14 18:53:00+00	1	137.0978160404876
2026-02-14 18:55:00+00	1	129.01269700793526
2026-02-14 18:57:00+00	1	114.61681856435021
2026-02-14 18:59:00+00	1	114.5379858462062
2026-02-14 18:00:00+00	2	41.76069635640072
2026-02-14 18:02:00+00	2	30.88403438468231
2026-02-14 18:04:00+00	2	36.565855703606935
2026-02-14 18:06:00+00	2	44.02570438964653
2026-02-14 18:08:00+00	2	33.71753578509321
2026-02-14 18:10:00+00	2	32.6639235444171
2026-02-14 18:12:00+00	2	39.62425712364038
2026-02-14 18:14:00+00	2	34.359629392821475
2026-02-14 18:15:00+00	2	33.6666044961101
2026-02-14 18:17:00+00	2	39.475894216391545
2026-02-14 18:19:00+00	2	33.922441029510445
2026-02-14 18:21:00+00	2	36.837469655296964
2026-02-14 18:23:00+00	2	36.593095614315644
2026-02-14 18:25:00+00	2	32.124518011701255
2026-02-14 18:27:00+00	2	38.15655241849341
2026-02-14 18:29:00+00	2	32.44117832843797
2026-02-14 18:30:00+00	2	32.72183863360938
2026-02-14 18:32:00+00	2	29.553689723518495
2026-02-14 18:34:00+00	2	39.66567978741773
2026-02-14 18:36:00+00	2	35.01253041613474
2026-02-14 18:38:00+00	2	34.81044004544977
2026-02-14 18:40:00+00	2	36.27663579301248
2026-02-14 18:42:00+00	2	32.85677336701568
2026-02-14 18:44:00+00	2	38.62649503440643
2026-02-14 18:45:00+00	2	42.633387393618385
2026-02-14 18:47:00+00	2	39.98788600595214
2026-02-14 18:49:00+00	2	45.50999783562897
2026-02-14 18:51:00+00	2	47.21720251406839
2026-02-14 18:53:00+00	2	45.898292130636584
2026-02-14 18:55:00+00	2	36.46591844744239
2026-02-14 18:57:00+00	2	41.95520593480026
2026-02-14 18:59:00+00	2	40.31608218874998
2026-02-14 18:00:00+00	3	2.016544096156776
2026-02-14 18:02:00+00	3	1.9707400756269735
2026-02-14 18:04:00+00	3	2.123700973696633
2026-02-14 18:06:00+00	3	1.5821044774402726
2026-02-14 18:08:00+00	3	2.0954722008752724
2026-02-14 18:10:00+00	3	1.885125675935286
2026-02-14 18:12:00+00	3	1.946874326450877
2026-02-14 18:14:00+00	3	1.7427888106034641
2026-02-14 18:15:00+00	3	1.9770922909735609
2026-02-14 18:17:00+00	3	2.00588351220736
2026-02-14 18:19:00+00	3	1.8177022486497232
2026-02-14 18:21:00+00	3	1.7949317604492088
2026-02-14 18:23:00+00	3	2.3738584236055553
2026-02-14 18:25:00+00	3	2.543709351696866
2026-02-14 18:27:00+00	3	2.4537051565566244
2026-02-14 18:29:00+00	3	2.085420783539211
2026-02-14 18:30:00+00	3	2.259188004130927
2026-02-14 18:32:00+00	3	1.8629879895423966
2026-02-14 18:34:00+00	3	2.080043071871195
2026-02-14 18:36:00+00	3	1.966378626401771
2026-02-14 18:38:00+00	3	2.1906397886317217
2026-02-14 18:40:00+00	3	2.1593199213203436
2026-02-14 18:42:00+00	3	1.7322729693110916
2026-02-14 18:44:00+00	3	2.1483375699088754
2026-02-14 18:45:00+00	3	1.6376799000814979
2026-02-14 18:47:00+00	3	1.8873702785392263
2026-02-14 18:49:00+00	3	2.233276147963901
2026-02-14 18:51:00+00	3	1.8875286183951485
2026-02-14 18:53:00+00	3	1.7390151795719346
2026-02-14 18:55:00+00	3	2.0748676618224824
2026-02-14 18:57:00+00	3	2.290525219235257
2026-02-14 18:59:00+00	3	2.2283507541162932
2026-02-14 18:00:00+00	4	0
2026-02-14 18:02:00+00	4	0
2026-02-14 18:04:00+00	4	0
2026-02-14 18:06:00+00	4	0
2026-02-14 18:08:00+00	4	0
2026-02-14 18:10:00+00	4	0
2026-02-14 18:12:00+00	4	0
2026-02-14 18:14:00+00	4	0
2026-02-14 18:15:00+00	4	0
2026-02-14 18:17:00+00	4	0
2026-02-14 18:19:00+00	4	0
2026-02-14 18:21:00+00	4	0
2026-02-14 18:23:00+00	4	0
2026-02-14 18:25:00+00	4	0
2026-02-14 18:27:00+00	4	0
2026-02-14 18:29:00+00	4	0
2026-02-14 18:30:00+00	4	0
2026-02-14 18:32:00+00	4	0
2026-02-14 18:34:00+00	4	0
2026-02-14 18:36:00+00	4	0
2026-02-14 18:38:00+00	4	0
2026-02-14 18:40:00+00	4	0
2026-02-14 18:42:00+00	4	0
2026-02-14 18:44:00+00	4	0
2026-02-14 18:45:00+00	4	0
2026-02-14 18:47:00+00	4	0
2026-02-14 18:49:00+00	4	0
2026-02-14 18:51:00+00	4	0
2026-02-14 18:53:00+00	4	0
2026-02-14 18:55:00+00	4	0
2026-02-14 18:57:00+00	4	0
2026-02-14 18:59:00+00	4	0
2026-02-14 18:00:00+00	5	65.4266013374026
2026-02-14 18:02:00+00	5	62.280057385056615
2026-02-14 18:04:00+00	5	72.14208358348458
2026-02-14 18:06:00+00	5	69.20584054296943
2026-02-14 18:08:00+00	5	65.24061975596913
2026-02-14 18:10:00+00	5	49.91206257490172
2026-02-14 18:12:00+00	5	72.26389799564386
2026-02-14 18:14:00+00	5	64.18516124018008
2026-02-14 18:15:00+00	5	0
2026-02-14 18:17:00+00	5	0
2026-02-14 18:19:00+00	5	0
2026-02-14 18:21:00+00	5	0
2026-02-14 18:23:00+00	5	0
2026-02-14 18:25:00+00	5	0
2026-02-14 18:27:00+00	5	0
2026-02-14 18:29:00+00	5	0
2026-02-14 18:30:00+00	5	0
2026-02-14 18:32:00+00	5	0
2026-02-14 18:34:00+00	5	0
2026-02-14 18:36:00+00	5	0
2026-02-14 18:38:00+00	5	0
2026-02-14 18:40:00+00	5	0
2026-02-14 18:42:00+00	5	0
2026-02-14 18:44:00+00	5	0
2026-02-14 18:45:00+00	5	55.63760631002397
2026-02-14 18:47:00+00	5	57.64840485272903
2026-02-14 18:49:00+00	5	49.915940206427464
2026-02-14 18:51:00+00	5	60.55755656037897
2026-02-14 18:53:00+00	5	69.05396369741194
2026-02-14 18:55:00+00	5	66.00057961377232
2026-02-14 18:57:00+00	5	63.9661415055126
2026-02-14 18:59:00+00	5	62.84623302262146
\.


--
-- Data for Name: _hyper_2_24_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_24_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 19:00:00+00	1	110.57520937099815
2026-02-14 19:02:00+00	1	109.68917348698606
2026-02-14 19:04:00+00	1	129.68533573751216
2026-02-14 19:06:00+00	1	114.38140853797168
2026-02-14 19:08:00+00	1	120.25820910976766
2026-02-14 19:10:00+00	1	133.82339365679056
2026-02-14 19:12:00+00	1	133.00299445401004
2026-02-14 19:14:00+00	1	120.32025704980515
2026-02-14 19:15:00+00	1	144.35467568334758
2026-02-14 19:17:00+00	1	121.92982729029875
2026-02-14 19:19:00+00	1	144.8004915342068
2026-02-14 19:21:00+00	1	133.4175550936041
2026-02-14 19:23:00+00	1	159.1382365258737
2026-02-14 19:25:00+00	1	122.69591195211439
2026-02-14 19:27:00+00	1	133.957048712857
2026-02-14 19:29:00+00	1	148.8139834825465
2026-02-14 19:30:00+00	1	119.99511340303324
2026-02-14 19:32:00+00	1	156.18116866382348
2026-02-14 19:34:00+00	1	133.6893037325196
2026-02-14 19:36:00+00	1	170.58667828449686
2026-02-14 19:38:00+00	1	167.74234793245387
2026-02-14 19:40:00+00	1	130.644734891848
2026-02-14 19:42:00+00	1	164.54233682769183
2026-02-14 19:44:00+00	1	138.8918360888327
2026-02-14 19:45:00+00	1	142.29086940910847
2026-02-14 19:47:00+00	1	107.90636140500585
2026-02-14 19:49:00+00	1	101.63646221290155
2026-02-14 19:51:00+00	1	130.79448210779725
2026-02-14 19:53:00+00	1	109.3868256645508
2026-02-14 19:55:00+00	1	116.91507722991317
2026-02-14 19:57:00+00	1	103.09822706744549
2026-02-14 19:59:00+00	1	121.49596579886966
2026-02-14 19:00:00+00	2	42.77295366123144
2026-02-14 19:02:00+00	2	37.33682709370067
2026-02-14 19:04:00+00	2	38.038646348243546
2026-02-14 19:06:00+00	2	32.26269491413349
2026-02-14 19:08:00+00	2	42.122279285505805
2026-02-14 19:10:00+00	2	43.20942804237134
2026-02-14 19:12:00+00	2	34.56485699089735
2026-02-14 19:14:00+00	2	36.19894450566969
2026-02-14 19:15:00+00	2	30.690754673582074
2026-02-14 19:17:00+00	2	31.892960856406134
2026-02-14 19:19:00+00	2	33.94334196920781
2026-02-14 19:21:00+00	2	33.45528968569813
2026-02-14 19:23:00+00	2	34.26059340780514
2026-02-14 19:25:00+00	2	28.65826399813655
2026-02-14 19:27:00+00	2	31.573363126165184
2026-02-14 19:29:00+00	2	33.12642454068848
2026-02-14 19:30:00+00	2	40.29502077823164
2026-02-14 19:32:00+00	2	37.0355036000027
2026-02-14 19:34:00+00	2	33.972126541207125
2026-02-14 19:36:00+00	2	43.42948378435078
2026-02-14 19:38:00+00	2	31.412743371718275
2026-02-14 19:40:00+00	2	36.686899571931235
2026-02-14 19:42:00+00	2	36.644242162279454
2026-02-14 19:44:00+00	2	32.012906339138326
2026-02-14 19:45:00+00	2	42.56552933218835
2026-02-14 19:47:00+00	2	45.73288775535929
2026-02-14 19:49:00+00	2	36.672980606381735
2026-02-14 19:51:00+00	2	40.73009988786375
2026-02-14 19:53:00+00	2	33.375925727954495
2026-02-14 19:55:00+00	2	37.144457230076924
2026-02-14 19:57:00+00	2	46.99333570035087
2026-02-14 19:59:00+00	2	40.87594633931824
2026-02-14 19:00:00+00	3	2.2677742149830666
2026-02-14 19:02:00+00	3	2.211835587839483
2026-02-14 19:04:00+00	3	2.255489462992494
2026-02-14 19:06:00+00	3	2.1694602352611847
2026-02-14 19:08:00+00	3	2.284425360769896
2026-02-14 19:10:00+00	3	2.2827216231275
2026-02-14 19:12:00+00	3	2.0685894362129016
2026-02-14 19:14:00+00	3	1.651014973889785
2026-02-14 19:15:00+00	3	1.9493154622239155
2026-02-14 19:17:00+00	3	1.7430770702919371
2026-02-14 19:19:00+00	3	1.9251495015233857
2026-02-14 19:21:00+00	3	1.6418914859989768
2026-02-14 19:23:00+00	3	1.8291594401717963
2026-02-14 19:25:00+00	3	1.8987959596591981
2026-02-14 19:27:00+00	3	2.2798003460954175
2026-02-14 19:29:00+00	3	2.002686855396826
2026-02-14 19:30:00+00	3	1.8715875287247132
2026-02-14 19:32:00+00	3	1.7695856041320317
2026-02-14 19:34:00+00	3	1.6573489468095834
2026-02-14 19:36:00+00	3	1.8364162403780044
2026-02-14 19:38:00+00	3	1.942551645588346
2026-02-14 19:40:00+00	3	2.0314327668202043
2026-02-14 19:42:00+00	3	1.763402137520668
2026-02-14 19:44:00+00	3	1.7882635544399088
2026-02-14 19:45:00+00	3	2.3336493074196167
2026-02-14 19:47:00+00	3	1.9760617559185776
2026-02-14 19:49:00+00	3	2.3137615411294936
2026-02-14 19:51:00+00	3	2.5188873229742277
2026-02-14 19:53:00+00	3	1.8460000663398317
2026-02-14 19:55:00+00	3	2.206118085768034
2026-02-14 19:57:00+00	3	1.9368769295192807
2026-02-14 19:59:00+00	3	1.899047291594537
2026-02-14 19:00:00+00	4	0
2026-02-14 19:02:00+00	4	0
2026-02-14 19:04:00+00	4	0
2026-02-14 19:06:00+00	4	0
2026-02-14 19:08:00+00	4	0
2026-02-14 19:10:00+00	4	0
2026-02-14 19:12:00+00	4	0
2026-02-14 19:14:00+00	4	0
2026-02-14 19:15:00+00	4	0
2026-02-14 19:17:00+00	4	0
2026-02-14 19:19:00+00	4	0
2026-02-14 19:21:00+00	4	0
2026-02-14 19:23:00+00	4	0
2026-02-14 19:25:00+00	4	0
2026-02-14 19:27:00+00	4	0
2026-02-14 19:29:00+00	4	0
2026-02-14 19:30:00+00	4	0
2026-02-14 19:32:00+00	4	0
2026-02-14 19:34:00+00	4	0
2026-02-14 19:36:00+00	4	0
2026-02-14 19:38:00+00	4	0
2026-02-14 19:40:00+00	4	0
2026-02-14 19:42:00+00	4	0
2026-02-14 19:44:00+00	4	0
2026-02-14 19:45:00+00	4	0
2026-02-14 19:47:00+00	4	0
2026-02-14 19:49:00+00	4	0
2026-02-14 19:51:00+00	4	0
2026-02-14 19:53:00+00	4	0
2026-02-14 19:55:00+00	4	0
2026-02-14 19:57:00+00	4	0
2026-02-14 19:59:00+00	4	0
2026-02-14 19:00:00+00	5	0
2026-02-14 19:02:00+00	5	0
2026-02-14 19:04:00+00	5	0
2026-02-14 19:06:00+00	5	0
2026-02-14 19:08:00+00	5	0
2026-02-14 19:10:00+00	5	0
2026-02-14 19:12:00+00	5	0
2026-02-14 19:14:00+00	5	0
2026-02-14 19:15:00+00	5	0
2026-02-14 19:17:00+00	5	0
2026-02-14 19:19:00+00	5	0
2026-02-14 19:21:00+00	5	0
2026-02-14 19:23:00+00	5	0
2026-02-14 19:25:00+00	5	0
2026-02-14 19:27:00+00	5	0
2026-02-14 19:29:00+00	5	0
2026-02-14 19:30:00+00	5	0
2026-02-14 19:32:00+00	5	0
2026-02-14 19:34:00+00	5	0
2026-02-14 19:36:00+00	5	0
2026-02-14 19:38:00+00	5	0
2026-02-14 19:40:00+00	5	0
2026-02-14 19:42:00+00	5	0
2026-02-14 19:44:00+00	5	0
2026-02-14 19:45:00+00	5	0
2026-02-14 19:47:00+00	5	0
2026-02-14 19:49:00+00	5	0
2026-02-14 19:51:00+00	5	0
2026-02-14 19:53:00+00	5	0
2026-02-14 19:55:00+00	5	0
2026-02-14 19:57:00+00	5	0
2026-02-14 19:59:00+00	5	0
\.


--
-- Data for Name: _hyper_2_25_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_25_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 20:00:00+00	1	120.29553855340734
2026-02-14 20:02:00+00	1	147.59989872847004
2026-02-14 20:04:00+00	1	129.7145477135982
2026-02-14 20:06:00+00	1	142.92405067253327
2026-02-14 20:08:00+00	1	155.7596899174501
2026-02-14 20:10:00+00	1	125.95915963148471
2026-02-14 20:12:00+00	1	165.46845235383455
2026-02-14 20:14:00+00	1	143.17600354251508
2026-02-14 20:15:00+00	1	116.16054710591597
2026-02-14 20:17:00+00	1	116.50965027028157
2026-02-14 20:19:00+00	1	113.92022340524227
2026-02-14 20:21:00+00	1	140.48245605345065
2026-02-14 20:23:00+00	1	152.2444025669312
2026-02-14 20:25:00+00	1	145.31277386060148
2026-02-14 20:27:00+00	1	143.2150532958353
2026-02-14 20:29:00+00	1	146.35459409905508
2026-02-14 20:30:00+00	1	123.43667946958348
2026-02-14 20:32:00+00	1	158.31128568856465
2026-02-14 20:34:00+00	1	157.09417426830075
2026-02-14 20:36:00+00	1	130.54266146144525
2026-02-14 20:38:00+00	1	146.56488554463687
2026-02-14 20:40:00+00	1	129.20803059954838
2026-02-14 20:42:00+00	1	152.4221609072163
2026-02-14 20:44:00+00	1	114.28097677742791
2026-02-14 20:45:00+00	1	161.63734732330025
2026-02-14 20:47:00+00	1	129.78087593304883
2026-02-14 20:49:00+00	1	150.41612130105008
2026-02-14 20:51:00+00	1	154.50727235131095
2026-02-14 20:53:00+00	1	154.32336944203212
2026-02-14 20:55:00+00	1	137.7309330365247
2026-02-14 20:57:00+00	1	134.86175595014925
2026-02-14 20:59:00+00	1	153.9412989797843
2026-02-14 20:00:00+00	2	35.829563720560266
2026-02-14 20:02:00+00	2	34.664957992066
2026-02-14 20:04:00+00	2	36.88349490938676
2026-02-14 20:06:00+00	2	33.85082578800289
2026-02-14 20:08:00+00	2	31.989800305834724
2026-02-14 20:10:00+00	2	34.906224206786675
2026-02-14 20:12:00+00	2	34.666114579163505
2026-02-14 20:14:00+00	2	36.45280108394484
2026-02-14 20:15:00+00	2	41.756334408561784
2026-02-14 20:17:00+00	2	37.366584219411884
2026-02-14 20:19:00+00	2	29.85560965718346
2026-02-14 20:21:00+00	2	36.008547355750274
2026-02-14 20:23:00+00	2	38.31340204281734
2026-02-14 20:25:00+00	2	33.35505147268235
2026-02-14 20:27:00+00	2	29.93348767898321
2026-02-14 20:29:00+00	2	29.36737392771824
2026-02-14 20:30:00+00	2	29.740705926106052
2026-02-14 20:32:00+00	2	29.00121354141423
2026-02-14 20:34:00+00	2	31.70040104618229
2026-02-14 20:36:00+00	2	36.75342200010354
2026-02-14 20:38:00+00	2	31.60400427239959
2026-02-14 20:40:00+00	2	37.292032993442994
2026-02-14 20:42:00+00	2	36.99577061408583
2026-02-14 20:44:00+00	2	33.10260333102048
2026-02-14 20:45:00+00	2	36.59623243701333
2026-02-14 20:47:00+00	2	34.41708346140395
2026-02-14 20:49:00+00	2	41.03366233004308
2026-02-14 20:51:00+00	2	31.311980619624688
2026-02-14 20:53:00+00	2	40.65103149955296
2026-02-14 20:55:00+00	2	29.12472030483132
2026-02-14 20:57:00+00	2	34.75400110770189
2026-02-14 20:59:00+00	2	35.98445720544583
2026-02-14 20:00:00+00	3	2.601180851381402
2026-02-14 20:02:00+00	3	2.0279787301121845
2026-02-14 20:04:00+00	3	2.304349874156985
2026-02-14 20:06:00+00	3	2.6363744793972637
2026-02-14 20:08:00+00	3	2.1088472992757077
2026-02-14 20:10:00+00	3	2.43805671827248
2026-02-14 20:12:00+00	3	2.403839579255131
2026-02-14 20:14:00+00	3	2.2835018088019674
2026-02-14 20:15:00+00	3	1.674815738150147
2026-02-14 20:17:00+00	3	2.018017270144886
2026-02-14 20:19:00+00	3	2.0616052379413765
2026-02-14 20:21:00+00	3	2.316742645133753
2026-02-14 20:23:00+00	3	2.0233023421385563
2026-02-14 20:25:00+00	3	2.0311545019975177
2026-02-14 20:27:00+00	3	2.0306118176455406
2026-02-14 20:29:00+00	3	1.6407770035327962
2026-02-14 20:30:00+00	3	1.9082589600889834
2026-02-14 20:32:00+00	3	2.5360878208318165
2026-02-14 20:34:00+00	3	2.5411268150552364
2026-02-14 20:36:00+00	3	1.8354459119592639
2026-02-14 20:38:00+00	3	2.4495848727933396
2026-02-14 20:40:00+00	3	2.057294954315199
2026-02-14 20:42:00+00	3	2.108235391197409
2026-02-14 20:44:00+00	3	1.9516840313950736
2026-02-14 20:45:00+00	3	1.8304300894111785
2026-02-14 20:47:00+00	3	2.2482657866776807
2026-02-14 20:49:00+00	3	2.3690194688168016
2026-02-14 20:51:00+00	3	2.3142856076541047
2026-02-14 20:53:00+00	3	2.2395174453728486
2026-02-14 20:55:00+00	3	1.9830928111578905
2026-02-14 20:57:00+00	3	2.3844630740008337
2026-02-14 20:59:00+00	3	2.206224494532141
2026-02-14 20:00:00+00	4	9.68577405245211
2026-02-14 20:02:00+00	4	13.870669677733245
2026-02-14 20:04:00+00	4	11.804887240952665
2026-02-14 20:06:00+00	4	9.59391354341957
2026-02-14 20:08:00+00	4	13.347144752404196
2026-02-14 20:10:00+00	4	11.86606451539704
2026-02-14 20:12:00+00	4	12.73502557103815
2026-02-14 20:14:00+00	4	13.917972434946027
2026-02-14 20:15:00+00	4	10.672642813294365
2026-02-14 20:17:00+00	4	10.8721042858871
2026-02-14 20:19:00+00	4	12.038261521571059
2026-02-14 20:21:00+00	4	13.581865544105765
2026-02-14 20:23:00+00	4	10.35206698394482
2026-02-14 20:25:00+00	4	13.848283946201796
2026-02-14 20:27:00+00	4	11.280122028262852
2026-02-14 20:29:00+00	4	13.20756691364192
2026-02-14 20:30:00+00	4	10.416985761031185
2026-02-14 20:32:00+00	4	12.47484190409272
2026-02-14 20:34:00+00	4	12.099189284871263
2026-02-14 20:36:00+00	4	12.687378446103798
2026-02-14 20:38:00+00	4	10.324408237811797
2026-02-14 20:40:00+00	4	10.598888689045793
2026-02-14 20:42:00+00	4	13.588657566371229
2026-02-14 20:44:00+00	4	13.62346158857898
2026-02-14 20:45:00+00	4	11.135333884589597
2026-02-14 20:47:00+00	4	13.58723019058993
2026-02-14 20:49:00+00	4	10.601360670601164
2026-02-14 20:51:00+00	4	13.433056999885766
2026-02-14 20:53:00+00	4	9.919456603675368
2026-02-14 20:55:00+00	4	11.884179700731801
2026-02-14 20:57:00+00	4	10.588947710115843
2026-02-14 20:59:00+00	4	11.739866214065163
2026-02-14 20:00:00+00	5	0
2026-02-14 20:02:00+00	5	0
2026-02-14 20:04:00+00	5	0
2026-02-14 20:06:00+00	5	0
2026-02-14 20:08:00+00	5	0
2026-02-14 20:10:00+00	5	0
2026-02-14 20:12:00+00	5	0
2026-02-14 20:14:00+00	5	0
2026-02-14 20:15:00+00	5	0
2026-02-14 20:17:00+00	5	0
2026-02-14 20:19:00+00	5	0
2026-02-14 20:21:00+00	5	0
2026-02-14 20:23:00+00	5	0
2026-02-14 20:25:00+00	5	0
2026-02-14 20:27:00+00	5	0
2026-02-14 20:29:00+00	5	0
2026-02-14 20:30:00+00	5	0
2026-02-14 20:32:00+00	5	0
2026-02-14 20:34:00+00	5	0
2026-02-14 20:36:00+00	5	0
2026-02-14 20:38:00+00	5	0
2026-02-14 20:40:00+00	5	0
2026-02-14 20:42:00+00	5	0
2026-02-14 20:44:00+00	5	0
2026-02-14 20:45:00+00	5	0
2026-02-14 20:47:00+00	5	0
2026-02-14 20:49:00+00	5	0
2026-02-14 20:51:00+00	5	0
2026-02-14 20:53:00+00	5	0
2026-02-14 20:55:00+00	5	0
2026-02-14 20:57:00+00	5	0
2026-02-14 20:59:00+00	5	0
\.


--
-- Data for Name: _hyper_2_26_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_26_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 21:00:00+00	1	118.08702883836774
2026-02-14 21:02:00+00	1	163.73649712618715
2026-02-14 21:04:00+00	1	124.22010381973182
2026-02-14 21:06:00+00	1	116.38115940204672
2026-02-14 21:08:00+00	1	161.1182733790965
2026-02-14 21:10:00+00	1	121.93081430186886
2026-02-14 21:12:00+00	1	143.06501708919603
2026-02-14 21:14:00+00	1	156.21377032482988
2026-02-14 21:00:00+00	2	31.14418459715532
2026-02-14 21:02:00+00	2	30.880799169007734
2026-02-14 21:04:00+00	2	39.38717375656627
2026-02-14 21:06:00+00	2	31.402352430632696
2026-02-14 21:08:00+00	2	35.88746885176901
2026-02-14 21:10:00+00	2	30.454131162865906
2026-02-14 21:12:00+00	2	34.91821622996154
2026-02-14 21:14:00+00	2	32.658296313394274
2026-02-14 21:00:00+00	3	2.0108467141368918
2026-02-14 21:02:00+00	3	2.1716921683315547
2026-02-14 21:04:00+00	3	1.812831836866617
2026-02-14 21:06:00+00	3	1.8189491129355175
2026-02-14 21:08:00+00	3	2.116691149539444
2026-02-14 21:10:00+00	3	2.472819008241075
2026-02-14 21:12:00+00	3	2.201674366481248
2026-02-14 21:14:00+00	3	1.8852706656070064
2026-02-14 21:00:00+00	4	13.27871148121265
2026-02-14 21:02:00+00	4	15.43758802987635
2026-02-14 21:04:00+00	4	14.433411414139622
2026-02-14 21:06:00+00	4	15.337996731748326
2026-02-14 21:08:00+00	4	12.491423746384047
2026-02-14 21:10:00+00	4	14.710392301019015
2026-02-14 21:12:00+00	4	15.394381111494488
2026-02-14 21:14:00+00	4	12.758896551928284
2026-02-14 21:00:00+00	5	0
2026-02-14 21:02:00+00	5	0
2026-02-14 21:04:00+00	5	0
2026-02-14 21:06:00+00	5	0
2026-02-14 21:08:00+00	5	0
2026-02-14 21:10:00+00	5	0
2026-02-14 21:12:00+00	5	0
2026-02-14 21:14:00+00	5	0
\.


--
-- Data for Name: _hyper_2_27_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_27_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 22:06:06.310416+00	6	0.12344999694824219
2026-02-14 22:06:26.310707+00	6	0.12344999694824219
2026-02-14 22:06:46.309105+00	6	0.12344999694824219
2026-02-14 22:07:06.309385+00	6	0.12344999694824219
2026-02-14 22:07:26.314903+00	6	0.12344999694824219
2026-02-14 22:07:46.318753+00	6	0.12344999694824219
2026-02-14 22:07:58.125123+00	6	0.12344999694824219
2026-02-14 22:08:18.092557+00	6	0.12344999694824219
\.


--
-- Data for Name: _hyper_2_2_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_2_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-13 21:00:00+00	1	153.12504116803146
2026-02-13 21:02:00+00	1	125.12325477255185
2026-02-13 21:04:00+00	1	162.6941716274413
2026-02-13 21:06:00+00	1	172.57526716091783
2026-02-13 21:08:00+00	1	126.82010531307282
2026-02-13 21:10:00+00	1	164.32510851497665
2026-02-13 21:12:00+00	1	156.2881635315262
2026-02-13 21:14:00+00	1	172.68974662199204
2026-02-13 21:15:00+00	1	146.16902569002158
2026-02-13 21:17:00+00	1	155.21723228425586
2026-02-13 21:19:00+00	1	146.055265560002
2026-02-13 21:21:00+00	1	161.2604384329278
2026-02-13 21:23:00+00	1	152.4572836680494
2026-02-13 21:25:00+00	1	121.04917254808478
2026-02-13 21:27:00+00	1	119.90684735113544
2026-02-13 21:29:00+00	1	124.18839989252889
2026-02-13 21:30:00+00	1	180.6879332298564
2026-02-13 21:32:00+00	1	155.80659231765608
2026-02-13 21:34:00+00	1	177.88194110215684
2026-02-13 21:36:00+00	1	128.49832654599425
2026-02-13 21:38:00+00	1	155.79065116521986
2026-02-13 21:40:00+00	1	185.94537897987843
2026-02-13 21:42:00+00	1	176.61127223445763
2026-02-13 21:44:00+00	1	147.8743389764465
2026-02-13 21:45:00+00	1	116.31319615893003
2026-02-13 21:47:00+00	1	144.01223279000249
2026-02-13 21:49:00+00	1	123.64542389632022
2026-02-13 21:51:00+00	1	144.8806253804588
2026-02-13 21:53:00+00	1	135.02046975322264
2026-02-13 21:55:00+00	1	155.50848333733157
2026-02-13 21:57:00+00	1	154.97328350194792
2026-02-13 21:59:00+00	1	153.18356218826398
2026-02-13 21:00:00+00	2	32.1046306435418
2026-02-13 21:02:00+00	2	36.094054396485845
2026-02-13 21:04:00+00	2	42.14081030356729
2026-02-13 21:06:00+00	2	36.90544112184844
2026-02-13 21:08:00+00	2	35.42537194084353
2026-02-13 21:10:00+00	2	32.967100343530085
2026-02-13 21:12:00+00	2	41.97928481648711
2026-02-13 21:14:00+00	2	42.81575463858893
2026-02-13 21:15:00+00	2	36.774066062368334
2026-02-13 21:17:00+00	2	41.1671412973323
2026-02-13 21:19:00+00	2	31.481596665175037
2026-02-13 21:21:00+00	2	31.59153042539054
2026-02-13 21:23:00+00	2	42.030574181593735
2026-02-13 21:25:00+00	2	43.08289576569398
2026-02-13 21:27:00+00	2	34.221212090546096
2026-02-13 21:29:00+00	2	41.7113309138289
2026-02-13 21:30:00+00	2	43.38149835717023
2026-02-13 21:32:00+00	2	35.94248869302963
2026-02-13 21:34:00+00	2	34.65716679044332
2026-02-13 21:36:00+00	2	37.757371945781586
2026-02-13 21:38:00+00	2	36.92271388943568
2026-02-13 21:40:00+00	2	31.72438348568585
2026-02-13 21:42:00+00	2	38.733136780950424
2026-02-13 21:44:00+00	2	34.05562419181236
2026-02-13 21:45:00+00	2	34.832472653099536
2026-02-13 21:47:00+00	2	35.81653137629421
2026-02-13 21:49:00+00	2	35.56915637467909
2026-02-13 21:51:00+00	2	31.36536957204704
2026-02-13 21:53:00+00	2	29.335296735233293
2026-02-13 21:55:00+00	2	40.56980383063885
2026-02-13 21:57:00+00	2	32.470890006370134
2026-02-13 21:59:00+00	2	38.40983675006505
2026-02-13 21:00:00+00	3	2.027567918311002
2026-02-13 21:02:00+00	3	2.287711332747896
2026-02-13 21:04:00+00	3	1.9188918400148247
2026-02-13 21:06:00+00	3	2.1568631865880072
2026-02-13 21:08:00+00	3	1.9897216109403055
2026-02-13 21:10:00+00	3	1.9660915940390153
2026-02-13 21:12:00+00	3	1.9137117508068164
2026-02-13 21:14:00+00	3	2.1377350089557416
2026-02-13 21:15:00+00	3	1.6647375412551944
2026-02-13 21:17:00+00	3	2.111657761042806
2026-02-13 21:19:00+00	3	2.0173398837932326
2026-02-13 21:21:00+00	3	1.8693923677061874
2026-02-13 21:23:00+00	3	1.9615608007235137
2026-02-13 21:25:00+00	3	1.7618238888974087
2026-02-13 21:27:00+00	3	2.193904894387869
2026-02-13 21:29:00+00	3	2.018065982157283
2026-02-13 21:30:00+00	3	1.9096163289338726
2026-02-13 21:32:00+00	3	2.191148579545715
2026-02-13 21:34:00+00	3	2.3074826002020545
2026-02-13 21:36:00+00	3	2.7026614495585264
2026-02-13 21:38:00+00	3	2.1334752314326626
2026-02-13 21:40:00+00	3	2.29686240501235
2026-02-13 21:42:00+00	3	1.8496147805185816
2026-02-13 21:44:00+00	3	2.6879422185330024
2026-02-13 21:45:00+00	3	2.01711502338324
2026-02-13 21:47:00+00	3	2.4957341871915157
2026-02-13 21:49:00+00	3	2.637525242596739
2026-02-13 21:51:00+00	3	2.298960652710327
2026-02-13 21:53:00+00	3	2.480403914728837
2026-02-13 21:55:00+00	3	2.218437655729493
2026-02-13 21:57:00+00	3	2.2611857377708393
2026-02-13 21:59:00+00	3	2.0219353661302595
2026-02-13 21:00:00+00	4	12.741843587211564
2026-02-13 21:02:00+00	4	11.758522687143351
2026-02-13 21:04:00+00	4	10.202276157637725
2026-02-13 21:06:00+00	4	14.520606908820353
2026-02-13 21:08:00+00	4	11.047897732588222
2026-02-13 21:10:00+00	4	13.725435763774616
2026-02-13 21:12:00+00	4	11.388613552079844
2026-02-13 21:14:00+00	4	11.385006919351609
2026-02-13 21:15:00+00	4	11.019499365441941
2026-02-13 21:17:00+00	4	9.749029463827803
2026-02-13 21:19:00+00	4	11.320736755807118
2026-02-13 21:21:00+00	4	11.134387279686013
2026-02-13 21:23:00+00	4	11.359557977448448
2026-02-13 21:25:00+00	4	13.55086087528384
2026-02-13 21:27:00+00	4	13.559864839061756
2026-02-13 21:29:00+00	4	12.222548909370646
2026-02-13 21:30:00+00	4	12.056140102329906
2026-02-13 21:32:00+00	4	12.798409316884095
2026-02-13 21:34:00+00	4	13.710656491135017
2026-02-13 21:36:00+00	4	13.78496682475339
2026-02-13 21:38:00+00	4	11.062183583046151
2026-02-13 21:40:00+00	4	10.899513444068358
2026-02-13 21:42:00+00	4	12.317071814463144
2026-02-13 21:44:00+00	4	12.813333538770298
2026-02-13 21:45:00+00	4	13.839303170086097
2026-02-13 21:47:00+00	4	12.46598582090102
2026-02-13 21:49:00+00	4	10.888037832457561
2026-02-13 21:51:00+00	4	14.354353917032943
2026-02-13 21:53:00+00	4	11.692428434039044
2026-02-13 21:55:00+00	4	14.719245873040059
2026-02-13 21:57:00+00	4	13.986226472389557
2026-02-13 21:59:00+00	4	14.101568728909152
2026-02-13 21:00:00+00	5	0
2026-02-13 21:02:00+00	5	0
2026-02-13 21:04:00+00	5	0
2026-02-13 21:06:00+00	5	0
2026-02-13 21:08:00+00	5	0
2026-02-13 21:10:00+00	5	0
2026-02-13 21:12:00+00	5	0
2026-02-13 21:14:00+00	5	0
2026-02-13 21:15:00+00	5	0
2026-02-13 21:17:00+00	5	0
2026-02-13 21:19:00+00	5	0
2026-02-13 21:21:00+00	5	0
2026-02-13 21:23:00+00	5	0
2026-02-13 21:25:00+00	5	0
2026-02-13 21:27:00+00	5	0
2026-02-13 21:29:00+00	5	0
2026-02-13 21:30:00+00	5	0
2026-02-13 21:32:00+00	5	0
2026-02-13 21:34:00+00	5	0
2026-02-13 21:36:00+00	5	0
2026-02-13 21:38:00+00	5	0
2026-02-13 21:40:00+00	5	0
2026-02-13 21:42:00+00	5	0
2026-02-13 21:44:00+00	5	0
2026-02-13 21:45:00+00	5	0
2026-02-13 21:47:00+00	5	0
2026-02-13 21:49:00+00	5	0
2026-02-13 21:51:00+00	5	0
2026-02-13 21:53:00+00	5	0
2026-02-13 21:55:00+00	5	0
2026-02-13 21:57:00+00	5	0
2026-02-13 21:59:00+00	5	0
\.


--
-- Data for Name: _hyper_2_3_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_3_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-13 22:00:00+00	1	18.01940535108103
2026-02-13 22:02:00+00	1	14.509807818677087
2026-02-13 22:04:00+00	1	14.46627354107959
2026-02-13 22:06:00+00	1	17.7974177150689
2026-02-13 22:08:00+00	1	18.82819955099906
2026-02-13 22:10:00+00	1	15.175502322735317
2026-02-13 22:12:00+00	1	19.65232966685826
2026-02-13 22:14:00+00	1	18.42748137024552
2026-02-13 22:15:00+00	1	17.7197891331585
2026-02-13 22:17:00+00	1	14.82576001840932
2026-02-13 22:19:00+00	1	20.340072324114935
2026-02-13 22:21:00+00	1	15.774401602372663
2026-02-13 22:23:00+00	1	18.779309688724204
2026-02-13 22:25:00+00	1	18.29127545648759
2026-02-13 22:27:00+00	1	19.50163919266077
2026-02-13 22:29:00+00	1	19.15689224961765
2026-02-13 22:30:00+00	1	14.340710111484828
2026-02-13 22:32:00+00	1	20.123381508490514
2026-02-13 22:34:00+00	1	16.178497896984297
2026-02-13 22:36:00+00	1	15.893681278001933
2026-02-13 22:38:00+00	1	16.8331829726869
2026-02-13 22:40:00+00	1	16.091512024158988
2026-02-13 22:42:00+00	1	14.028223175907797
2026-02-13 22:44:00+00	1	20.14903626661176
2026-02-13 22:45:00+00	1	16.236473221151453
2026-02-13 22:47:00+00	1	19.201101866613026
2026-02-13 22:49:00+00	1	15.007612822191492
2026-02-13 22:51:00+00	1	16.179309538223738
2026-02-13 22:53:00+00	1	14.202616670562755
2026-02-13 22:55:00+00	1	17.66924535452049
2026-02-13 22:57:00+00	1	16.66429033515245
2026-02-13 22:59:00+00	1	15.102574565988519
2026-02-13 22:00:00+00	2	33.61371906238577
2026-02-13 22:02:00+00	2	30.621506857728903
2026-02-13 22:04:00+00	2	39.57058731805781
2026-02-13 22:06:00+00	2	36.587550387157044
2026-02-13 22:08:00+00	2	39.958231128651526
2026-02-13 22:10:00+00	2	32.447778852253556
2026-02-13 22:12:00+00	2	30.20958283817153
2026-02-13 22:14:00+00	2	29.664276565997074
2026-02-13 22:15:00+00	2	37.912607756796696
2026-02-13 22:17:00+00	2	39.61791718909695
2026-02-13 22:19:00+00	2	29.030039636845306
2026-02-13 22:21:00+00	2	31.442162864932172
2026-02-13 22:23:00+00	2	38.17068685097602
2026-02-13 22:25:00+00	2	40.16874047825079
2026-02-13 22:27:00+00	2	31.30480287557285
2026-02-13 22:29:00+00	2	31.94971159755653
2026-02-13 22:30:00+00	2	36.18778550909627
2026-02-13 22:32:00+00	2	38.99014373085443
2026-02-13 22:34:00+00	2	34.81647071207084
2026-02-13 22:36:00+00	2	38.868393304891455
2026-02-13 22:38:00+00	2	38.77540697592923
2026-02-13 22:40:00+00	2	34.575987766003436
2026-02-13 22:42:00+00	2	37.36731011353362
2026-02-13 22:44:00+00	2	29.168577400613078
2026-02-13 22:45:00+00	2	41.5265177263405
2026-02-13 22:47:00+00	2	32.14625836667371
2026-02-13 22:49:00+00	2	33.68679780276528
2026-02-13 22:51:00+00	2	37.10506213456758
2026-02-13 22:53:00+00	2	39.77729017407157
2026-02-13 22:55:00+00	2	29.378550956355618
2026-02-13 22:57:00+00	2	38.56837788113959
2026-02-13 22:59:00+00	2	35.839265642063445
2026-02-13 22:00:00+00	3	1.9210468882062508
2026-02-13 22:02:00+00	3	2.424227086458763
2026-02-13 22:04:00+00	3	2.322509026869725
2026-02-13 22:06:00+00	3	2.5835339203662495
2026-02-13 22:08:00+00	3	2.4553577370478377
2026-02-13 22:10:00+00	3	2.1791625382125566
2026-02-13 22:12:00+00	3	2.14864151001185
2026-02-13 22:14:00+00	3	2.187597116815171
2026-02-13 22:15:00+00	3	1.854115264894629
2026-02-13 22:17:00+00	3	1.9072724046322602
2026-02-13 22:19:00+00	3	1.5673153329803275
2026-02-13 22:21:00+00	3	2.0175106720441396
2026-02-13 22:23:00+00	3	1.763568816006605
2026-02-13 22:25:00+00	3	1.667568274893867
2026-02-13 22:27:00+00	3	2.2467760872525377
2026-02-13 22:29:00+00	3	1.6194216154573966
2026-02-13 22:30:00+00	3	1.712022023978061
2026-02-13 22:32:00+00	3	2.36000468458624
2026-02-13 22:34:00+00	3	1.7532284146742878
2026-02-13 22:36:00+00	3	1.7474336455886679
2026-02-13 22:38:00+00	3	2.3005150552802283
2026-02-13 22:40:00+00	3	1.8922204265608968
2026-02-13 22:42:00+00	3	1.6331730728800529
2026-02-13 22:44:00+00	3	1.6465664258001078
2026-02-13 22:45:00+00	3	1.8170985386445395
2026-02-13 22:47:00+00	3	1.823261072407698
2026-02-13 22:49:00+00	3	1.9584886949206328
2026-02-13 22:51:00+00	3	2.416563846073319
2026-02-13 22:53:00+00	3	2.0902517811510455
2026-02-13 22:55:00+00	3	1.7908868754654994
2026-02-13 22:57:00+00	3	2.23724517300523
2026-02-13 22:59:00+00	3	2.1323662551931575
2026-02-13 22:00:00+00	4	12.017328907882751
2026-02-13 22:02:00+00	4	14.570202290742428
2026-02-13 22:04:00+00	4	12.301649383818894
2026-02-13 22:06:00+00	4	10.73250543845755
2026-02-13 22:08:00+00	4	12.12541398645203
2026-02-13 22:10:00+00	4	10.886017967724163
2026-02-13 22:12:00+00	4	10.296592454200836
2026-02-13 22:14:00+00	4	14.500518113767402
2026-02-13 22:15:00+00	4	10.785599450778811
2026-02-13 22:17:00+00	4	10.895625379404196
2026-02-13 22:19:00+00	4	12.499036196004472
2026-02-13 22:21:00+00	4	15.075733701481559
2026-02-13 22:23:00+00	4	13.575458842953704
2026-02-13 22:25:00+00	4	13.840711991592238
2026-02-13 22:27:00+00	4	13.004565977360196
2026-02-13 22:29:00+00	4	14.206992696939276
2026-02-13 22:30:00+00	4	10.78789335994311
2026-02-13 22:32:00+00	4	11.954757081916789
2026-02-13 22:34:00+00	4	13.047361590249276
2026-02-13 22:36:00+00	4	10.859741896303916
2026-02-13 22:38:00+00	4	12.059027545431212
2026-02-13 22:40:00+00	4	13.133462660150517
2026-02-13 22:42:00+00	4	13.398320918533681
2026-02-13 22:44:00+00	4	13.156038801483842
2026-02-13 22:45:00+00	4	15.985926143372415
2026-02-13 22:47:00+00	4	14.690136627723321
2026-02-13 22:49:00+00	4	11.59976472481509
2026-02-13 22:51:00+00	4	15.96169931668574
2026-02-13 22:53:00+00	4	15.751503756996037
2026-02-13 22:55:00+00	4	13.189074228468758
2026-02-13 22:57:00+00	4	15.738363804278215
2026-02-13 22:59:00+00	4	14.146823456488427
2026-02-13 22:00:00+00	5	0
2026-02-13 22:02:00+00	5	0
2026-02-13 22:04:00+00	5	0
2026-02-13 22:06:00+00	5	0
2026-02-13 22:08:00+00	5	0
2026-02-13 22:10:00+00	5	0
2026-02-13 22:12:00+00	5	0
2026-02-13 22:14:00+00	5	0
2026-02-13 22:15:00+00	5	0
2026-02-13 22:17:00+00	5	0
2026-02-13 22:19:00+00	5	0
2026-02-13 22:21:00+00	5	0
2026-02-13 22:23:00+00	5	0
2026-02-13 22:25:00+00	5	0
2026-02-13 22:27:00+00	5	0
2026-02-13 22:29:00+00	5	0
2026-02-13 22:30:00+00	5	0
2026-02-13 22:32:00+00	5	0
2026-02-13 22:34:00+00	5	0
2026-02-13 22:36:00+00	5	0
2026-02-13 22:38:00+00	5	0
2026-02-13 22:40:00+00	5	0
2026-02-13 22:42:00+00	5	0
2026-02-13 22:44:00+00	5	0
2026-02-13 22:45:00+00	5	0
2026-02-13 22:47:00+00	5	0
2026-02-13 22:49:00+00	5	0
2026-02-13 22:51:00+00	5	0
2026-02-13 22:53:00+00	5	0
2026-02-13 22:55:00+00	5	0
2026-02-13 22:57:00+00	5	0
2026-02-13 22:59:00+00	5	0
\.


--
-- Data for Name: _hyper_2_4_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_4_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-13 23:00:00+00	1	16.51563381414646
2026-02-13 23:02:00+00	1	12.962240043389203
2026-02-13 23:04:00+00	1	16.209960034550125
2026-02-13 23:06:00+00	1	13.84229570683258
2026-02-13 23:08:00+00	1	17.57916037708081
2026-02-13 23:10:00+00	1	15.49278798275723
2026-02-13 23:12:00+00	1	17.21884613269044
2026-02-13 23:14:00+00	1	15.45689915699814
2026-02-13 23:15:00+00	1	17.236354773863393
2026-02-13 23:17:00+00	1	18.17781137709381
2026-02-13 23:19:00+00	1	16.17862569569426
2026-02-13 23:21:00+00	1	17.26926394399302
2026-02-13 23:23:00+00	1	15.72026624799038
2026-02-13 23:25:00+00	1	15.821763241503657
2026-02-13 23:27:00+00	1	17.164676722524757
2026-02-13 23:29:00+00	1	18.255858162646835
2026-02-13 23:30:00+00	1	15.83437457821007
2026-02-13 23:32:00+00	1	14.48415615084577
2026-02-13 23:34:00+00	1	14.308349675802793
2026-02-13 23:36:00+00	1	14.571495942208665
2026-02-13 23:38:00+00	1	14.825775993992028
2026-02-13 23:40:00+00	1	16.322255024772083
2026-02-13 23:42:00+00	1	14.949110200915245
2026-02-13 23:44:00+00	1	17.729951505138803
2026-02-13 23:45:00+00	1	18.764628884605635
2026-02-13 23:47:00+00	1	19.588536736130486
2026-02-13 23:49:00+00	1	14.800226183848057
2026-02-13 23:51:00+00	1	15.933352118325804
2026-02-13 23:53:00+00	1	16.619807760137338
2026-02-13 23:55:00+00	1	18.003345642326394
2026-02-13 23:57:00+00	1	15.557734458776345
2026-02-13 23:59:00+00	1	17.79639960335446
2026-02-13 23:00:00+00	2	31.693931081388246
2026-02-13 23:02:00+00	2	34.870953347033286
2026-02-13 23:04:00+00	2	36.68422063196721
2026-02-13 23:06:00+00	2	40.62142465463224
2026-02-13 23:08:00+00	2	40.37140154510137
2026-02-13 23:10:00+00	2	28.3856024885851
2026-02-13 23:12:00+00	2	32.73492630568361
2026-02-13 23:14:00+00	2	29.864600869446946
2026-02-13 23:15:00+00	2	42.3318602546733
2026-02-13 23:17:00+00	2	36.772684601708086
2026-02-13 23:19:00+00	2	38.91844387400513
2026-02-13 23:21:00+00	2	38.44031697879224
2026-02-13 23:23:00+00	2	33.2796688160948
2026-02-13 23:25:00+00	2	42.27439444787149
2026-02-13 23:27:00+00	2	38.71102122539022
2026-02-13 23:29:00+00	2	42.58626642496385
2026-02-13 23:30:00+00	2	39.35765307152875
2026-02-13 23:32:00+00	2	34.08967333781715
2026-02-13 23:34:00+00	2	29.862534417798873
2026-02-13 23:36:00+00	2	32.13886460110558
2026-02-13 23:38:00+00	2	33.63946815100421
2026-02-13 23:40:00+00	2	39.89361611921037
2026-02-13 23:42:00+00	2	39.21750750902273
2026-02-13 23:44:00+00	2	40.34222495301574
2026-02-13 23:45:00+00	2	46.249179845524424
2026-02-13 23:47:00+00	2	41.83897182953011
2026-02-13 23:49:00+00	2	43.469529748911796
2026-02-13 23:51:00+00	2	42.90330869959317
2026-02-13 23:53:00+00	2	33.89656948756484
2026-02-13 23:55:00+00	2	32.861674154533496
2026-02-13 23:57:00+00	2	45.15274713263228
2026-02-13 23:59:00+00	2	35.17540894485301
2026-02-13 23:00:00+00	3	2.3230803664022157
2026-02-13 23:02:00+00	3	2.0442316346053144
2026-02-13 23:04:00+00	3	2.1625027550601206
2026-02-13 23:06:00+00	3	2.3172826950905683
2026-02-13 23:08:00+00	3	1.7760044424613155
2026-02-13 23:10:00+00	3	2.2619395787332492
2026-02-13 23:12:00+00	3	2.2839577934414486
2026-02-13 23:14:00+00	3	2.294607089184584
2026-02-13 23:15:00+00	3	2.4885702043626985
2026-02-13 23:17:00+00	3	2.6106609709931985
2026-02-13 23:19:00+00	3	2.083769124024873
2026-02-13 23:21:00+00	3	2.723557970923832
2026-02-13 23:23:00+00	3	2.033881756937725
2026-02-13 23:25:00+00	3	2.4889405060411307
2026-02-13 23:27:00+00	3	1.8992996001446594
2026-02-13 23:29:00+00	3	2.2363923002341273
2026-02-13 23:30:00+00	3	2.033948336459711
2026-02-13 23:32:00+00	3	2.019323405373599
2026-02-13 23:34:00+00	3	2.000659098649392
2026-02-13 23:36:00+00	3	1.8781809329174424
2026-02-13 23:38:00+00	3	2.086474249843386
2026-02-13 23:40:00+00	3	1.934947639397731
2026-02-13 23:42:00+00	3	1.9794254191045273
2026-02-13 23:44:00+00	3	2.385032102725893
2026-02-13 23:45:00+00	3	2.681728671711719
2026-02-13 23:47:00+00	3	2.4108443966598325
2026-02-13 23:49:00+00	3	2.1488648448177674
2026-02-13 23:51:00+00	3	2.424814093930345
2026-02-13 23:53:00+00	3	1.8783146925495398
2026-02-13 23:55:00+00	3	2.045482170513338
2026-02-13 23:57:00+00	3	2.6340566352645434
2026-02-13 23:59:00+00	3	2.580990222132433
2026-02-13 23:00:00+00	4	12.921050895216544
2026-02-13 23:02:00+00	4	12.907222417812298
2026-02-13 23:04:00+00	4	13.64867834980592
2026-02-13 23:06:00+00	4	11.325321618670756
2026-02-13 23:08:00+00	4	13.333931459573568
2026-02-13 23:10:00+00	4	10.829358335888035
2026-02-13 23:12:00+00	4	13.337786033427431
2026-02-13 23:14:00+00	4	15.4613302574638
2026-02-13 23:15:00+00	4	12.220180681297776
2026-02-13 23:17:00+00	4	16.178519292822266
2026-02-13 23:19:00+00	4	13.950105646525932
2026-02-13 23:21:00+00	4	12.580469789679855
2026-02-13 23:23:00+00	4	15.060018300930437
2026-02-13 23:25:00+00	4	13.096472658374504
2026-02-13 23:27:00+00	4	13.856867530824243
2026-02-13 23:29:00+00	4	13.469125386628606
2026-02-13 23:30:00+00	4	10.741452623447376
2026-02-13 23:32:00+00	4	13.902141668197944
2026-02-13 23:34:00+00	4	10.31825855954433
2026-02-13 23:36:00+00	4	10.63780058765198
2026-02-13 23:38:00+00	4	13.261876576299493
2026-02-13 23:40:00+00	4	10.007014419522562
2026-02-13 23:42:00+00	4	12.96066631820593
2026-02-13 23:44:00+00	4	13.176508769450898
2026-02-13 23:45:00+00	4	13.126747302953394
2026-02-13 23:47:00+00	4	12.337019084951017
2026-02-13 23:49:00+00	4	15.599748175018666
2026-02-13 23:51:00+00	4	10.853314634025804
2026-02-13 23:53:00+00	4	11.827166532621181
2026-02-13 23:55:00+00	4	12.50705836048229
2026-02-13 23:57:00+00	4	12.634330706726876
2026-02-13 23:59:00+00	4	15.472401397473678
2026-02-13 23:00:00+00	5	0
2026-02-13 23:02:00+00	5	0
2026-02-13 23:04:00+00	5	0
2026-02-13 23:06:00+00	5	0
2026-02-13 23:08:00+00	5	0
2026-02-13 23:10:00+00	5	0
2026-02-13 23:12:00+00	5	0
2026-02-13 23:14:00+00	5	0
2026-02-13 23:15:00+00	5	0
2026-02-13 23:17:00+00	5	0
2026-02-13 23:19:00+00	5	0
2026-02-13 23:21:00+00	5	0
2026-02-13 23:23:00+00	5	0
2026-02-13 23:25:00+00	5	0
2026-02-13 23:27:00+00	5	0
2026-02-13 23:29:00+00	5	0
2026-02-13 23:30:00+00	5	0
2026-02-13 23:32:00+00	5	0
2026-02-13 23:34:00+00	5	0
2026-02-13 23:36:00+00	5	0
2026-02-13 23:38:00+00	5	0
2026-02-13 23:40:00+00	5	0
2026-02-13 23:42:00+00	5	0
2026-02-13 23:44:00+00	5	0
2026-02-13 23:45:00+00	5	0
2026-02-13 23:47:00+00	5	0
2026-02-13 23:49:00+00	5	0
2026-02-13 23:51:00+00	5	0
2026-02-13 23:53:00+00	5	0
2026-02-13 23:55:00+00	5	0
2026-02-13 23:57:00+00	5	0
2026-02-13 23:59:00+00	5	0
\.


--
-- Data for Name: _hyper_2_5_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_5_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 00:00:00+00	1	12.434425882726911
2026-02-14 00:02:00+00	1	12.61490515725995
2026-02-14 00:04:00+00	1	13.014268852050026
2026-02-14 00:06:00+00	1	17.01455855477759
2026-02-14 00:08:00+00	1	13.791788225488599
2026-02-14 00:10:00+00	1	13.921042848972249
2026-02-14 00:12:00+00	1	16.84528619516474
2026-02-14 00:14:00+00	1	15.439354014495882
2026-02-14 00:15:00+00	1	13.786497595529868
2026-02-14 00:17:00+00	1	15.849686012634654
2026-02-14 00:19:00+00	1	14.386337329812008
2026-02-14 00:21:00+00	1	14.839618286979848
2026-02-14 00:23:00+00	1	13.78460833286692
2026-02-14 00:25:00+00	1	12.87024524883394
2026-02-14 00:27:00+00	1	11.895162461511138
2026-02-14 00:29:00+00	1	15.741678951895956
2026-02-14 00:30:00+00	1	17.83914057764237
2026-02-14 00:32:00+00	1	13.637808224733766
2026-02-14 00:34:00+00	1	18.52839894816588
2026-02-14 00:36:00+00	1	15.854576963075415
2026-02-14 00:38:00+00	1	19.329359585875775
2026-02-14 00:40:00+00	1	13.817269455874273
2026-02-14 00:42:00+00	1	15.550863365576525
2026-02-14 00:44:00+00	1	16.342249931779758
2026-02-14 00:45:00+00	1	16.328851873525608
2026-02-14 00:47:00+00	1	14.644807323505402
2026-02-14 00:49:00+00	1	14.76667362401505
2026-02-14 00:51:00+00	1	12.729681306325912
2026-02-14 00:53:00+00	1	12.810744359525215
2026-02-14 00:55:00+00	1	13.620110085932774
2026-02-14 00:57:00+00	1	14.082405690471543
2026-02-14 00:59:00+00	1	13.462907258500977
2026-02-14 00:00:00+00	2	45.179195568220365
2026-02-14 00:02:00+00	2	44.867448291807165
2026-02-14 00:04:00+00	2	44.87171680230418
2026-02-14 00:06:00+00	2	39.382850390303965
2026-02-14 00:08:00+00	2	38.703536193275404
2026-02-14 00:10:00+00	2	37.02746162734349
2026-02-14 00:12:00+00	2	34.910985454856394
2026-02-14 00:14:00+00	2	33.26502143289545
2026-02-14 00:15:00+00	2	42.22480313090319
2026-02-14 00:17:00+00	2	39.385670071472774
2026-02-14 00:19:00+00	2	37.13241301013327
2026-02-14 00:21:00+00	2	36.23648171180959
2026-02-14 00:23:00+00	2	31.71518417209141
2026-02-14 00:25:00+00	2	40.60664276847014
2026-02-14 00:27:00+00	2	32.151974742598036
2026-02-14 00:29:00+00	2	36.555697196482654
2026-02-14 00:30:00+00	2	30.190312004464715
2026-02-14 00:32:00+00	2	30.764667668917628
2026-02-14 00:34:00+00	2	30.67770187486832
2026-02-14 00:36:00+00	2	31.330005766745575
2026-02-14 00:38:00+00	2	38.74364257957085
2026-02-14 00:40:00+00	2	37.15407830303908
2026-02-14 00:42:00+00	2	29.179485932775677
2026-02-14 00:44:00+00	2	36.34533457989542
2026-02-14 00:45:00+00	2	35.47990720402243
2026-02-14 00:47:00+00	2	38.790022486018174
2026-02-14 00:49:00+00	2	41.04337389981215
2026-02-14 00:51:00+00	2	42.59229675607461
2026-02-14 00:53:00+00	2	34.82897671306708
2026-02-14 00:55:00+00	2	36.443998733322985
2026-02-14 00:57:00+00	2	33.508967266360926
2026-02-14 00:59:00+00	2	34.42163988966361
2026-02-14 00:00:00+00	3	1.6642925065418706
2026-02-14 00:02:00+00	3	1.7267443307437484
2026-02-14 00:04:00+00	3	2.2220626899357594
2026-02-14 00:06:00+00	3	2.0849244796126194
2026-02-14 00:08:00+00	3	1.7498858260212262
2026-02-14 00:10:00+00	3	2.1421651104989152
2026-02-14 00:12:00+00	3	2.128554334209182
2026-02-14 00:14:00+00	3	1.6946728881392554
2026-02-14 00:15:00+00	3	1.7400374070822684
2026-02-14 00:17:00+00	3	2.0193183635585563
2026-02-14 00:19:00+00	3	1.6733768261850852
2026-02-14 00:21:00+00	3	1.5969865755078025
2026-02-14 00:23:00+00	3	1.6812217549066781
2026-02-14 00:25:00+00	3	1.7987247621626787
2026-02-14 00:27:00+00	3	1.83962176232082
2026-02-14 00:29:00+00	3	2.1547776763646516
2026-02-14 00:30:00+00	3	2.5506206767447615
2026-02-14 00:32:00+00	3	2.1429292275659293
2026-02-14 00:34:00+00	3	1.8737480244480018
2026-02-14 00:36:00+00	3	2.6590335274264905
2026-02-14 00:38:00+00	3	2.2794648888544393
2026-02-14 00:40:00+00	3	1.931854872919637
2026-02-14 00:42:00+00	3	1.9854884882670654
2026-02-14 00:44:00+00	3	2.537498037229227
2026-02-14 00:45:00+00	3	2.308370611534671
2026-02-14 00:47:00+00	3	2.1893972160955752
2026-02-14 00:49:00+00	3	2.1179315859309527
2026-02-14 00:51:00+00	3	2.0297969025295997
2026-02-14 00:53:00+00	3	2.086674092709098
2026-02-14 00:55:00+00	3	2.66626812828466
2026-02-14 00:57:00+00	3	2.295712166892784
2026-02-14 00:59:00+00	3	2.2837190642842793
2026-02-14 00:00:00+00	4	12.087010889382896
2026-02-14 00:02:00+00	4	12.636466796796109
2026-02-14 00:04:00+00	4	14.165282737598476
2026-02-14 00:06:00+00	4	10.213009963082666
2026-02-14 00:08:00+00	4	12.462548022193236
2026-02-14 00:10:00+00	4	14.002545056018995
2026-02-14 00:12:00+00	4	9.828010628301895
2026-02-14 00:14:00+00	4	11.70262215010701
2026-02-14 00:15:00+00	4	14.256507267428049
2026-02-14 00:17:00+00	4	14.189527716867923
2026-02-14 00:19:00+00	4	12.662090330612086
2026-02-14 00:21:00+00	4	14.169020755379332
2026-02-14 00:23:00+00	4	13.724932946418294
2026-02-14 00:25:00+00	4	10.677509179538639
2026-02-14 00:27:00+00	4	12.214271765321346
2026-02-14 00:29:00+00	4	13.58628122773503
2026-02-14 00:30:00+00	4	12.692974155163391
2026-02-14 00:32:00+00	4	11.005935971897692
2026-02-14 00:34:00+00	4	15.463809056794986
2026-02-14 00:36:00+00	4	11.13539331661041
2026-02-14 00:38:00+00	4	13.254482534955454
2026-02-14 00:40:00+00	4	12.865919110750191
2026-02-14 00:42:00+00	4	11.51223991101488
2026-02-14 00:44:00+00	4	14.520379096841832
2026-02-14 00:45:00+00	4	10.2448715160902
2026-02-14 00:47:00+00	4	14.377515354178492
2026-02-14 00:49:00+00	4	10.835411363432414
2026-02-14 00:51:00+00	4	14.299057524520569
2026-02-14 00:53:00+00	4	13.134873811426747
2026-02-14 00:55:00+00	4	11.679098350245727
2026-02-14 00:57:00+00	4	14.109780479812594
2026-02-14 00:59:00+00	4	13.308808830716563
2026-02-14 00:00:00+00	5	0
2026-02-14 00:02:00+00	5	0
2026-02-14 00:04:00+00	5	0
2026-02-14 00:06:00+00	5	0
2026-02-14 00:08:00+00	5	0
2026-02-14 00:10:00+00	5	0
2026-02-14 00:12:00+00	5	0
2026-02-14 00:14:00+00	5	0
2026-02-14 00:15:00+00	5	0
2026-02-14 00:17:00+00	5	0
2026-02-14 00:19:00+00	5	0
2026-02-14 00:21:00+00	5	0
2026-02-14 00:23:00+00	5	0
2026-02-14 00:25:00+00	5	0
2026-02-14 00:27:00+00	5	0
2026-02-14 00:29:00+00	5	0
2026-02-14 00:30:00+00	5	0
2026-02-14 00:32:00+00	5	0
2026-02-14 00:34:00+00	5	0
2026-02-14 00:36:00+00	5	0
2026-02-14 00:38:00+00	5	0
2026-02-14 00:40:00+00	5	0
2026-02-14 00:42:00+00	5	0
2026-02-14 00:44:00+00	5	0
2026-02-14 00:45:00+00	5	0
2026-02-14 00:47:00+00	5	0
2026-02-14 00:49:00+00	5	0
2026-02-14 00:51:00+00	5	0
2026-02-14 00:53:00+00	5	0
2026-02-14 00:55:00+00	5	0
2026-02-14 00:57:00+00	5	0
2026-02-14 00:59:00+00	5	0
\.


--
-- Data for Name: _hyper_2_6_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_6_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 01:00:00+00	1	13.94284363191153
2026-02-14 01:02:00+00	1	18.377629062282516
2026-02-14 01:04:00+00	1	18.27050352669754
2026-02-14 01:06:00+00	1	16.864587983115353
2026-02-14 01:08:00+00	1	14.21278538436421
2026-02-14 01:10:00+00	1	17.763635094200534
2026-02-14 01:12:00+00	1	16.332290929794993
2026-02-14 01:14:00+00	1	15.892122485865544
2026-02-14 01:15:00+00	1	14.60515006809059
2026-02-14 01:17:00+00	1	13.915242039014322
2026-02-14 01:19:00+00	1	17.015789829168842
2026-02-14 01:21:00+00	1	20.122537972404608
2026-02-14 01:23:00+00	1	17.534433383989533
2026-02-14 01:25:00+00	1	16.744587445527017
2026-02-14 01:27:00+00	1	19.646085092887212
2026-02-14 01:29:00+00	1	17.445760050578677
2026-02-14 01:30:00+00	1	17.33817298223631
2026-02-14 01:32:00+00	1	14.12997280004856
2026-02-14 01:34:00+00	1	15.343098445088005
2026-02-14 01:36:00+00	1	14.392419104361204
2026-02-14 01:38:00+00	1	12.93955321193067
2026-02-14 01:40:00+00	1	14.147393755024227
2026-02-14 01:42:00+00	1	17.053969578833726
2026-02-14 01:44:00+00	1	15.067682622129688
2026-02-14 01:45:00+00	1	12.92634410314943
2026-02-14 01:47:00+00	1	14.09877299761356
2026-02-14 01:49:00+00	1	12.378407333889363
2026-02-14 01:51:00+00	1	12.64328638558322
2026-02-14 01:53:00+00	1	17.49613017781497
2026-02-14 01:55:00+00	1	14.15471364650126
2026-02-14 01:57:00+00	1	15.536465674483328
2026-02-14 01:59:00+00	1	15.701424182284194
2026-02-14 01:00:00+00	2	29.442929010710927
2026-02-14 01:02:00+00	2	37.99246932105375
2026-02-14 01:04:00+00	2	32.87461023046212
2026-02-14 01:06:00+00	2	41.0326622401912
2026-02-14 01:08:00+00	2	28.67136722240864
2026-02-14 01:10:00+00	2	39.63646194859454
2026-02-14 01:12:00+00	2	28.8325061297124
2026-02-14 01:14:00+00	2	38.57075811376477
2026-02-14 01:15:00+00	2	34.599493329499616
2026-02-14 01:17:00+00	2	33.18190052707457
2026-02-14 01:19:00+00	2	27.11727223187605
2026-02-14 01:21:00+00	2	32.903749024492235
2026-02-14 01:23:00+00	2	33.93459450969958
2026-02-14 01:25:00+00	2	28.733332058848443
2026-02-14 01:27:00+00	2	27.466160446259256
2026-02-14 01:29:00+00	2	34.764276465267784
2026-02-14 01:30:00+00	2	41.21812797339299
2026-02-14 01:32:00+00	2	41.54970846249423
2026-02-14 01:34:00+00	2	39.74385867222476
2026-02-14 01:36:00+00	2	32.168504990833064
2026-02-14 01:38:00+00	2	33.386448834746574
2026-02-14 01:40:00+00	2	34.781266907001786
2026-02-14 01:42:00+00	2	35.11333859493352
2026-02-14 01:44:00+00	2	38.317565472799785
2026-02-14 01:45:00+00	2	38.08945852352688
2026-02-14 01:47:00+00	2	38.39303122326088
2026-02-14 01:49:00+00	2	30.76207759720205
2026-02-14 01:51:00+00	2	33.23861471540914
2026-02-14 01:53:00+00	2	38.688161352532305
2026-02-14 01:55:00+00	2	29.016654320635265
2026-02-14 01:57:00+00	2	34.38161657932156
2026-02-14 01:59:00+00	2	38.220116099917185
2026-02-14 01:00:00+00	3	1.8179858238174746
2026-02-14 01:02:00+00	3	2.1674896129472
2026-02-14 01:04:00+00	3	2.0356617679899087
2026-02-14 01:06:00+00	3	1.9956706469431384
2026-02-14 01:08:00+00	3	1.8219193552984343
2026-02-14 01:10:00+00	3	2.3952548113598957
2026-02-14 01:12:00+00	3	1.9555821799915094
2026-02-14 01:14:00+00	3	2.1719462056924153
2026-02-14 01:15:00+00	3	2.2546466077848586
2026-02-14 01:17:00+00	3	2.1291432832368433
2026-02-14 01:19:00+00	3	2.3186018976772496
2026-02-14 01:21:00+00	3	2.589541526630709
2026-02-14 01:23:00+00	3	1.9489700423210348
2026-02-14 01:25:00+00	3	2.5775487851813046
2026-02-14 01:27:00+00	3	2.15784329494718
2026-02-14 01:29:00+00	3	1.8335496568544276
2026-02-14 01:30:00+00	3	2.033797608639173
2026-02-14 01:32:00+00	3	1.7695028049883528
2026-02-14 01:34:00+00	3	2.3630293069653074
2026-02-14 01:36:00+00	3	1.975374898884641
2026-02-14 01:38:00+00	3	2.387866657500188
2026-02-14 01:40:00+00	3	1.6543185270993053
2026-02-14 01:42:00+00	3	1.7680579475886398
2026-02-14 01:44:00+00	3	2.083170026356612
2026-02-14 01:45:00+00	3	1.8989722522782428
2026-02-14 01:47:00+00	3	2.0624398506106103
2026-02-14 01:49:00+00	3	2.0874409415490898
2026-02-14 01:51:00+00	3	2.001906100259599
2026-02-14 01:53:00+00	3	2.0086354433751565
2026-02-14 01:55:00+00	3	2.052440654352968
2026-02-14 01:57:00+00	3	1.8184247453590678
2026-02-14 01:59:00+00	3	1.7280625259976254
2026-02-14 01:00:00+00	4	11.978372745748853
2026-02-14 01:02:00+00	4	10.53212472950521
2026-02-14 01:04:00+00	4	10.030500623358408
2026-02-14 01:06:00+00	4	13.035273587853327
2026-02-14 01:08:00+00	4	13.213371295992399
2026-02-14 01:10:00+00	4	13.045674508533937
2026-02-14 01:12:00+00	4	11.186887493599142
2026-02-14 01:14:00+00	4	11.935036381015339
2026-02-14 01:15:00+00	4	11.910646931067697
2026-02-14 01:17:00+00	4	13.341905704126283
2026-02-14 01:19:00+00	4	12.915775220724951
2026-02-14 01:21:00+00	4	12.480513195046747
2026-02-14 01:23:00+00	4	10.665855043340608
2026-02-14 01:25:00+00	4	11.500576435325634
2026-02-14 01:27:00+00	4	13.577993277057308
2026-02-14 01:29:00+00	4	13.020218868103667
2026-02-14 01:30:00+00	4	10.205025484256796
2026-02-14 01:32:00+00	4	10.498135283512402
2026-02-14 01:34:00+00	4	12.036688515318332
2026-02-14 01:36:00+00	4	12.496989931369688
2026-02-14 01:38:00+00	4	11.86349093683926
2026-02-14 01:40:00+00	4	14.043766181141667
2026-02-14 01:42:00+00	4	10.473856760126596
2026-02-14 01:44:00+00	4	12.345876832219675
2026-02-14 01:45:00+00	4	14.50057196528594
2026-02-14 01:47:00+00	4	12.743489206109942
2026-02-14 01:49:00+00	4	12.54630049259446
2026-02-14 01:51:00+00	4	14.97792491475781
2026-02-14 01:53:00+00	4	11.512566639915102
2026-02-14 01:55:00+00	4	12.43428906594073
2026-02-14 01:57:00+00	4	14.135187726075973
2026-02-14 01:59:00+00	4	15.128764816435046
2026-02-14 01:00:00+00	5	0
2026-02-14 01:02:00+00	5	0
2026-02-14 01:04:00+00	5	0
2026-02-14 01:06:00+00	5	0
2026-02-14 01:08:00+00	5	0
2026-02-14 01:10:00+00	5	0
2026-02-14 01:12:00+00	5	0
2026-02-14 01:14:00+00	5	0
2026-02-14 01:15:00+00	5	0
2026-02-14 01:17:00+00	5	0
2026-02-14 01:19:00+00	5	0
2026-02-14 01:21:00+00	5	0
2026-02-14 01:23:00+00	5	0
2026-02-14 01:25:00+00	5	0
2026-02-14 01:27:00+00	5	0
2026-02-14 01:29:00+00	5	0
2026-02-14 01:30:00+00	5	0
2026-02-14 01:32:00+00	5	0
2026-02-14 01:34:00+00	5	0
2026-02-14 01:36:00+00	5	0
2026-02-14 01:38:00+00	5	0
2026-02-14 01:40:00+00	5	0
2026-02-14 01:42:00+00	5	0
2026-02-14 01:44:00+00	5	0
2026-02-14 01:45:00+00	5	0
2026-02-14 01:47:00+00	5	0
2026-02-14 01:49:00+00	5	0
2026-02-14 01:51:00+00	5	0
2026-02-14 01:53:00+00	5	0
2026-02-14 01:55:00+00	5	0
2026-02-14 01:57:00+00	5	0
2026-02-14 01:59:00+00	5	0
\.


--
-- Data for Name: _hyper_2_7_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_7_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 02:00:00+00	1	18.147190183291546
2026-02-14 02:02:00+00	1	19.544542474402117
2026-02-14 02:04:00+00	1	17.29203182181335
2026-02-14 02:06:00+00	1	19.902033100607934
2026-02-14 02:08:00+00	1	16.075822215611794
2026-02-14 02:10:00+00	1	16.989726102635935
2026-02-14 02:12:00+00	1	16.938289427191815
2026-02-14 02:14:00+00	1	18.862763264408084
2026-02-14 02:15:00+00	1	13.896223328562662
2026-02-14 02:17:00+00	1	13.906467769742811
2026-02-14 02:19:00+00	1	17.322871268032596
2026-02-14 02:21:00+00	1	15.920847595871574
2026-02-14 02:23:00+00	1	12.772785142116128
2026-02-14 02:25:00+00	1	13.215814360304764
2026-02-14 02:27:00+00	1	13.314451030362605
2026-02-14 02:29:00+00	1	18.326340749491823
2026-02-14 02:30:00+00	1	16.677037820494924
2026-02-14 02:32:00+00	1	18.72212752199819
2026-02-14 02:34:00+00	1	16.65645454859694
2026-02-14 02:36:00+00	1	17.134161091188936
2026-02-14 02:38:00+00	1	18.22063049558472
2026-02-14 02:40:00+00	1	16.226982017258933
2026-02-14 02:42:00+00	1	16.055056987654687
2026-02-14 02:44:00+00	1	20.263748821368452
2026-02-14 02:45:00+00	1	16.360116218248123
2026-02-14 02:47:00+00	1	18.37481792812059
2026-02-14 02:49:00+00	1	15.584630623398438
2026-02-14 02:51:00+00	1	16.673285055994814
2026-02-14 02:53:00+00	1	14.27510921345082
2026-02-14 02:55:00+00	1	16.443687971945387
2026-02-14 02:57:00+00	1	16.112189261955198
2026-02-14 02:59:00+00	1	17.836366886961866
2026-02-14 02:00:00+00	2	36.92145350296508
2026-02-14 02:02:00+00	2	30.3165868236553
2026-02-14 02:04:00+00	2	27.955272431057715
2026-02-14 02:06:00+00	2	31.733610667132616
2026-02-14 02:08:00+00	2	32.21789623524358
2026-02-14 02:10:00+00	2	39.97440476370274
2026-02-14 02:12:00+00	2	40.32740702996969
2026-02-14 02:14:00+00	2	29.436796681525607
2026-02-14 02:15:00+00	2	30.37171036293734
2026-02-14 02:17:00+00	2	38.30419738923421
2026-02-14 02:19:00+00	2	40.96465573362745
2026-02-14 02:21:00+00	2	36.52507898159504
2026-02-14 02:23:00+00	2	39.72207117527575
2026-02-14 02:25:00+00	2	29.114509917092477
2026-02-14 02:27:00+00	2	32.106203894846146
2026-02-14 02:29:00+00	2	33.75426898453604
2026-02-14 02:30:00+00	2	38.27187652792226
2026-02-14 02:32:00+00	2	42.473055179827305
2026-02-14 02:34:00+00	2	36.96473339636165
2026-02-14 02:36:00+00	2	33.12605762118052
2026-02-14 02:38:00+00	2	35.873582384662406
2026-02-14 02:40:00+00	2	31.19117455844637
2026-02-14 02:42:00+00	2	34.20071160813864
2026-02-14 02:44:00+00	2	33.225355242377056
2026-02-14 02:45:00+00	2	37.55045532426816
2026-02-14 02:47:00+00	2	41.58621616032533
2026-02-14 02:49:00+00	2	37.38964516867696
2026-02-14 02:51:00+00	2	42.4632579626018
2026-02-14 02:53:00+00	2	39.00478215674184
2026-02-14 02:55:00+00	2	43.6481231695178
2026-02-14 02:57:00+00	2	31.409725602919263
2026-02-14 02:59:00+00	2	34.82065033113494
2026-02-14 02:00:00+00	3	1.9489200095001933
2026-02-14 02:02:00+00	3	2.2321826031374554
2026-02-14 02:04:00+00	3	2.353653968550689
2026-02-14 02:06:00+00	3	2.2937578210363556
2026-02-14 02:08:00+00	3	1.9043160340391194
2026-02-14 02:10:00+00	3	2.388096581085854
2026-02-14 02:12:00+00	3	2.664695714866007
2026-02-14 02:14:00+00	3	2.376407509277522
2026-02-14 02:15:00+00	3	2.286331519221452
2026-02-14 02:17:00+00	3	2.1881688246250524
2026-02-14 02:19:00+00	3	1.9960378911948307
2026-02-14 02:21:00+00	3	1.961153704608691
2026-02-14 02:23:00+00	3	2.4968499975198495
2026-02-14 02:25:00+00	3	2.4797712187625742
2026-02-14 02:27:00+00	3	1.7450675065010237
2026-02-14 02:29:00+00	3	1.8440660476927666
2026-02-14 02:30:00+00	3	2.4573343827271876
2026-02-14 02:32:00+00	3	2.631965799894344
2026-02-14 02:34:00+00	3	2.545080450584747
2026-02-14 02:36:00+00	3	2.086836962214439
2026-02-14 02:38:00+00	3	2.5884326867161076
2026-02-14 02:40:00+00	3	2.54097837070507
2026-02-14 02:42:00+00	3	2.551750924163095
2026-02-14 02:44:00+00	3	2.1183496216786444
2026-02-14 02:45:00+00	3	2.1219623468693367
2026-02-14 02:47:00+00	3	1.7792926549068233
2026-02-14 02:49:00+00	3	2.1846162786665473
2026-02-14 02:51:00+00	3	2.113910660692289
2026-02-14 02:53:00+00	3	2.1424539528281388
2026-02-14 02:55:00+00	3	1.742022791844382
2026-02-14 02:57:00+00	3	2.057839464452692
2026-02-14 02:59:00+00	3	2.462779927666566
2026-02-14 02:00:00+00	4	10.752494089543559
2026-02-14 02:02:00+00	4	10.346112005261338
2026-02-14 02:04:00+00	4	11.577919271955375
2026-02-14 02:06:00+00	4	14.347072890419266
2026-02-14 02:08:00+00	4	13.116830700310654
2026-02-14 02:10:00+00	4	14.074967126362818
2026-02-14 02:12:00+00	4	13.743456882297489
2026-02-14 02:14:00+00	4	11.435594628359958
2026-02-14 02:15:00+00	4	10.101332529875913
2026-02-14 02:17:00+00	4	12.160895878576918
2026-02-14 02:19:00+00	4	12.887016068577397
2026-02-14 02:21:00+00	4	10.147248499863183
2026-02-14 02:23:00+00	4	11.987266054875857
2026-02-14 02:25:00+00	4	13.593575941559385
2026-02-14 02:27:00+00	4	10.986413419302961
2026-02-14 02:29:00+00	4	11.445554835553088
2026-02-14 02:30:00+00	4	11.962091488437474
2026-02-14 02:32:00+00	4	11.485766569806568
2026-02-14 02:34:00+00	4	10.952222710822907
2026-02-14 02:36:00+00	4	12.883693138975694
2026-02-14 02:38:00+00	4	12.853791430620578
2026-02-14 02:40:00+00	4	9.833209166274537
2026-02-14 02:42:00+00	4	10.154615501886433
2026-02-14 02:44:00+00	4	12.455912578858479
2026-02-14 02:45:00+00	4	12.948132416676534
2026-02-14 02:47:00+00	4	14.449837186634262
2026-02-14 02:49:00+00	4	15.398212541242655
2026-02-14 02:51:00+00	4	13.624661284718258
2026-02-14 02:53:00+00	4	12.622604313732134
2026-02-14 02:55:00+00	4	12.35941452921328
2026-02-14 02:57:00+00	4	13.136036695868352
2026-02-14 02:59:00+00	4	14.389317779094336
2026-02-14 02:00:00+00	5	0
2026-02-14 02:02:00+00	5	0
2026-02-14 02:04:00+00	5	0
2026-02-14 02:06:00+00	5	0
2026-02-14 02:08:00+00	5	0
2026-02-14 02:10:00+00	5	0
2026-02-14 02:12:00+00	5	0
2026-02-14 02:14:00+00	5	0
2026-02-14 02:15:00+00	5	0
2026-02-14 02:17:00+00	5	0
2026-02-14 02:19:00+00	5	0
2026-02-14 02:21:00+00	5	0
2026-02-14 02:23:00+00	5	0
2026-02-14 02:25:00+00	5	0
2026-02-14 02:27:00+00	5	0
2026-02-14 02:29:00+00	5	0
2026-02-14 02:30:00+00	5	0
2026-02-14 02:32:00+00	5	0
2026-02-14 02:34:00+00	5	0
2026-02-14 02:36:00+00	5	0
2026-02-14 02:38:00+00	5	0
2026-02-14 02:40:00+00	5	0
2026-02-14 02:42:00+00	5	0
2026-02-14 02:44:00+00	5	0
2026-02-14 02:45:00+00	5	0
2026-02-14 02:47:00+00	5	0
2026-02-14 02:49:00+00	5	0
2026-02-14 02:51:00+00	5	0
2026-02-14 02:53:00+00	5	0
2026-02-14 02:55:00+00	5	0
2026-02-14 02:57:00+00	5	0
2026-02-14 02:59:00+00	5	0
\.


--
-- Data for Name: _hyper_2_8_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_8_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 03:00:00+00	1	13.95841803662321
2026-02-14 03:02:00+00	1	16.59921632223294
2026-02-14 03:04:00+00	1	16.593619002816276
2026-02-14 03:06:00+00	1	15.423740979800947
2026-02-14 03:08:00+00	1	15.103083535499685
2026-02-14 03:10:00+00	1	12.736795257916675
2026-02-14 03:12:00+00	1	12.118967815750544
2026-02-14 03:14:00+00	1	14.572968545967962
2026-02-14 03:15:00+00	1	14.527290105783331
2026-02-14 03:17:00+00	1	14.736478467245348
2026-02-14 03:19:00+00	1	14.276742423919034
2026-02-14 03:21:00+00	1	14.511447840695329
2026-02-14 03:23:00+00	1	16.883558064880873
2026-02-14 03:25:00+00	1	13.813771093210486
2026-02-14 03:27:00+00	1	13.09672635334312
2026-02-14 03:29:00+00	1	13.315604321090397
2026-02-14 03:30:00+00	1	14.816077142836143
2026-02-14 03:32:00+00	1	15.506533099660238
2026-02-14 03:34:00+00	1	18.181415228524138
2026-02-14 03:36:00+00	1	15.386821609544684
2026-02-14 03:38:00+00	1	19.20453189815659
2026-02-14 03:40:00+00	1	13.506249775587557
2026-02-14 03:42:00+00	1	17.3672454886968
2026-02-14 03:44:00+00	1	16.017063897620076
2026-02-14 03:45:00+00	1	17.61316911689477
2026-02-14 03:47:00+00	1	17.761344904134432
2026-02-14 03:49:00+00	1	15.034760495668865
2026-02-14 03:51:00+00	1	20.295805697598116
2026-02-14 03:53:00+00	1	18.960624087209386
2026-02-14 03:55:00+00	1	18.71928652115597
2026-02-14 03:57:00+00	1	17.930544471029858
2026-02-14 03:59:00+00	1	15.454417199778986
2026-02-14 03:00:00+00	2	40.472604529445135
2026-02-14 03:02:00+00	2	29.728051775286012
2026-02-14 03:04:00+00	2	34.106325653659596
2026-02-14 03:06:00+00	2	33.903524027421305
2026-02-14 03:08:00+00	2	34.765732166255624
2026-02-14 03:10:00+00	2	35.95621114944012
2026-02-14 03:12:00+00	2	37.305290260686185
2026-02-14 03:14:00+00	2	38.25656416068411
2026-02-14 03:15:00+00	2	43.4326586173229
2026-02-14 03:17:00+00	2	42.89332622797754
2026-02-14 03:19:00+00	2	40.38146221804876
2026-02-14 03:21:00+00	2	41.094919997410074
2026-02-14 03:23:00+00	2	39.58526461468666
2026-02-14 03:25:00+00	2	41.60611096625793
2026-02-14 03:27:00+00	2	36.89128754700613
2026-02-14 03:29:00+00	2	45.198390069885484
2026-02-14 03:30:00+00	2	41.0384192575885
2026-02-14 03:32:00+00	2	41.39137726540133
2026-02-14 03:34:00+00	2	38.687402217287726
2026-02-14 03:36:00+00	2	42.94603669565994
2026-02-14 03:38:00+00	2	36.187650952964326
2026-02-14 03:40:00+00	2	39.374612696169365
2026-02-14 03:42:00+00	2	33.33572343102444
2026-02-14 03:44:00+00	2	34.18266560720279
2026-02-14 03:45:00+00	2	35.535058779541245
2026-02-14 03:47:00+00	2	35.24167649006109
2026-02-14 03:49:00+00	2	37.32217238102507
2026-02-14 03:51:00+00	2	35.94815532190316
2026-02-14 03:53:00+00	2	32.83505314425139
2026-02-14 03:55:00+00	2	27.737772623286684
2026-02-14 03:57:00+00	2	34.45090312958781
2026-02-14 03:59:00+00	2	30.580348347106472
2026-02-14 03:00:00+00	3	2.0018521901033535
2026-02-14 03:02:00+00	3	1.9332987820114393
2026-02-14 03:04:00+00	3	2.3763321556539285
2026-02-14 03:06:00+00	3	1.7940312175891586
2026-02-14 03:08:00+00	3	1.8483179365061104
2026-02-14 03:10:00+00	3	2.0724033418909196
2026-02-14 03:12:00+00	3	2.365802997011966
2026-02-14 03:14:00+00	3	1.71428500403377
2026-02-14 03:15:00+00	3	1.844019993656608
2026-02-14 03:17:00+00	3	2.1718010199544997
2026-02-14 03:19:00+00	3	1.7796813458233156
2026-02-14 03:21:00+00	3	2.0058474163851776
2026-02-14 03:23:00+00	3	2.574945536725908
2026-02-14 03:25:00+00	3	2.459608508576093
2026-02-14 03:27:00+00	3	1.9989906894585727
2026-02-14 03:29:00+00	3	2.3066013119679734
2026-02-14 03:30:00+00	3	1.8666826188976557
2026-02-14 03:32:00+00	3	2.119058786697513
2026-02-14 03:34:00+00	3	1.8450986570635393
2026-02-14 03:36:00+00	3	2.365589489419378
2026-02-14 03:38:00+00	3	2.2712216375306036
2026-02-14 03:40:00+00	3	2.6928164938061645
2026-02-14 03:42:00+00	3	2.5704884931654797
2026-02-14 03:44:00+00	3	2.263453784250127
2026-02-14 03:45:00+00	3	2.555757633499657
2026-02-14 03:47:00+00	3	2.0339282540189174
2026-02-14 03:49:00+00	3	1.9960699922937482
2026-02-14 03:51:00+00	3	2.323545393554503
2026-02-14 03:53:00+00	3	2.448253504926455
2026-02-14 03:55:00+00	3	2.463327493035871
2026-02-14 03:57:00+00	3	2.303182267374315
2026-02-14 03:59:00+00	3	2.257661537092868
2026-02-14 03:00:00+00	4	10.262427523509189
2026-02-14 03:02:00+00	4	10.729849417453341
2026-02-14 03:04:00+00	4	10.730202754728998
2026-02-14 03:06:00+00	4	12.977289933187924
2026-02-14 03:08:00+00	4	10.054137097686132
2026-02-14 03:10:00+00	4	11.638330676608183
2026-02-14 03:12:00+00	4	13.496777048957759
2026-02-14 03:14:00+00	4	11.537416554497424
2026-02-14 03:15:00+00	4	10.8227235892153
2026-02-14 03:17:00+00	4	10.166093850252734
2026-02-14 03:19:00+00	4	9.790513635558012
2026-02-14 03:21:00+00	4	9.51680216369472
2026-02-14 03:23:00+00	4	10.704325180343234
2026-02-14 03:25:00+00	4	10.869314380968682
2026-02-14 03:27:00+00	4	13.404247137781995
2026-02-14 03:29:00+00	4	12.298490729717438
2026-02-14 03:30:00+00	4	12.08906539846834
2026-02-14 03:32:00+00	4	14.809311722899
2026-02-14 03:34:00+00	4	13.525663115077878
2026-02-14 03:36:00+00	4	10.417805978043958
2026-02-14 03:38:00+00	4	10.956070342112108
2026-02-14 03:40:00+00	4	13.283724087813818
2026-02-14 03:42:00+00	4	13.846577222633691
2026-02-14 03:44:00+00	4	12.406902860395823
2026-02-14 03:45:00+00	4	11.6982853700873
2026-02-14 03:47:00+00	4	15.450551604590077
2026-02-14 03:49:00+00	4	15.1599533530797
2026-02-14 03:51:00+00	4	13.299735834717417
2026-02-14 03:53:00+00	4	12.746347096665753
2026-02-14 03:55:00+00	4	15.53614411061136
2026-02-14 03:57:00+00	4	13.107239570248753
2026-02-14 03:59:00+00	4	12.900692125902898
2026-02-14 03:00:00+00	5	0
2026-02-14 03:02:00+00	5	0
2026-02-14 03:04:00+00	5	0
2026-02-14 03:06:00+00	5	0
2026-02-14 03:08:00+00	5	0
2026-02-14 03:10:00+00	5	0
2026-02-14 03:12:00+00	5	0
2026-02-14 03:14:00+00	5	0
2026-02-14 03:15:00+00	5	0
2026-02-14 03:17:00+00	5	0
2026-02-14 03:19:00+00	5	0
2026-02-14 03:21:00+00	5	0
2026-02-14 03:23:00+00	5	0
2026-02-14 03:25:00+00	5	0
2026-02-14 03:27:00+00	5	0
2026-02-14 03:29:00+00	5	0
2026-02-14 03:30:00+00	5	0
2026-02-14 03:32:00+00	5	0
2026-02-14 03:34:00+00	5	0
2026-02-14 03:36:00+00	5	0
2026-02-14 03:38:00+00	5	0
2026-02-14 03:40:00+00	5	0
2026-02-14 03:42:00+00	5	0
2026-02-14 03:44:00+00	5	0
2026-02-14 03:45:00+00	5	0
2026-02-14 03:47:00+00	5	0
2026-02-14 03:49:00+00	5	0
2026-02-14 03:51:00+00	5	0
2026-02-14 03:53:00+00	5	0
2026-02-14 03:55:00+00	5	0
2026-02-14 03:57:00+00	5	0
2026-02-14 03:59:00+00	5	0
\.


--
-- Data for Name: _hyper_2_9_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_2_9_chunk ("time", meter_id, active_power_kw) FROM stdin;
2026-02-14 04:00:00+00	1	13.208263837977361
2026-02-14 04:02:00+00	1	15.088404438349148
2026-02-14 04:04:00+00	1	13.464201004852086
2026-02-14 04:06:00+00	1	16.307815394984075
2026-02-14 04:08:00+00	1	12.093462230046407
2026-02-14 04:10:00+00	1	17.01461962338912
2026-02-14 04:12:00+00	1	15.370628518063159
2026-02-14 04:14:00+00	1	15.658690459417251
2026-02-14 04:15:00+00	1	18.08386181459106
2026-02-14 04:17:00+00	1	15.713563585338806
2026-02-14 04:19:00+00	1	16.445241906520653
2026-02-14 04:21:00+00	1	15.060999112651984
2026-02-14 04:23:00+00	1	13.878947679373578
2026-02-14 04:25:00+00	1	15.692357421209294
2026-02-14 04:27:00+00	1	17.231800689026553
2026-02-14 04:29:00+00	1	14.569879945916734
2026-02-14 04:30:00+00	1	15.884132703324003
2026-02-14 04:32:00+00	1	17.847311888000963
2026-02-14 04:34:00+00	1	14.553640426098974
2026-02-14 04:36:00+00	1	15.839570807673736
2026-02-14 04:38:00+00	1	17.63737470389978
2026-02-14 04:40:00+00	1	12.641964168368803
2026-02-14 04:42:00+00	1	15.464022440305538
2026-02-14 04:44:00+00	1	12.873757442489387
2026-02-14 04:45:00+00	1	19.898549840754892
2026-02-14 04:47:00+00	1	14.084177575955328
2026-02-14 04:49:00+00	1	18.34615699899064
2026-02-14 04:51:00+00	1	18.443386742972667
2026-02-14 04:53:00+00	1	16.695237656131912
2026-02-14 04:55:00+00	1	16.5007845173707
2026-02-14 04:57:00+00	1	18.027360947166223
2026-02-14 04:59:00+00	1	14.232774732476337
2026-02-14 04:00:00+00	2	37.88283941178243
2026-02-14 04:02:00+00	2	39.84077561405535
2026-02-14 04:04:00+00	2	38.15535459141475
2026-02-14 04:06:00+00	2	28.387610920540947
2026-02-14 04:08:00+00	2	34.828356326828654
2026-02-14 04:10:00+00	2	35.22112571504699
2026-02-14 04:12:00+00	2	39.25052362412154
2026-02-14 04:14:00+00	2	30.603309188992917
2026-02-14 04:15:00+00	2	38.987620499387866
2026-02-14 04:17:00+00	2	33.85926923548953
2026-02-14 04:19:00+00	2	41.57045730647408
2026-02-14 04:21:00+00	2	42.15893738037117
2026-02-14 04:23:00+00	2	32.094764920412835
2026-02-14 04:25:00+00	2	33.68390712319827
2026-02-14 04:27:00+00	2	41.53226968107614
2026-02-14 04:29:00+00	2	39.00572678815007
2026-02-14 04:30:00+00	2	38.548580987557074
2026-02-14 04:32:00+00	2	35.43547491590001
2026-02-14 04:34:00+00	2	33.18534931052034
2026-02-14 04:36:00+00	2	40.99287360761153
2026-02-14 04:38:00+00	2	35.526797571517925
2026-02-14 04:40:00+00	2	46.17279899337732
2026-02-14 04:42:00+00	2	43.829138775208925
2026-02-14 04:44:00+00	2	33.301791532179244
2026-02-14 04:45:00+00	2	30.230909468518725
2026-02-14 04:47:00+00	2	31.882465925638023
2026-02-14 04:49:00+00	2	33.13726727209718
2026-02-14 04:51:00+00	2	38.24588797185476
2026-02-14 04:53:00+00	2	39.32216943014101
2026-02-14 04:55:00+00	2	40.1591268530504
2026-02-14 04:57:00+00	2	40.58501800021197
2026-02-14 04:59:00+00	2	36.97272662986376
2026-02-14 04:00:00+00	3	2.5670726944109346
2026-02-14 04:02:00+00	3	1.9480270017506514
2026-02-14 04:04:00+00	3	2.2274904667774202
2026-02-14 04:06:00+00	3	2.3309431360080346
2026-02-14 04:08:00+00	3	2.4742127884757803
2026-02-14 04:10:00+00	3	2.6029496319006493
2026-02-14 04:12:00+00	3	2.216245535995146
2026-02-14 04:14:00+00	3	2.058968148692332
2026-02-14 04:15:00+00	3	2.1828437582282754
2026-02-14 04:17:00+00	3	2.6276592482686
2026-02-14 04:19:00+00	3	2.345914021984475
2026-02-14 04:21:00+00	3	1.871361807623242
2026-02-14 04:23:00+00	3	2.1208717401523303
2026-02-14 04:25:00+00	3	1.8796826396118744
2026-02-14 04:27:00+00	3	1.8716056419536056
2026-02-14 04:29:00+00	3	1.8943307927275226
2026-02-14 04:30:00+00	3	1.6041168114349778
2026-02-14 04:32:00+00	3	2.2251011863545647
2026-02-14 04:34:00+00	3	1.9764394712853308
2026-02-14 04:36:00+00	3	2.075241416980758
2026-02-14 04:38:00+00	3	1.925939555200449
2026-02-14 04:40:00+00	3	1.6235269818398688
2026-02-14 04:42:00+00	3	1.9924556882053845
2026-02-14 04:44:00+00	3	2.016674378067664
2026-02-14 04:45:00+00	3	2.2707297615411504
2026-02-14 04:47:00+00	3	1.6398995315140148
2026-02-14 04:49:00+00	3	2.2264502218131415
2026-02-14 04:51:00+00	3	2.069106412712485
2026-02-14 04:53:00+00	3	1.7444721081291836
2026-02-14 04:55:00+00	3	2.1640428819968505
2026-02-14 04:57:00+00	3	2.350713806292004
2026-02-14 04:59:00+00	3	2.092039527154193
2026-02-14 04:00:00+00	4	13.790937187614288
2026-02-14 04:02:00+00	4	12.562609129603048
2026-02-14 04:04:00+00	4	10.825030240848296
2026-02-14 04:06:00+00	4	11.683180045227195
2026-02-14 04:08:00+00	4	11.87556205494083
2026-02-14 04:10:00+00	4	12.35150700832458
2026-02-14 04:12:00+00	4	13.34084841939597
2026-02-14 04:14:00+00	4	10.329353395879352
2026-02-14 04:15:00+00	4	11.72924369260104
2026-02-14 04:17:00+00	4	11.876665681118071
2026-02-14 04:19:00+00	4	12.497511043593747
2026-02-14 04:21:00+00	4	12.685241751072079
2026-02-14 04:23:00+00	4	11.114838214814315
2026-02-14 04:25:00+00	4	12.856518287135815
2026-02-14 04:27:00+00	4	11.124717289415209
2026-02-14 04:29:00+00	4	14.318999703143962
2026-02-14 04:30:00+00	4	10.621930025426849
2026-02-14 04:32:00+00	4	10.061334581894387
2026-02-14 04:34:00+00	4	13.131094609969105
2026-02-14 04:36:00+00	4	10.802839179389355
2026-02-14 04:38:00+00	4	14.426938762987222
2026-02-14 04:40:00+00	4	10.047208686460973
2026-02-14 04:42:00+00	4	11.002328593284231
2026-02-14 04:44:00+00	4	11.834194136538716
2026-02-14 04:45:00+00	4	10.182637213428002
2026-02-14 04:47:00+00	4	14.101197863312763
2026-02-14 04:49:00+00	4	13.54380625908084
2026-02-14 04:51:00+00	4	10.662236884477002
2026-02-14 04:53:00+00	4	11.932134408289551
2026-02-14 04:55:00+00	4	14.746054406433396
2026-02-14 04:57:00+00	4	10.752301400619299
2026-02-14 04:59:00+00	4	13.665846505185266
2026-02-14 04:00:00+00	5	0
2026-02-14 04:02:00+00	5	0
2026-02-14 04:04:00+00	5	0
2026-02-14 04:06:00+00	5	0
2026-02-14 04:08:00+00	5	0
2026-02-14 04:10:00+00	5	0
2026-02-14 04:12:00+00	5	0
2026-02-14 04:14:00+00	5	0
2026-02-14 04:15:00+00	5	0
2026-02-14 04:17:00+00	5	0
2026-02-14 04:19:00+00	5	0
2026-02-14 04:21:00+00	5	0
2026-02-14 04:23:00+00	5	0
2026-02-14 04:25:00+00	5	0
2026-02-14 04:27:00+00	5	0
2026-02-14 04:29:00+00	5	0
2026-02-14 04:30:00+00	5	0
2026-02-14 04:32:00+00	5	0
2026-02-14 04:34:00+00	5	0
2026-02-14 04:36:00+00	5	0
2026-02-14 04:38:00+00	5	0
2026-02-14 04:40:00+00	5	0
2026-02-14 04:42:00+00	5	0
2026-02-14 04:44:00+00	5	0
2026-02-14 04:45:00+00	5	0
2026-02-14 04:47:00+00	5	0
2026-02-14 04:49:00+00	5	0
2026-02-14 04:51:00+00	5	0
2026-02-14 04:53:00+00	5	0
2026-02-14 04:55:00+00	5	0
2026-02-14 04:57:00+00	5	0
2026-02-14 04:59:00+00	5	0
\.


--
-- Data for Name: _hyper_5_35_chunk; Type: TABLE DATA; Schema: _timescaledb_internal; Owner: energy
--

COPY _timescaledb_internal._hyper_5_35_chunk ("time", source_type, source_id, event_type, severity, message, duration_sec) FROM stdin;
2026-02-14 22:35:57.132609+00	SYSTEM	\N	SYSTEM_STARTUP	INFO	Energy Monitor started with 6 active meters.	\N
2026-02-15 19:28:06.084633+00	SYSTEM	\N	SYSTEM_STARTUP	INFO	System Energy Monitor uruchomiony z 6 aktywnymi licznikami.	\N
2026-02-16 15:04:37.766736+00	SYSTEM	\N	SYSTEM_STARTUP	INFO	System Energy Monitor uruchomiony z 6 aktywnymi licznikami.	\N
2026-02-16 17:52:12.205237+00	SYSTEM	\N	SYSTEM_STARTUP	INFO	System Energy Monitor uruchomiony z 6 aktywnymi licznikami.	\N
2026-02-16 19:09:38.369027+00	SYSTEM	\N	SYSTEM_STARTUP	INFO	System Energy Monitor uruchomiony z 6 aktywnymi licznikami.	\N
2026-02-16 19:11:10.695371+00	SYSTEM	\N	SYSTEM_STARTUP	INFO	System Energy Monitor uruchomiony z 6 aktywnymi licznikami.	\N
2026-02-14 22:45:03.281863+00	METER	6	COMM_LOST	CRITICAL	Utrata komunikacji z licznikiem testowyLicznik during archive cycle.	\N
2026-02-14 22:45:06.022007+00	METER	3	COMM_LOST	CRITICAL	Utrata komunikacji z licznikiem OFFICE-MAIN during archive cycle.	\N
2026-02-14 22:45:06.023119+00	METER	5	COMM_LOST	CRITICAL	Utrata komunikacji z licznikiem EV-CHARGERS during archive cycle.	\N
2026-02-14 22:45:06.022546+00	METER	1	COMM_LOST	CRITICAL	Utrata komunikacji z licznikiem PROD-LINE-B during archive cycle.	\N
2026-02-14 22:45:06.02267+00	METER	2	COMM_LOST	CRITICAL	Utrata komunikacji z licznikiem SERVER-ROOM during archive cycle.	\N
2026-02-14 22:45:06.023338+00	METER	4	COMM_LOST	CRITICAL	Utrata komunikacji z licznikiem OUTDOOR-LIGHTS during archive cycle.	\N
\.


--
-- Data for Name: app_settings; Type: TABLE DATA; Schema: public; Owner: energy
--

COPY public.app_settings (key, value, updated_at) FROM stdin;
energy_price_kwh	0.85	2026-02-14 20:14:49.457832+00
currency	PLN	2026-02-14 20:14:49.460722+00
\.


--
-- Data for Name: measurements; Type: TABLE DATA; Schema: public; Owner: energy
--

COPY public.measurements ("time", meter_id, active_energy_import_kwh, reactive_energy_ind_kvarh, reactive_energy_cap_kvarh, avg_power_15min_kw, max_power_15min_kw) FROM stdin;
\.


--
-- Data for Name: meter_group_members; Type: TABLE DATA; Schema: public; Owner: energy
--

COPY public.meter_group_members (group_id, meter_id) FROM stdin;
1	3
1	1
\.


--
-- Data for Name: meter_groups; Type: TABLE DATA; Schema: public; Owner: energy
--

COPY public.meter_groups (id, name, created_at) FROM stdin;
1	HALA 1	2026-02-14 21:05:50.506556+00
\.


--
-- Data for Name: meters_config; Type: TABLE DATA; Schema: public; Owner: energy
--

COPY public.meters_config (id, ip_address, name, location, contracted_power_kw, modbus_unit_id, modbus_port, is_active, created_at, updated_at, last_seen, last_error) FROM stdin;
6	172.18.0.6	testowyLicznik		111.00	1	5020	t	2026-02-14 22:06:00.154412+00	2026-02-14 22:06:00.154412+00	2026-02-14 22:08:18.092785+00	Błąd połączenia / Timeout Modbus
3	10.0.0.4	OFFICE-MAIN	Biuro	40.00	1	502	t	2026-02-14 21:00:33.428716+00	2026-02-14 21:00:33.428716+00	\N	Błąd połączenia / Timeout Modbus
1	10.0.0.2	PROD-LINE-B	Hala B	200.00	1	502	t	2026-02-14 21:00:32.26231+00	2026-02-14 21:00:32.26231+00	2026-02-14 22:10:27.555739+00	Błąd połączenia / Timeout Modbus
2	10.0.0.3	SERVER-ROOM	IT Main	50.00	1	502	t	2026-02-14 21:00:33.143686+00	2026-02-14 21:00:33.143686+00	\N	Błąd połączenia / Timeout Modbus
5	10.0.0.6	EV-CHARGERS	Parking	100.00	1	502	t	2026-02-14 21:00:33.876203+00	2026-02-14 21:00:33.876203+00	\N	Błąd połączenia / Timeout Modbus
4	10.0.0.5	OUTDOOR-LIGHTS	Parking	15.00	1	502	t	2026-02-14 21:00:33.65237+00	2026-02-14 21:00:33.65237+00	\N	Błąd połączenia / Timeout Modbus
\.


--
-- Data for Name: power_guard_alerts; Type: TABLE DATA; Schema: public; Owner: energy
--

COPY public.power_guard_alerts (id, "time", meter_id, meter_name, current_power_kw, forecast_energy_kwh, contracted_limit_kw, time_remaining_seconds, alert_type, notified_email, notified_telegram, acknowledged, acknowledged_at, acknowledged_by) FROM stdin;
\.


--
-- Data for Name: power_readings; Type: TABLE DATA; Schema: public; Owner: energy
--

COPY public.power_readings ("time", meter_id, active_power_kw) FROM stdin;
\.


--
-- Data for Name: system_events; Type: TABLE DATA; Schema: public; Owner: energy
--

COPY public.system_events ("time", source_type, source_id, event_type, severity, message, duration_sec) FROM stdin;
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: energy
--

COPY public.users (id, username, hashed_password, full_name, role, is_active, created_at, last_login) FROM stdin;
1	admin	$2b$12$qJUZLpHw.I4RN4YKbNcwauhbp.hqRJQbL1EG18bQyRrK8J2kBBq7O	Administrator	admin	t	2026-02-14 20:14:49.493946+00	2026-02-14 20:58:31.137789+00
\.


--
-- Name: bgw_job_id_seq; Type: SEQUENCE SET; Schema: _timescaledb_catalog; Owner: energy
--

SELECT pg_catalog.setval('_timescaledb_catalog.bgw_job_id_seq', 1002, true);


--
-- Name: chunk_column_stats_id_seq; Type: SEQUENCE SET; Schema: _timescaledb_catalog; Owner: energy
--

SELECT pg_catalog.setval('_timescaledb_catalog.chunk_column_stats_id_seq', 1, false);


--
-- Name: chunk_constraint_name; Type: SEQUENCE SET; Schema: _timescaledb_catalog; Owner: energy
--

SELECT pg_catalog.setval('_timescaledb_catalog.chunk_constraint_name', 61, true);


--
-- Name: chunk_id_seq; Type: SEQUENCE SET; Schema: _timescaledb_catalog; Owner: energy
--

SELECT pg_catalog.setval('_timescaledb_catalog.chunk_id_seq', 35, true);


--
-- Name: continuous_agg_migrate_plan_step_step_id_seq; Type: SEQUENCE SET; Schema: _timescaledb_catalog; Owner: energy
--

SELECT pg_catalog.setval('_timescaledb_catalog.continuous_agg_migrate_plan_step_step_id_seq', 1, false);


--
-- Name: dimension_id_seq; Type: SEQUENCE SET; Schema: _timescaledb_catalog; Owner: energy
--

SELECT pg_catalog.setval('_timescaledb_catalog.dimension_id_seq', 5, true);


--
-- Name: dimension_slice_id_seq; Type: SEQUENCE SET; Schema: _timescaledb_catalog; Owner: energy
--

SELECT pg_catalog.setval('_timescaledb_catalog.dimension_slice_id_seq', 35, true);


--
-- Name: hypertable_id_seq; Type: SEQUENCE SET; Schema: _timescaledb_catalog; Owner: energy
--

SELECT pg_catalog.setval('_timescaledb_catalog.hypertable_id_seq', 5, true);


--
-- Name: meter_groups_id_seq; Type: SEQUENCE SET; Schema: public; Owner: energy
--

SELECT pg_catalog.setval('public.meter_groups_id_seq', 1, true);


--
-- Name: meters_config_id_seq; Type: SEQUENCE SET; Schema: public; Owner: energy
--

SELECT pg_catalog.setval('public.meters_config_id_seq', 6, true);


--
-- Name: power_guard_alerts_id_seq; Type: SEQUENCE SET; Schema: public; Owner: energy
--

SELECT pg_catalog.setval('public.power_guard_alerts_id_seq', 1, false);


--
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: energy
--

SELECT pg_catalog.setval('public.users_id_seq', 1, true);


--
-- Name: _hyper_2_10_chunk 10_20_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_10_chunk
    ADD CONSTRAINT "10_20_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_11_chunk 11_22_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_11_chunk
    ADD CONSTRAINT "11_22_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_12_chunk 12_24_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_12_chunk
    ADD CONSTRAINT "12_24_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_13_chunk 13_26_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_13_chunk
    ADD CONSTRAINT "13_26_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_14_chunk 14_28_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_14_chunk
    ADD CONSTRAINT "14_28_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_15_chunk 15_30_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_15_chunk
    ADD CONSTRAINT "15_30_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_16_chunk 16_32_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_16_chunk
    ADD CONSTRAINT "16_32_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_17_chunk 17_34_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_17_chunk
    ADD CONSTRAINT "17_34_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_18_chunk 18_36_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_18_chunk
    ADD CONSTRAINT "18_36_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_19_chunk 19_38_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_19_chunk
    ADD CONSTRAINT "19_38_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_1_1_chunk 1_2_measurements_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_1_1_chunk
    ADD CONSTRAINT "1_2_measurements_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_20_chunk 20_40_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_20_chunk
    ADD CONSTRAINT "20_40_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_21_chunk 21_42_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_21_chunk
    ADD CONSTRAINT "21_42_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_22_chunk 22_44_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_22_chunk
    ADD CONSTRAINT "22_44_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_23_chunk 23_46_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_23_chunk
    ADD CONSTRAINT "23_46_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_24_chunk 24_48_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_24_chunk
    ADD CONSTRAINT "24_48_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_25_chunk 25_50_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_25_chunk
    ADD CONSTRAINT "25_50_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_26_chunk 26_52_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_26_chunk
    ADD CONSTRAINT "26_52_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_27_chunk 27_54_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_27_chunk
    ADD CONSTRAINT "27_54_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_2_chunk 2_4_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_2_chunk
    ADD CONSTRAINT "2_4_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_3_chunk 3_6_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_3_chunk
    ADD CONSTRAINT "3_6_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_4_chunk 4_8_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_4_chunk
    ADD CONSTRAINT "4_8_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_5_chunk 5_10_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_5_chunk
    ADD CONSTRAINT "5_10_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_6_chunk 6_12_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_6_chunk
    ADD CONSTRAINT "6_12_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_7_chunk 7_14_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_7_chunk
    ADD CONSTRAINT "7_14_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_8_chunk 8_16_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_8_chunk
    ADD CONSTRAINT "8_16_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: _hyper_2_9_chunk 9_18_power_readings_pkey; Type: CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_9_chunk
    ADD CONSTRAINT "9_18_power_readings_pkey" PRIMARY KEY ("time", meter_id);


--
-- Name: app_settings app_settings_pkey; Type: CONSTRAINT; Schema: public; Owner: energy
--

ALTER TABLE ONLY public.app_settings
    ADD CONSTRAINT app_settings_pkey PRIMARY KEY (key);


--
-- Name: measurements measurements_pkey; Type: CONSTRAINT; Schema: public; Owner: energy
--

ALTER TABLE ONLY public.measurements
    ADD CONSTRAINT measurements_pkey PRIMARY KEY ("time", meter_id);


--
-- Name: meter_group_members meter_group_members_pkey; Type: CONSTRAINT; Schema: public; Owner: energy
--

ALTER TABLE ONLY public.meter_group_members
    ADD CONSTRAINT meter_group_members_pkey PRIMARY KEY (group_id, meter_id);


--
-- Name: meter_groups meter_groups_name_key; Type: CONSTRAINT; Schema: public; Owner: energy
--

ALTER TABLE ONLY public.meter_groups
    ADD CONSTRAINT meter_groups_name_key UNIQUE (name);


--
-- Name: meter_groups meter_groups_pkey; Type: CONSTRAINT; Schema: public; Owner: energy
--

ALTER TABLE ONLY public.meter_groups
    ADD CONSTRAINT meter_groups_pkey PRIMARY KEY (id);


--
-- Name: meters_config meters_config_ip_address_key; Type: CONSTRAINT; Schema: public; Owner: energy
--

ALTER TABLE ONLY public.meters_config
    ADD CONSTRAINT meters_config_ip_address_key UNIQUE (ip_address);


--
-- Name: meters_config meters_config_pkey; Type: CONSTRAINT; Schema: public; Owner: energy
--

ALTER TABLE ONLY public.meters_config
    ADD CONSTRAINT meters_config_pkey PRIMARY KEY (id);


--
-- Name: power_guard_alerts power_guard_alerts_pkey; Type: CONSTRAINT; Schema: public; Owner: energy
--

ALTER TABLE ONLY public.power_guard_alerts
    ADD CONSTRAINT power_guard_alerts_pkey PRIMARY KEY (id);


--
-- Name: power_readings power_readings_pkey; Type: CONSTRAINT; Schema: public; Owner: energy
--

ALTER TABLE ONLY public.power_readings
    ADD CONSTRAINT power_readings_pkey PRIMARY KEY ("time", meter_id);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: energy
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: users users_username_key; Type: CONSTRAINT; Schema: public; Owner: energy
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_username_key UNIQUE (username);


--
-- Name: _hyper_1_1_chunk_idx_measurements_meter; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_1_1_chunk_idx_measurements_meter ON _timescaledb_internal._hyper_1_1_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_1_1_chunk_measurements_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_1_1_chunk_measurements_time_idx ON _timescaledb_internal._hyper_1_1_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_10_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_10_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_10_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_10_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_10_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_10_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_11_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_11_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_11_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_11_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_11_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_11_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_12_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_12_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_12_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_12_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_12_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_12_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_13_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_13_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_13_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_13_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_13_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_13_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_14_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_14_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_14_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_14_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_14_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_14_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_15_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_15_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_15_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_15_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_15_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_15_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_16_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_16_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_16_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_16_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_16_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_16_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_17_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_17_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_17_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_17_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_17_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_17_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_18_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_18_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_18_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_18_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_18_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_18_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_19_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_19_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_19_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_19_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_19_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_19_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_20_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_20_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_20_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_20_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_20_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_20_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_21_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_21_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_21_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_21_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_21_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_21_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_22_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_22_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_22_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_22_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_22_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_22_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_23_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_23_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_23_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_23_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_23_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_23_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_24_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_24_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_24_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_24_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_24_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_24_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_25_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_25_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_25_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_25_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_25_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_25_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_26_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_26_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_26_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_26_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_26_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_26_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_27_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_27_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_27_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_27_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_27_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_27_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_2_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_2_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_2_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_2_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_2_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_2_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_3_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_3_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_3_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_3_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_3_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_3_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_4_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_4_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_4_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_4_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_4_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_4_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_5_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_5_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_5_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_5_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_5_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_5_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_6_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_6_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_6_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_6_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_6_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_6_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_7_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_7_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_7_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_7_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_7_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_7_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_8_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_8_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_8_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_8_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_8_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_8_chunk USING btree ("time" DESC);


--
-- Name: _hyper_2_9_chunk_idx_power_readings_meter_recent; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_9_chunk_idx_power_readings_meter_recent ON _timescaledb_internal._hyper_2_9_chunk USING btree (meter_id, "time" DESC);


--
-- Name: _hyper_2_9_chunk_power_readings_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_2_9_chunk_power_readings_time_idx ON _timescaledb_internal._hyper_2_9_chunk USING btree ("time" DESC);


--
-- Name: _hyper_5_35_chunk_system_events_time_idx; Type: INDEX; Schema: _timescaledb_internal; Owner: energy
--

CREATE INDEX _hyper_5_35_chunk_system_events_time_idx ON _timescaledb_internal._hyper_5_35_chunk USING btree ("time" DESC);


--
-- Name: idx_alerts_unack; Type: INDEX; Schema: public; Owner: energy
--

CREATE INDEX idx_alerts_unack ON public.power_guard_alerts USING btree (acknowledged, "time" DESC) WHERE (acknowledged = false);


--
-- Name: idx_events_time; Type: INDEX; Schema: public; Owner: energy
--

CREATE INDEX idx_events_time ON public.system_events USING btree ("time" DESC);


--
-- Name: idx_measurements_meter; Type: INDEX; Schema: public; Owner: energy
--

CREATE INDEX idx_measurements_meter ON public.measurements USING btree (meter_id, "time" DESC);


--
-- Name: idx_meters_active; Type: INDEX; Schema: public; Owner: energy
--

CREATE INDEX idx_meters_active ON public.meters_config USING btree (is_active) WHERE (is_active = true);


--
-- Name: idx_power_readings_meter_recent; Type: INDEX; Schema: public; Owner: energy
--

CREATE INDEX idx_power_readings_meter_recent ON public.power_readings USING btree (meter_id, "time" DESC);


--
-- Name: measurements_time_idx; Type: INDEX; Schema: public; Owner: energy
--

CREATE INDEX measurements_time_idx ON public.measurements USING btree ("time" DESC);


--
-- Name: power_readings_time_idx; Type: INDEX; Schema: public; Owner: energy
--

CREATE INDEX power_readings_time_idx ON public.power_readings USING btree ("time" DESC);


--
-- Name: system_events_time_idx; Type: INDEX; Schema: public; Owner: energy
--

CREATE INDEX system_events_time_idx ON public.system_events USING btree ("time" DESC);


--
-- Name: _hyper_2_10_chunk 10_19_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_10_chunk
    ADD CONSTRAINT "10_19_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_11_chunk 11_21_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_11_chunk
    ADD CONSTRAINT "11_21_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_12_chunk 12_23_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_12_chunk
    ADD CONSTRAINT "12_23_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_13_chunk 13_25_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_13_chunk
    ADD CONSTRAINT "13_25_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_14_chunk 14_27_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_14_chunk
    ADD CONSTRAINT "14_27_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_15_chunk 15_29_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_15_chunk
    ADD CONSTRAINT "15_29_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_16_chunk 16_31_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_16_chunk
    ADD CONSTRAINT "16_31_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_17_chunk 17_33_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_17_chunk
    ADD CONSTRAINT "17_33_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_18_chunk 18_35_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_18_chunk
    ADD CONSTRAINT "18_35_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_19_chunk 19_37_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_19_chunk
    ADD CONSTRAINT "19_37_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_1_1_chunk 1_1_measurements_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_1_1_chunk
    ADD CONSTRAINT "1_1_measurements_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_20_chunk 20_39_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_20_chunk
    ADD CONSTRAINT "20_39_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_21_chunk 21_41_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_21_chunk
    ADD CONSTRAINT "21_41_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_22_chunk 22_43_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_22_chunk
    ADD CONSTRAINT "22_43_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_23_chunk 23_45_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_23_chunk
    ADD CONSTRAINT "23_45_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_24_chunk 24_47_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_24_chunk
    ADD CONSTRAINT "24_47_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_25_chunk 25_49_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_25_chunk
    ADD CONSTRAINT "25_49_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_26_chunk 26_51_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_26_chunk
    ADD CONSTRAINT "26_51_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_27_chunk 27_53_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_27_chunk
    ADD CONSTRAINT "27_53_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_2_chunk 2_3_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_2_chunk
    ADD CONSTRAINT "2_3_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_3_chunk 3_5_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_3_chunk
    ADD CONSTRAINT "3_5_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_4_chunk 4_7_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_4_chunk
    ADD CONSTRAINT "4_7_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_5_chunk 5_9_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_5_chunk
    ADD CONSTRAINT "5_9_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_6_chunk 6_11_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_6_chunk
    ADD CONSTRAINT "6_11_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_7_chunk 7_13_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_7_chunk
    ADD CONSTRAINT "7_13_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_8_chunk 8_15_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_8_chunk
    ADD CONSTRAINT "8_15_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: _hyper_2_9_chunk 9_17_power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: _timescaledb_internal; Owner: energy
--

ALTER TABLE ONLY _timescaledb_internal._hyper_2_9_chunk
    ADD CONSTRAINT "9_17_power_readings_meter_id_fkey" FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: measurements measurements_meter_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: energy
--

ALTER TABLE ONLY public.measurements
    ADD CONSTRAINT measurements_meter_id_fkey FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: meter_group_members meter_group_members_group_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: energy
--

ALTER TABLE ONLY public.meter_group_members
    ADD CONSTRAINT meter_group_members_group_id_fkey FOREIGN KEY (group_id) REFERENCES public.meter_groups(id) ON DELETE CASCADE;


--
-- Name: meter_group_members meter_group_members_meter_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: energy
--

ALTER TABLE ONLY public.meter_group_members
    ADD CONSTRAINT meter_group_members_meter_id_fkey FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- Name: power_guard_alerts power_guard_alerts_meter_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: energy
--

ALTER TABLE ONLY public.power_guard_alerts
    ADD CONSTRAINT power_guard_alerts_meter_id_fkey FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE SET NULL;


--
-- Name: power_readings power_readings_meter_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: energy
--

ALTER TABLE ONLY public.power_readings
    ADD CONSTRAINT power_readings_meter_id_fkey FOREIGN KEY (meter_id) REFERENCES public.meters_config(id) ON DELETE CASCADE;


--
-- PostgreSQL database dump complete
--

\unrestrict xREnbKITkMGBMnbTtjvpIydAXYr3bJaBDoOHNk2PUbByuDWP0CYGJI79smtQTA1

