import os
import json
import sqlite3
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "debt_recovery_analytics.db")
PROJECT_DIR = BASE_DIR

class ProjectTestSuite:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.test_log = []

    def assert_true(self, condition, test_name, detail=""):
        if condition:
            self.passed += 1
            msg = f"[PASS] {test_name}"
            print(msg)
            self.test_log.append(msg)
        else:
            self.failed += 1
            msg = f"[FAIL] {test_name} - Details: {detail}"
            print(msg)
            self.test_log.append(msg)

    def test_database_and_tables(self):
        print("\n---1. TESTING DATABASE & ETL TABLE STRUCTURE ---")
        self.assert_true(os.path.exists(DB_PATH), "Database file debt_recovery_analytics.db exists")
        
        conn = sqlite3.connect(DB_PATH)
        tables = [t[0] for t in conn.execute("SELECT name FROM sqlite_master WHERE type='table';").fetchall()]
        
        required_tables = ['stg_payments', 'clean_payments', 'clean_agents', 'clean_calls', 'golden_payments', 'fact_monthly_metrics']
        for tbl in required_tables:
            self.assert_true(tbl in tables, f"Table '{tbl}' exists in SQLite database")
            
        # Test zero duplicate payment references in golden_payments
        dup_count =conn.execute("SELECT COUNT(*) - COUNT(DISTINCT payment_reference) FROM golden_payments;").fetchone()[0]
        self.assert_true(dup_count == 0, "Golden payments table has 0 duplicate payment references", f"Found {dup_count} duplicates")
        
        # Test non-null amounts and valid dates
        null_amt =conn.execute("SELECT COUNT(*) FROM golden_payments WHERE amount IS NULL OR amount <= 0;").fetchone()[0]
        self.assert_true(null_amt ==0, "Golden payments table has 0 NULL or non-positive amounts", f"Found {null_amt} invalid amounts")
        
        conn.close()

    def test_sql_scripts_exist(self):
        print("\n--- 2. TESTING SQL REPOSITORY SCRIPTS ---")
        sql_files = ['01_data_cleaning.sql', '02_entity_resolution.sql', '03_golden_dataset_etl.sql', '04_metric_calculations.sql', '05_analytical_queries.sql']
        for sf in sql_files:
            path = os.path.join(PROJECT_DIR, 'sql', sf)
            self.assert_true(os.path.exists(path), f"SQL script '{sf}' exists")
            if os.path.exists(path):
                content = open(path, 'r', encoding='utf-8').read()
                self.assert_true(len(content) > 100, f"SQL script '{sf}' is non-empty ({len(content)} bytes)")

    def test_documentation_files(self):
        print("\n--- 3. TESTING DOCUMENTATION & MEMO FILES ---")
        docs = [
            ('docs/data_quality_report.md', 'Data Quality Report'),
            ('docs/executive_memo.md', 'Executive Memo'),
            ('docs/architecture_diagram.md', 'Architecture Diagram'),
            ('README.md', 'Root README')
        ]
        for rel_path, name in docs:
            path = os.path.join(PROJECT_DIR, rel_path)
            self.assert_true(os.path.exists(path), f"Document '{name}' ({rel_path}) exists")
            if os.path.exists(path):
                size = os.path.getsize(path)
                self.assert_true(size > 500, f"Document '{name}' content size is sufficient ({size} bytes)")

    def test_notebook_validity(self):
        print("\n--- 4. TESTING JUPYTER ANALYSIS NOTEBOOK ---")
        nb_path = os.path.join(PROJECT_DIR, 'notebooks', 'analysis_notebook.ipynb')
        self.assert_true(os.path.exists(nb_path), "Notebook analysis_notebook.ipynb exists")
        if os.path.exists(nb_path):
            try:
                with open(nb_path, 'r', encoding='utf-8') as f:
                    nb = json.load(f)
                self.assert_true('cells' in nb and len(nb['cells']) > 0, f"Notebook JSON is valid and contains {len(nb.get('cells', []))} cells")
            except Exception as e:
                self.assert_true(False, "Notebook JSON parsing failed", str(e))

    def test_dashboard_files(self):
        print("\n--- 5. TESTING EXECUTIVE DASHBOARD WEB APP ---")
        dash_files = ['index.html', 'styles.css', 'app.js']
        for df in dash_files:
            path = os.path.join(PROJECT_DIR, 'dashboard', df)
            self.assert_true(os.path.exists(path), f"Dashboard file '{df}' exists")
        
        # Test index.html HTML tags
        html_path = os.path.join(PROJECT_DIR, 'dashboard', 'index.html')
        if os.path.exists(html_path):
            html = open(html_path, 'r', encoding='utf-8').read()
            self.assert_true('recoveryTrendChart' in html, "index.html contains recoveryTrendChart canvas element")
            self.assert_true('investmentRoiChart' in html, "index.html contains investmentRoiChart canvas element")
            self.assert_true('Better Borrower Targeting' in html, "index.html contains recommended investment option")

    def run_all(self):
        print("==========================================================")
        print("   CREDRESOLVE PROJECT FULL QA & AUTOMATED TEST SUITE   ")
        print("==========================================================")
        self.test_database_and_tables()
        self.test_sql_scripts_exist()
        self.test_documentation_files()
        self.test_notebook_validity()
        self.test_dashboard_files()
        
        print("\n==========================================================")
        print(f"TEST SUMMARY: TOTAL = {self.passed + self.failed} | PASSED = {self.passed} | FAILED = {self.failed}")
        print("==========================================================")
        return self.failed == 0

if __name__ == '__main__':
    tester = ProjectTestSuite()
    success = tester.run_all()
    exit(0 if success else 1)
