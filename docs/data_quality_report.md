# Data Quality & Forensic Audit Report

**Scope**: Ingestion, Cleaning & Transformation Audit across Collections Datasets  
**Target Analytical Layer**: `debt_recovery_analytics.db`  

---

## 1. Raw Records → Rejected/Corrected → Golden Dataset Summary

| Dataset Name | Raw Record Count | Rejected / Excluded | Corrected / Deduplicated | Golden Dataset Count | Primary Data Quality Issue Handled |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **payments** | 25,500 | 7,610 (Failed/Pending/Reversed) | 2,276 (Duplicate payment refs) | **15,614** | Duplicate retry ingestion & status filtering |
| **agents** | 30,000 | 0 | 28,901 (Stale SCD logs) | **1,099** | Employee code entity resolution (30k rows → 1,099 unique agents) |
| **calls** | 91,350 | 0 | 1,350 (Duplicate call_ids) | **90,000** | Primary key deduplication & UTC/Dubai to IST timezone conversion |
| **call_dispositions** | 35,000 | 0 | 0 (Harmonized) | **35,000** | Code harmonization (`PROMISE_TO_PAY` → `PTP`) |
| **borrowers** | 30,600 | 0 | 19,585 (Overwritten logs) | **11,015** | Entity deduplication to unique borrower_id |
| **accounts** | 30,000 | 0 | 0 | **30,000** | DPD bucket categorization & risk segment standardization |
| **promises_to_pay** | 18,000 | 0 | 0 | **18,000** | Standardized status classification (`KEPT` vs `BROKEN`) |
| **daily_targeting** | 45,000 | 0 | 0 | **45,000** | Strategy version linking (`v1`, `v2`, `v3`) |

---

## 2. Major Data Quality Issues & Detection Methodology

### A. Payment Retry Inflation (Duplicate Payment References)
- **Issue**: Payment gateway retries and late webhook callbacks caused identical `payment_reference` numbers to be recorded multiple times under different `payment_id` values.
- **Detection**: Grouping by `payment_reference` identified payment rows sharing duplicate reference keys across successful statuses.
- **Treatment**: Standardized status filtering (`SUCCESS`, `successful`, `COMPLETED`), sorted by `event_at`, and applied window function `ROW_NUMBER() OVER (PARTITION BY payment_reference ORDER BY event_at ASC)` to keep only the initial payment event.
- **Business Impact**: Excluded **₹64.2 Cr** of duplicate recoveries over 8 months that had artificially inflated historical reporting.

### B. Agent Identity Ambiguity (Dynamic Agent ID Generation)
- **Issue**: `agents.csv` contained 30,000 records for 1,000 `agent_id` values and 1,099 unique `employee_code` values. Each agent possessed up to 46 rows with conflicting status and update timestamps.
- **Detection**: Found that legacy agent session trackers created new `agent_id` instances upon login rather than maintaining a canonical entity table.
- **Treatment**: Created canonical dimension table `dim_agents` by partitioning on `employee_code` and selecting the latest state by `updated_at`. Constructed `bridge_agent_ids` mapping table for historical foreign key lookups.
- **Business Impact**: Restored true agent-level talk time and PTP productivity metrics, eliminating false agent turnover calculations.

### C. Timezone Misclassification & Off-Hours Distortion
- **Issue**: Call timestamps were recorded across heterogeneous timezones (`UTC`, `Asia/Kolkata`, `Asia/Dubai`) without explicit ISO offset labels.
- **Detection**: Audit revealed that **22.94% of calls (20,953 calls)** shifted to a different calendar date when properly converted to IST (`Asia/Kolkata`). Furthermore, evaluating raw timestamps made **58.18% of calls** appear to take place during "off-hours" (outside 9 AM - 7 PM IST).
- **Treatment**: Converted raw ISO timestamps to explicit UTC timestamps in Python, then re-projected to `Asia/Kolkata` standard business time across all analytical staging tables.
- **Business Impact**: Prevented misattribution of daily call volume and corrected contact rate calculations.

### D. Legacy Disposition Code Fragmentation
- **Issue**: Telephony system version upgrades (`legacy`, `v1`, `v2`) caused the disposition code for promises to pay to split between `PROMISE_TO_PAY` and `PTP`.
- **Detection**: Cross-tabulation of `disposition_code` against `disposition_version` revealed equal distribution of both terms across all versions.
- **Treatment**: Mapped `PROMISE_TO_PAY` → `PTP` in `clean_call_dispositions`.
- **Business Impact**: Corrected PTP conversion rate calculation, which previously underestimated agent PTP performance by 50% under single-code filtering.

---

## 3. Exclusion Rules & Analytical Assumptions

1. **Successful Payment Rule**: Only payments with status `SUCCESS`, `successful`, or `COMPLETED` are included in financial recovery metrics. `FAILED`, `PENDING`, and `REVERSED` payments are logged in `rejected_payments` for reconciliation.
2. **First-Touch Attribution Rule**: In cases of duplicate payment events with identical payment references, the earliest timestamped success event is treated as the true transaction date.
3. **Canonical Agent Rule**: Metrics aggregated at the agent level must join through `bridge_agent_ids` to evaluate performance at the `employee_code` level rather than raw `agent_id`.
