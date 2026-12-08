"""Model loading, input validation, and attrition risk prediction utilities."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from src.model_training import FEATURE_COLUMNS


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODEL_PATH = PROJECT_ROOT / "models" / "best_attrition_model.joblib"

NUMERIC_BOUNDS = {
    "Age": (18, 70),
    "DailyRate": (1, 5000),
    "DistanceFromHome": (0, 100),
    "Education": (1, 5),
    "EnvironmentSatisfaction": (1, 4),
    "HourlyRate": (1, 500),
    "JobInvolvement": (1, 4),
    "JobLevel": (1, 5),
    "JobSatisfaction": (1, 4),
    "MonthlyIncome": (500, 100000),
    "MonthlyRate": (500, 100000),
    "NumCompaniesWorked": (0, 30),
    "PercentSalaryHike": (0, 100),
    "PerformanceRating": (1, 4),
    "RelationshipSatisfaction": (1, 4),
    "StockOptionLevel": (0, 3),
    "TotalWorkingYears": (0, 50),
    "TrainingTimesLastYear": (0, 20),
    "WorkLifeBalance": (1, 4),
    "YearsAtCompany": (0, 50),
    "YearsInCurrentRole": (0, 50),
    "YearsSinceLastPromotion": (0, 50),
    "YearsWithCurrManager": (0, 50),
}


def load_model(model_path: Path | str = DEFAULT_MODEL_PATH):
    """Load the persisted scikit-learn attrition pipeline."""
    path = Path(model_path)
    if not path.exists():
        raise FileNotFoundError(
            f"Trained model not found at {path}. Run `python -m src.model_training` first."
        )
    return joblib.load(path)


def validate_employee_input(record: dict[str, Any]) -> dict[str, Any]:
    """Validate required fields, numeric bounds, and logical tenure constraints."""
    missing = [col for col in FEATURE_COLUMNS if col not in record or record[col] is None]
    if missing:
        raise ValueError(f"Missing required feature(s): {', '.join(missing)}")

    cleaned = dict(record)
    for col, (low, high) in NUMERIC_BOUNDS.items():
        try:
            val = float(cleaned[col])
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Field '{col}' must be numeric.") from exc
        if val < low or val > high:
            raise ValueError(f"Field '{col}' must be between {low} and {high} (got {val}).")
        cleaned[col] = int(round(val))

    if cleaned["YearsAtCompany"] > cleaned["TotalWorkingYears"]:
        raise ValueError("YearsAtCompany cannot exceed TotalWorkingYears.")
    if cleaned["YearsInCurrentRole"] > cleaned["YearsAtCompany"]:
        raise ValueError("YearsInCurrentRole cannot exceed YearsAtCompany.")
    if cleaned["YearsWithCurrManager"] > cleaned["YearsAtCompany"]:
        raise ValueError("YearsWithCurrManager cannot exceed YearsAtCompany.")
    if cleaned["YearsSinceLastPromotion"] > cleaned["YearsAtCompany"]:
        raise ValueError("YearsSinceLastPromotion cannot exceed YearsAtCompany.")

    return cleaned


def classify_risk_band(probability: float) -> str:
    """Map predicted attrition probability into an actionable HR risk tier."""
    if probability >= 0.60:
        return "High Risk"
    if probability >= 0.35:
        return "Moderate Risk"
    return "Low Risk"


def predict_single_employee(
    record: dict[str, Any], model_path: Path | str = DEFAULT_MODEL_PATH
) -> dict[str, Any]:
    """Validate one employee profile and return attrition probability and risk label."""
    validated = validate_employee_input(record)
    model = load_model(model_path)

    input_df = pd.DataFrame([{col: validated[col] for col in FEATURE_COLUMNS}])
    prob_leave = float(model.predict_proba(input_df)[0, 1])
    pred_flag = int(model.predict(input_df)[0])

    return {
        "prediction": "Yes" if pred_flag == 1 else "No",
        "prediction_flag": pred_flag,
        "attrition_probability": round(prob_leave, 4),
        "attrition_probability_pct": round(prob_leave * 100, 2),
        "risk_band": classify_risk_band(prob_leave),
    }
