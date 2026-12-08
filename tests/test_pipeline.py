"""End-to-end automated unit and integration tests for the project."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from src.data_cleaning import (
    CLEANING_SUMMARY_PATH,
    PROCESSED_DATA_PATH,
    RAW_DATA_PATH,
    clean_attrition_data,
    inspect_data_quality,
    load_raw_data,
)
from src.database import SQL_DIR, check_connection, parse_sql_statements, run_query
from src.eda import (
    compute_categorical_chi_square,
    compute_group_attrition,
    compute_stayed_vs_left_comparison,
)
from src.model_training import FEATURE_COLUMNS, MODELS_DIR
from src.prediction import predict_single_employee, validate_employee_input


SAMPLE_EMPLOYEE = {
    "Age": 26,
    "DailyRate": 800,
    "DistanceFromHome": 15,
    "Education": 3,
    "EnvironmentSatisfaction": 1,
    "HourlyRate": 60,
    "JobInvolvement": 2,
    "JobLevel": 1,
    "JobSatisfaction": 1,
    "MonthlyIncome": 2400,
    "MonthlyRate": 14000,
    "NumCompaniesWorked": 3,
    "PercentSalaryHike": 12,
    "PerformanceRating": 3,
    "RelationshipSatisfaction": 2,
    "StockOptionLevel": 0,
    "TotalWorkingYears": 3,
    "TrainingTimesLastYear": 2,
    "WorkLifeBalance": 1,
    "YearsAtCompany": 1,
    "YearsInCurrentRole": 0,
    "YearsSinceLastPromotion": 0,
    "YearsWithCurrManager": 0,
    "BusinessTravel": "Travel_Frequently",
    "Department": "Sales",
    "EducationField": "Marketing",
    "Gender": "Male",
    "JobRole": "Sales Representative",
    "MaritalStatus": "Single",
    "OverTime": "Yes",
}


class TestDataCleaning(unittest.TestCase):
    def test_raw_and_cleaned_datasets(self) -> None:
        self.assertTrue(RAW_DATA_PATH.exists(), "Raw CSV must exist locally")
        raw = load_raw_data()
        self.assertEqual(raw.shape, (1470, 35))

        quality = inspect_data_quality(raw)
        self.assertEqual(quality["missing_total"], 0)
        self.assertEqual(quality["exact_duplicate_rows"], 0)
        self.assertEqual(quality["unique_employee_numbers"], 1470)
        self.assertEqual(quality["consistency_checks"]["years_at_company_gt_total_working_years"], 0)

        cleaned = clean_attrition_data(raw)
        self.assertEqual(cleaned.shape, (1470, 44))
        for dropped in ("EmployeeCount", "Over18", "StandardHours"):
            self.assertNotIn(dropped, cleaned.columns)

        self.assertTrue(PROCESSED_DATA_PATH.exists())
        self.assertTrue(CLEANING_SUMMARY_PATH.exists())


class TestEDA(unittest.TestCase):
    def test_eda_aggregations_and_tests(self) -> None:
        df = pd.read_csv(PROCESSED_DATA_PATH)
        dept = compute_group_attrition(df, "Department")
        self.assertEqual(int(dept["total_employees"].sum()), 1470)
        self.assertEqual(int(dept["attrition_yes"].sum()), 237)

        num_comp = compute_stayed_vs_left_comparison(df)
        self.assertFalse(num_comp.empty)
        self.assertFalse(num_comp["p_value"].isna().any())

        chi = compute_categorical_chi_square(df)
        self.assertFalse(chi.empty)
        self.assertEqual(chi.iloc[0]["feature"], "OverTime")


class TestDatabaseAndSQL(unittest.TestCase):
    def test_sql_scripts_parse(self) -> None:
        expected_files = [
            "create_tables.sql",
            "data_loading.sql",
            "analysis_queries.sql",
            "views.sql",
            "stored_procedures.sql",
        ]
        for fname in expected_files:
            path = SQL_DIR / fname
            self.assertTrue(path.exists(), f"Missing SQL script: {fname}")
            stmts = parse_sql_statements(path.read_text(encoding="utf-8"))
            self.assertGreater(len(stmts), 0, f"No statements parsed in {fname}")

    def test_mysql_live_if_configured(self) -> None:
        status = check_connection()
        if not status["connected"]:
            self.skipTest(f"MySQL not configured in .env: {status['reason']}")
        df_emp = run_query("SELECT COUNT(*) AS cnt, SUM(attrition_flag) AS left_cnt FROM employees")
        self.assertEqual(int(df_emp.iloc[0]["cnt"]), 1470)
        self.assertEqual(int(df_emp.iloc[0]["left_cnt"]), 237)


class TestMachineLearningAndPrediction(unittest.TestCase):
    def test_model_artifacts_and_prediction(self) -> None:
        model_file = MODELS_DIR / "best_attrition_model.joblib"
        meta_file = MODELS_DIR / "model_metadata.json"
        comp_file = MODELS_DIR / "model_comparison.csv"
        self.assertTrue(model_file.exists())
        self.assertTrue(meta_file.exists())
        self.assertTrue(comp_file.exists())

        meta = json.loads(meta_file.read_text(encoding="utf-8"))
        self.assertEqual(len(meta["feature_columns"]), len(FEATURE_COLUMNS))

        res = predict_single_employee(SAMPLE_EMPLOYEE)
        self.assertIn(res["prediction"], ("Yes", "No"))
        self.assertGreaterEqual(res["attrition_probability"], 0.0)
        self.assertLessEqual(res["attrition_probability"], 1.0)
        self.assertIn(res["risk_band"], ("Low Risk", "Moderate Risk", "High Risk"))

    def test_prediction_validation_rejects_invalid_inputs(self) -> None:
        bad_missing = dict(SAMPLE_EMPLOYEE)
        bad_missing.pop("OverTime")
        with self.assertRaises(ValueError):
            validate_employee_input(bad_missing)

        bad_age = dict(SAMPLE_EMPLOYEE, Age=15)
        with self.assertRaises(ValueError):
            validate_employee_input(bad_age)

        bad_tenure = dict(SAMPLE_EMPLOYEE, YearsAtCompany=8, TotalWorkingYears=3)
        with self.assertRaises(ValueError):
            validate_employee_input(bad_tenure)


class TestStreamlitApp(unittest.TestCase):
    def test_streamlit_render_filter_and_predict(self) -> None:
        app_path = Path(__file__).resolve().parent.parent / "app" / "streamlit_app.py"
        at = AppTest.from_file(str(app_path), default_timeout=20).run()
        self.assertFalse(at.exception)
        self.assertEqual(len(at.metric), 5)

        # Filter Department -> Sales
        at.sidebar.multiselect[0].set_value(["Sales"]).run()
        self.assertFalse(at.exception)
        self.assertEqual(at.metric[0].value, "446")

        # Reset and submit valid prediction
        at.sidebar.multiselect[0].set_value(
            ["Human Resources", "Research & Development", "Sales"]
        ).run()
        at.button[0].click().run()
        self.assertFalse(at.exception)
        self.assertEqual(len(at.error), 0)
        self.assertEqual(len(at.metric), 8)


if __name__ == "__main__":
    unittest.main(verbosity=2)
