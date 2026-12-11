-- CredResolve Collections Data Layer
-- 04_metric_calculations.sql
-- Monthly growth reconciliation & PTP kept rate metrics.

DROP TABLE IF EXISTS metric_monthly_recovery_reconciliation;
CREATE TABLE metric_monthly_recovery_reconciliation AS
WITH raw_monthly AS (
    SELECT 
        strftime('%Y-%m', datetime(event_at)) AS month_ist,
        COUNT(payment_id) AS raw_payment_count,
        SUM(amount) AS raw_recovery_amount
    FROM stg_payments
    WHERE UPPER(payment_status) IN ('SUCCESS', 'SUCCESSFUL', 'COMPLETED')
    GROUP BY month_ist
),
clean_monthly AS (
    SELECT 
        month_ist,
        COUNT(payment_id) AS clean_payment_count,
        SUM(amount) AS clean_recovery_amount
    FROM golden_fact_payments
    GROUP BY month_ist
)
SELECT 
    r.month_ist,
    r.raw_payment_count,
    r.raw_recovery_amount,
    c.clean_payment_count,
    c.clean_recovery_amount,
    (r.raw_recovery_amount - c.clean_recovery_amount) AS duplicate_overreported_amount,
    ROUND((r.raw_recovery_amount - c.clean_recovery_amount) * 100.0 / r.raw_recovery_amount, 2) AS overreporting_pct,
    ROUND((r.raw_recovery_amount - LAG(r.raw_recovery_amount) OVER (ORDER BY r.month_ist)) * 100.0 / LAG(r.raw_recovery_amount) OVER (ORDER BY r.month_ist), 2) AS raw_reported_mom_pct,
    ROUND((c.clean_recovery_amount - LAG(c.clean_recovery_amount) OVER (ORDER BY r.month_ist)) * 100.0 / LAG(c.clean_recovery_amount) OVER (ORDER BY r.month_ist), 2) AS actual_clean_mom_pct
FROM raw_monthly r
LEFT JOIN clean_monthly c ON r.month_ist = c.month_ist;

DROP TABLE IF EXISTS metric_ptp_performance;
CREATE TABLE metric_ptp_performance AS
SELECT 
    strftime('%Y-%m', datetime(event_at)) AS month_ist,
    COUNT(ptp_id) AS total_ptps_taken,
    SUM(CASE WHEN UPPER(status) IN ('KEPT', 'FULFILLED', 'SUCCESS') THEN 1 ELSE 0 END) AS kept_ptps,
    ROUND(SUM(CASE WHEN UPPER(status) IN ('KEPT', 'FULFILLED', 'SUCCESS') THEN 1 ELSE 0 END) * 100.0 / COUNT(ptp_id), 2) AS ptp_kept_rate_pct,
    SUM(promised_amount) AS total_promised_amount
FROM stg_promises_to_pay
GROUP BY month_ist;
