# Production Analytics System Architecture & Data Pipeline Design

**System**: CredResolve Production Collections Analytical Layer  
**Pipeline Flow**: `Raw → Staging → Clean → Golden → Feature → Metrics → Dashboard`  

---

## 1. System Architecture & End-to-End Pipeline Diagram

```mermaid
flowchart TD
    subgraph Raw Ingestion Layer
        R1[Telephony Logs] --> S1[Staging Raw Tables]
        R2[Payment Webhooks] --> S1
        R3[WhatsApp/SMS Gateways] --> S1
        R4[CRM / Agent Sessions] --> S1
    end

    subgraph Staging & Validation
        S1 --> DQ1{Data Contract Checks}
        DQ1 -- Passed --> C1[Clean Data Layer]
        DQ1 -- Failed --> DLQ[Dead Letter Queue / Quarantine]
    end

    subgraph Cleaning & Entity Resolution
        C1 --> E1[Agent Entity Resolver]
        C1 --> E2[Payment Deduplicator]
        C1 --> E3[Timezone Normalizer (IST)]
        E1 & E2 & E3 --> G1[Golden Analytical Layer]
    end

    subgraph Feature & Metric Layer
        G1 --> F1[Feature Store / Account Aggregates]
        G1 --> M1[Fact & Metric Rollups]
    end

    subgraph Consumption & Executive Layer
        F1 & M1 --> DB1[(SQLite / Snowflake Warehouse)]
        DB1 --> D1[Executive Dashboard Web App]
        DB1 --> A1[Anomaly Detection Engine & Alerts]
```

---

## 2. Production Pipeline Layer Specification

| Layer Name | Function & Schema Contract | SLA / Refresh Rate | Primary Keys & Deduplication Rule |
| :--- | :--- | :--- | :--- |
| **Raw Staging (`stg_*`)** | Append-only raw ingestion from webhooks, S3 CSV exports, and Kafka event streams. No transformation. | Real-time / 15-min batch | `event_id`, `ingested_at` |
| **Clean Layer (`clean_*`)** | Enforces strict data contracts, type casting, status normalization, and timezone harmonization to `Asia/Kolkata`. | Hourly micro-batch | Primary keys verified; invalid rows quarantined in DLQ. |
| **Golden Layer (`golden_*`)** | Business analytical layer with entity resolution (`bridge_agent_ids`) and deduplicated payments (`payment_reference`). | Daily snapshot + hourly delta | `golden_payments`: `payment_reference` (First-touch rank = 1). |
| **Feature Layer (`fact_*`, `dim_*`)** | Aggregated feature vectors for uplift ML models, DPD cohorts, and account-level contact history. | Daily at 02:00 IST | `account_id`, `as_of_date` |
| **Metric & Dashboard Layer** | Pre-computed KPI rollups serving executive web apps, operational alerts, and monitoring dashboards. | 5-minute cache refresh | `metric_name`, `granularity_period` |

---

## 3. Data Contracts & Schema Governance

Every incoming pipeline payload must satisfy JSON schema validation prior to promotion from `Staging` to `Clean`:

```json
{
  "dataset": "payments",
  "version": "v1.2",
  "primary_key": "payment_reference",
  "fields": {
    "payment_id": {"type": "string", "required": true},
    "account_id": {"type": "string", "required": true},
    "payment_reference": {"type": "string", "required": true},
    "amount": {"type": "float", "minimum": 0.01, "required": true},
    "payment_status": {"type": "string", "enum": ["SUCCESS", "FAILED", "PENDING", "REVERSED"]},
    "event_at": {"type": "datetime_iso8601", "required": true}
  }
}
```

---

## 4. Late-Arriving Data, Backfills & Incremental Processing

1. **Watermark Windowing**: The incremental pipeline processes data using a 3-day sliding watermark window (`event_at >= CURRENT_DATE - INTERVAL 3 DAYS`). Late-arriving payment webhooks or offline field visit logs arriving within 72 hours are automatically upserted without triggering full table scans.
2. **Deterministic Idempotent Backfills**: Backfills execute using partition-level overwrite (`INSERT OVERWRITE TABLE golden_payments PARTITION (month_ist = 'YYYY-MM')`), guaranteeing that re-running pipelines produces identical downstream metrics.
3. **Automated Anomaly Alerts**: If daily deduplicated recovery diverges by >15% from the 30-day moving average, a PagerDuty alert fires to the data engineering team.
