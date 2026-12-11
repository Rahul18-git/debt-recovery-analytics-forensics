import os
import sqlite3
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(BASE_DIR, "debt_recovery_analytics.db")

def run_etl():
    print("Starting Golden Dataset ETL Pipeline...")
    conn = sqlite3.connect(DB_PATH)
    
    # Load raw files
    files = [f for f in os.listdir(DATA_DIR) if f.endswith('.csv') and f != 'data_dictionary.csv']
    raw_dfs = {}
    for f in files:
        name = f.replace('.csv', '')
        df = pd.read_csv(os.path.join(DATA_DIR, f))
        raw_dfs[name] = df
        df.to_sql(f"stg_{name}", conn, if_exists='replace', index=False)
        print(f"Staged stg_{name}: {len(df)} rows")

    # 1. CLEAN PAYMENTS (Deduplicate payment_reference, convert timezone to Asia/Kolkata)
    p = raw_dfs['payments'].copy()
    p['event_at_utc'] = pd.to_datetime(p['event_at'], utc=True)
    p['event_at_ist'] = p['event_at_utc'].dt.tz_convert('Asia/Kolkata').dt.strftime('%Y-%m-%d %H:%M:%S')
    
    # Handle null payment_reference
    p['payment_reference'] = p['payment_reference'].fillna('REF_' + p['payment_id'])
    
    # Filter valid success status
    p_success = p[p['payment_status'].isin(['SUCCESS', 'successful', 'COMPLETED'])].copy()
    p_success_sorted = p_success.sort_values('event_at_utc')
    
    # Deduplicate on payment_reference
    clean_payments = p_success_sorted.drop_duplicates(subset=['payment_reference'], keep='first').copy()
    clean_payments['is_deduplicated'] = 1
    
    # Rejected payments
    rejected_payments = p[~p['payment_id'].isin(clean_payments['payment_id'])].copy()
    rejected_payments['rejection_reason'] = np.where(
        ~rejected_payments['payment_status'].isin(['SUCCESS', 'successful', 'COMPLETED']),
        'Non-successful status (' + rejected_payments['payment_status'].astype(str) + ')',
        'Duplicate payment reference'
    )
    
    clean_payments.to_sql("clean_payments", conn, if_exists='replace', index=False)
    rejected_payments.to_sql("rejected_payments", conn, if_exists='replace', index=False)
    print(f"Clean Payments: {len(clean_payments)} rows (Rejected: {len(rejected_payments)})")

    # 2. CLEAN AGENTS (Entity Resolution on employee_code)
    ag = raw_dfs['agents'].copy()
    ag['updated_at_utc'] = pd.to_datetime(ag['updated_at'], utc=True)
    ag_sorted = ag.sort_values('updated_at_utc', ascending=False)
    
    # Keep latest record per employee_code
    clean_agents = ag_sorted.drop_duplicates(subset=['employee_code'], keep='first').copy()
    clean_agents.to_sql("clean_agents", conn, if_exists='replace', index=False)
    print(f"Clean Agents (Canonical Entities): {len(clean_agents)} rows")

    # 3. CLEAN CALLS & DISPOSITIONS
    calls = raw_dfs['calls'].copy()
    calls['event_at_utc'] = pd.to_datetime(calls['event_at'], utc=True)
    calls['event_at_ist'] = calls['event_at_utc'].dt.tz_convert('Asia/Kolkata').dt.strftime('%Y-%m-%d %H:%M:%S')
    clean_calls = calls.drop_duplicates(subset=['call_id'], keep='first').copy()
    clean_calls.to_sql("clean_calls", conn, if_exists='replace', index=False)
    print(f"Clean Calls: {len(clean_calls)} rows")

    # Clean dispositions & harmonize PTP codes
    dispos = raw_dfs['call_dispositions'].copy()
    dispos['standard_disposition_code'] = dispos['disposition_code'].replace({'PROMISE_TO_PAY': 'PTP'})
    dispos.to_sql("clean_call_dispositions", conn, if_exists='replace', index=False)

    # 4. GOLDEN PAYMENTS FACT TABLE
    golden_payments_query = """
    CREATE TABLE IF NOT EXISTS golden_payments AS
    SELECT 
        p.payment_id,
        p.account_id,
        p.borrower_id,
        p.payment_reference,
        p.amount,
        p.payment_status,
        p.payment_method,
        p.provider_id,
        p.event_at_ist AS event_at_ist,
        strftime('%Y-%m', p.event_at_ist) AS month_ist,
        strftime('%Y-%m-%d', p.event_at_ist) AS date_ist
    FROM clean_payments p;
    """
    conn.execute("DROP TABLE IF EXISTS golden_payments;")
    conn.execute(golden_payments_query)
    print("Created golden_payments fact table.")

    # 5. FACT MONTHLY RECOVERY METRICS
    metrics_query = """
    CREATE TABLE IF NOT EXISTS fact_monthly_metrics AS
    SELECT 
        raw.month_ist,
        raw.raw_successful_payments,
        raw.raw_recovery_amount,
        clean.clean_successful_payments,
        clean.clean_recovery_amount,
        (raw.raw_recovery_amount - clean.clean_recovery_amount) AS overreported_amount,
        ROUND((raw.raw_recovery_amount - clean.clean_recovery_amount) * 100.0 / raw.raw_recovery_amount, 2) AS overreported_pct,
        ROUND((clean.clean_recovery_amount - LAG(clean.clean_recovery_amount) OVER (ORDER BY raw.month_ist)) * 100.0 / LAG(clean.clean_recovery_amount) OVER (ORDER BY raw.month_ist), 2) AS actual_mom_growth_pct,
        ROUND((raw.raw_recovery_amount - LAG(raw.raw_recovery_amount) OVER (ORDER BY raw.month_ist)) * 100.0 / LAG(raw.raw_recovery_amount) OVER (ORDER BY raw.month_ist), 2) AS raw_reported_mom_growth_pct
    FROM (
        SELECT 
            strftime('%Y-%m', datetime(event_at)) AS month_ist,
            COUNT(payment_id) AS raw_successful_payments,
            SUM(amount) AS raw_recovery_amount
        FROM stg_payments
        WHERE payment_status IN ('SUCCESS', 'successful', 'COMPLETED')
        GROUP BY month_ist
    ) raw
    LEFT JOIN (
        SELECT 
            month_ist,
            COUNT(payment_id) AS clean_successful_payments,
            SUM(amount) AS clean_recovery_amount
        FROM golden_payments
        GROUP BY month_ist
    ) clean ON raw.month_ist = clean.month_ist;
    """
    conn.execute("DROP TABLE IF EXISTS fact_monthly_metrics;")
    conn.execute(metrics_query)
    print("Created fact_monthly_metrics table.")

    conn.commit()
    conn.close()
    print("ETL Pipeline completed successfully! Database saved to debt_recovery_analytics.db")

if __name__ == '__main__':
    run_etl()
