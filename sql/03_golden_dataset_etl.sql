-- CredResolve Collections Data Layer
-- 03_golden_dataset_etl.sql
-- Golden fact & dimension tables construction.

DROP TABLE IF EXISTS golden_fact_payments;
CREATE TABLE golden_fact_payments AS
SELECT 
    p.payment_id,
    p.account_id,
    p.borrower_id,
    p.payment_reference,
    p.amount,
    p.payment_status,
    p.payment_method,
    p.provider_id,
    p.event_at_ist,
    strftime('%Y-%m', p.event_at_ist) AS month_ist,
    strftime('%Y-%m-%d', p.event_at_ist) AS date_ist,
    a.loan_type,
    a.dpd,
    a.risk_segment,
    a.status AS account_status
FROM clean_payments p
LEFT JOIN stg_accounts a ON p.account_id = a.account_id;

DROP TABLE IF EXISTS golden_fact_calls;
CREATE TABLE golden_fact_calls AS
SELECT 
    c.call_id,
    c.account_id,
    c.borrower_id,
    b.employee_code,
    b.canonical_agent_id,
    c.campaign_id,
    c.direction,
    c.vendor_id,
    c.call_status,
    c.duration_sec,
    c.event_at_ist,
    strftime('%Y-%m', c.event_at_ist) AS month_ist,
    d.disposition_code,
    CASE 
        WHEN d.disposition_code IN ('PTP', 'PROMISE_TO_PAY') THEN 'PTP'
        ELSE d.disposition_code
    END AS harmonized_disposition_code
FROM clean_calls c
LEFT JOIN bridge_agent_ids b ON c.agent_id = b.raw_agent_id
LEFT JOIN stg_call_dispositions d ON c.call_id = d.call_id;

DROP TABLE IF EXISTS golden_dim_accounts;
CREATE TABLE golden_dim_accounts AS
SELECT 
    account_id,
    borrower_id,
    loan_type,
    principal_amount,
    outstanding_amount,
    dpd,
    CASE 
        WHEN dpd <= 30 THEN '0-30 DPD'
        WHEN dpd <= 60 THEN '31-60 DPD'
        WHEN dpd <= 90 THEN '61-90 DPD'
        WHEN dpd <= 180 THEN '91-180 DPD'
        ELSE '180+ DPD'
    END AS dpd_bucket,
    risk_segment,
    status,
    opened_at,
    timezone
FROM stg_accounts;
