# Enterprise Debt Recovery Analytics: 12-Month Collections Performance & Capital Allocation Audit

An end-to-end data analysis project investigating debt recovery performance, data quality retries, and strategic capital allocation. This analysis identifies key trends, drivers, and actionable insights to help executive leadership improve collection efficiency and ROI.

---

## Executive Summary

* **Business Challenge:** Internal reporting claimed a +11% MoM recovery improvement, but underlying payment webhooks and collections data were un-reconciled, inconsistent, and suspected of overreporting performance.
* **Key Finding:** Forensic audit revealed 8,424 duplicate payment retries overreporting revenue by **₹64.2 Cr**, disproving the reported 11% surge and uncovering an underlying **-17.9% operational recovery decay** from Jan to Jul 2026.
* **Primary Recommendation:** Allocate ₹10 Cr capital into **Option 4: Better Borrower Targeting (Uplift ML)** to deliver **₹36.4 Cr/yr incremental recovery (35.4x ROI, 12-day break-even)**.

---

## Dataset Overview

* **Source:** Multi-System Relational Collections Database (Synthetic Challenge Seed = 42)
* **Size:** 300,000+ total rows across 17 relational tables
* **Timeframe:** January 2026 – August 2026 (12 Months Historical Data)
* **Key Variables:** `account_id`, `borrower_id`, `payment_reference`, `amount`, `payment_status`, `event_at`, `dpd`, `loan_type`, `disposition_code`, `strategy_version`

---

## Tech Stack & Tools

* **Data Cleaning & Wrangling:** Python (`pandas`, `numpy`, `sqlite3`) / Production SQL (`SQLite`, `PostgreSQL`)
* **Exploratory Analysis (EDA):** Jupyter Notebooks / Python (`matplotlib`, `seaborn`, `scipy`)
* **Visualization & Dashboards:** HTML5 / CSS3 / JavaScript (`Chart.js`) Custom Single-Screen Executive Web App
* **Version Control:** Git & GitHub

---

## Key Insights & Visualizations

### 1. Myth vs. Reality: Reported Recovery vs. Clean Deduplicated Recovery
* **Finding:** Naive historical reporting summed all raw payment success rows, artificially inflating reported revenue to ~₹18–19 Cr/mo. After deduplicating payment references and converting timestamps to IST (`Asia/Kolkata`), clean monthly recovery steadily declined from ₹17.95 Cr in Jan to ₹14.74 Cr in Jul (-17.9%).
* **Impact:** Identified ₹64.2 Cr in phantom revenue retries, preventing misplaced management confidence in decaying operations.

### 2. Causal Model of Targeting Strategy Shift (Difference-in-Differences)
* **Finding:** Evaluating the mid-year targeting strategy change (`v1` baseline vs `v2` new strategy) using Difference-in-Differences (DiD) regression revealed a **net negative treatment effect of -₹140.88 recovery per account per month**.
* **Impact:** Proved that strategy `v2` underperformed baseline targeting, highlighting that indiscriminate call volume does not increase recovery yield.

---

## Dashboard Preview

> **Interactive Dashboard:** Local Single-Screen Web App (`dashboard/index.html`)

![Dashboard Screenshot](dashboard/dashboard_preview.png)

---

## Business Recommendations

1. **Implement Machine Learning Uplift Targeting (Option 4):** Deploy propensity and uplift scoring models to segment borrowers into *Persuadables*, *Sure Things*, *Lost Causes*, and *Do Not Disturb*, maximizing contact efficiency at zero extra headcount cost.
2. **Automate Data Quality Contracts & Deduplication:** Enforce primary key JSON schema validation (`payment_reference`) and UTC-to-IST timezone harmonization in the pipeline (`Raw -> Staging -> Clean -> Golden`) to eliminate phantom payment retries.
3. **Next Steps for Data Team:** Establish real-time A/B testing infrastructure to evaluate AI voice automation against human PTP kept rates before committing full capital deployment.

---

## How to Run This Project

### 1. Prerequisites
Ensure you have Python 3.x and the required libraries installed:
```bash
pip install pandas numpy matplotlib seaborn jupyter
```

### 2. Execution

1. Clone the repository:
```bash
git clone https://github.com/BATTI-CHANDAN-SINGH/debt-recovery-analytics-forensics.git
cd debt-recovery-analytics-forensics
```

2. Run the Golden Dataset ETL pipeline:
```bash
python src/etl_pipeline.py
```

3. Run the automated QA test suite:
```bash
python src/test_project.py
```

4. Open the analysis notebook:
```bash
jupyter notebook notebooks/analysis_notebook.ipynb
```

5. Launch the Executive Dashboard:
Open `dashboard/index.html` in any web browser.
