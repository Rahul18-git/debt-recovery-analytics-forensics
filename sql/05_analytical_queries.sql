-- CredResolve Collections Data Layer
-- 05_analytical_queries.sql
-- Simpson's paradox decomposition, agent productivity, and timezone audits.

-- 1. Simpson's Paradox Check: Recovery by DPD Bucket x Month
SELECT 
    month_ist,
    SUM(CASE WHEN dpd <= 30 THEN amount ELSE 0 END) AS recovery_dpd_0_30,
    SUM(CASE WHEN dpd > 30 AND dpd <= 60 THEN amount ELSE 0 END) AS recovery_dpd_31_60,
    SUM(CASE WHEN dpd > 60 AND dpd <= 90 THEN amount ELSE 0 END) AS recovery_dpd_61_90,
    SUM(CASE WHEN dpd > 90 THEN amount ELSE 0 END) AS recovery_dpd_90_plus,
    SUM(amount) AS total_monthly_recovery
FROM golden_fact_payments
GROUP BY month_ist
ORDER BY month_ist;

-- 2. Agent Productivity Audit
SELECT 
    b.employee_code,
    da.agent_name,
    da.team,
    COUNT(DISTINCT c.call_id) AS total_calls_handled,
    ROUND(SUM(c.duration_sec) / 3600.0, 2) AS total_talk_time_hours,
    COUNT(DISTINCT CASE WHEN c.harmonized_disposition_code = 'PTP' THEN c.call_id END) AS total_ptps_secured
FROM golden_fact_calls c
JOIN bridge_agent_ids b ON c.agent_id = b.raw_agent_id
JOIN dim_agents da ON b.employee_code = da.employee_code
GROUP BY b.employee_code, da.agent_name, da.team
ORDER BY total_ptps_secured DESC
LIMIT 20;

-- 3. Timezone Misclassification Audit
SELECT 
    timezone,
    COUNT(*) AS total_calls,
    SUM(CASE WHEN CAST(strftime('%H', datetime(event_at)) AS INTEGER) NOT BETWEEN 9 AND 18 THEN 1 ELSE 0 END) AS raw_off_hours_calls,
    SUM(CASE WHEN CAST(strftime('%H', datetime(event_at, '+5 hours', '+30 minutes')) AS INTEGER) NOT BETWEEN 9 AND 18 THEN 1 ELSE 0 END) AS ist_off_hours_calls
FROM stg_calls
GROUP BY timezone;
