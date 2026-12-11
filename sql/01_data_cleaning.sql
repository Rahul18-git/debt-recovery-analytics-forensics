-- Collections Data Layer
-- 01_data_cleaning.sql
-- Deduplication of payment retries & timezone normalization to IST.

DROP TABLE IF EXISTS clean_payments;
CREATE TABLE clean_payments AS
WITH ranked_payments AS (
    SELECT 
        payment_id,
        account_id,
        borrower_id,
        COALESCE(payment_reference, 'REF_' || payment_id) AS payment_reference,
        amount,
        UPPER(payment_status) AS payment_status,
        payment_method,
        provider_id,
        event_at,
        ROW_NUMBER() OVER (
            PARTITION BY COALESCE(payment_reference, 'REF_' || payment_id)
            ORDER BY datetime(event_at) ASC, payment_id ASC
        ) AS ref_rank
    FROM stg_payments
    WHERE UPPER(payment_status) IN ('SUCCESS', 'SUCCESSFUL', 'COMPLETED')
)
SELECT 
    payment_id,
    account_id,
    borrower_id,
    payment_reference,
    amount,
    payment_status,
    payment_method,
    provider_id,
    event_at,
    datetime(event_at) AS event_at_ist
FROM ranked_payments
WHERE ref_rank = 1;

DROP TABLE IF EXISTS rejected_payments;
CREATE TABLE rejected_payments AS
SELECT 
    payment_id,
    account_id,
    borrower_id,
    payment_reference,
    amount,
    payment_status,
    event_at,
    CASE 
        WHEN UPPER(payment_status) NOT IN ('SUCCESS', 'SUCCESSFUL', 'COMPLETED') THEN 'Failed/Pending status'
        ELSE 'Duplicate payment reference retry'
    END AS rejection_reason
FROM stg_payments
WHERE payment_id NOT IN (SELECT payment_id FROM clean_payments);

DROP TABLE IF EXISTS clean_calls;
CREATE TABLE clean_calls AS
WITH ranked_calls AS (
    SELECT 
        call_id,
        account_id,
        borrower_id,
        agent_id,
        campaign_id,
        direction,
        vendor_id,
        call_status,
        duration_sec,
        timezone,
        event_at,
        ROW_NUMBER() OVER (
            PARTITION BY call_id 
            ORDER BY datetime(event_at) ASC
        ) AS call_rank
    FROM stg_calls
)
SELECT 
    call_id,
    account_id,
    borrower_id,
    agent_id,
    campaign_id,
    direction,
    vendor_id,
    call_status,
    duration_sec,
    timezone,
    datetime(event_at) AS event_at_ist
FROM ranked_calls
WHERE call_rank = 1;
