"""Data loading, quality inspection, and cleaning pipeline for IBM HR Attrition data."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
PROCESSED_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "employee_attrition_cleaned.csv"
CLEANING_SUMMARY_PATH = PROJECT_ROOT / "data" / "processed" / "cleaning_summary.json"

CONSTANT_COLUMNS = ("EmployeeCount", "Over18", "StandardHours")

EDUCATION_MAP = {
    1: "Below College",
    2: "College",
    3: "Bachelor",
    4: "Master",
    5: "Doctor",
}

SATISFACTION_MAP = {
    1: "Low",
    2: "Medium",
    3: "High",
    4: "Very High",
}

WORK_LIFE_MAP = {
    1: "Bad",
    2: "Good",
    3: "Better",
    4: "Best",
}

INVOLVEMENT_MAP = {
    1: "Low",
    2: "Medium",
    3: "High",
    4: "Very High",
}

PERFORMANCE_MAP = {
    1: "Low",
    2: "Good",
    3: "Excellent",
    4: "Outstanding",
}


def load_raw_data(filepath: Path | str = RAW_DATA_PATH) -> pd.DataFrame:
    """Load raw IBM HR Attrition CSV into a DataFrame."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(
            f"Raw dataset not found at {path}. Place WA_Fn-UseC_-HR-Employee-Attrition.csv in data/raw/."
        )
    return pd.read_csv(path)


def inspect_data_quality(df: pd.DataFrame) -> dict[str, Any]:
    """Run missingness, duplicate, uniqueness, consistency, and IQR outlier checks."""
    missing_counts = {col: int(cnt) for col, cnt in df.isna().sum().items() if cnt > 0}
    constant_cols = [col for col in df.columns if df[col].nunique(dropna=False) <= 1]

    consistency_checks = {
        "years_at_company_gt_total_working_years": int(
            (df["YearsAtCompany"] > df["TotalWorkingYears"]).sum()
        ),
        "years_in_role_gt_years_at_company": int(
            (df["YearsInCurrentRole"] > df["YearsAtCompany"]).sum()
        ),
        "years_with_manager_gt_years_at_company": int(
            (df["YearsWithCurrManager"] > df["YearsAtCompany"]).sum()
        ),
        "years_since_promo_gt_years_at_company": int(
            (df["YearsSinceLastPromotion"] > df["YearsAtCompany"]).sum()
        ),
        "age_under_18": int((df["Age"] < 18).sum()),
        "min_career_start_age": int((df["Age"] - df["TotalWorkingYears"]).min()),
        "negative_numeric_values": int(
            (df.select_dtypes(include="number") < 0).sum().sum()
        ),
    }

    iqr_outliers: dict[str, dict[str, float | int]] = {}
    for col in df.select_dtypes(include="number").columns:
        q1 = float(df[col].quantile(0.25))
        q3 = float(df[col].quantile(0.75))
        iqr = q3 - q1
        if iqr > 0:
            mask = (df[col] < q1 - 1.5 * iqr) | (df[col] > q3 + 1.5 * iqr)
            count = int(mask.sum())
            if count > 0:
                iqr_outliers[col] = {
                    "outlier_count": count,
                    "q1": q1,
                    "q3": q3,
                    "min": float(df[col].min()),
                    "max": float(df[col].max()),
                }

    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "missing_total": int(df.isna().sum().sum()),
        "missing_by_column": missing_counts,
        "exact_duplicate_rows": int(df.duplicated().sum()),
        "unique_employee_numbers": int(df["EmployeeNumber"].nunique()),
        "constant_columns": constant_cols,
        "consistency_checks": consistency_checks,
        "iqr_outliers": iqr_outliers,
    }


def clean_attrition_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean IBM HR dataset and add standardized analytical bands and labels."""
    cleaned = df.copy()

    # Strip whitespace from string columns safely across pandas 2.x and 3.x
    for col in cleaned.columns:
        if pd.api.types.is_string_dtype(cleaned[col]) or cleaned[col].dtype == object:
            cleaned[col] = cleaned[col].astype(str).str.strip()

    # Remove exact duplicates if any exist
    cleaned = cleaned.drop_duplicates().reset_index(drop=True)

    # Drop zero-variance constant columns (carry no analytical or predictive signal)
    cols_to_drop = [col for col in CONSTANT_COLUMNS if col in cleaned.columns]
    cleaned = cleaned.drop(columns=cols_to_drop)

    # Ensure explicit integer types for numeric columns
    int_columns = [
        "Age",
        "DailyRate",
        "DistanceFromHome",
        "Education",
        "EmployeeNumber",
        "EnvironmentSatisfaction",
        "HourlyRate",
        "JobInvolvement",
        "JobLevel",
        "JobSatisfaction",
        "MonthlyIncome",
        "MonthlyRate",
        "NumCompaniesWorked",
        "PercentSalaryHike",
        "PerformanceRating",
        "RelationshipSatisfaction",
        "StockOptionLevel",
        "TotalWorkingYears",
        "TrainingTimesLastYear",
        "WorkLifeBalance",
        "YearsAtCompany",
        "YearsInCurrentRole",
        "YearsSinceLastPromotion",
        "YearsWithCurrManager",
    ]
    for col in int_columns:
        if col in cleaned.columns:
            cleaned[col] = cleaned[col].astype(int)

    # Binary numeric flags for SQL, Power BI, and ML target/feature convenience
    cleaned["AttritionFlag"] = (cleaned["Attrition"] == "Yes").astype(int)
    cleaned["OverTimeFlag"] = (cleaned["OverTime"] == "Yes").astype(int)

    # Human-readable bands for grouped analysis & BI reporting
    cleaned["AgeGroup"] = pd.cut(
        cleaned["Age"],
        bins=[17, 25, 35, 45, 55, 100],
        labels=["18-25", "26-35", "36-45", "46-55", "56+"],
    ).astype(str)

    cleaned["IncomeBand"] = pd.cut(
        cleaned["MonthlyIncome"],
        bins=[0, 2999, 4999, 9999, np.inf],
        labels=["Low (<3k)", "Lower-Mid (3k-5k)", "Upper-Mid (5k-10k)", "High (10k+)"],
    ).astype(str)

    cleaned["TenureBand"] = pd.cut(
        cleaned["YearsAtCompany"],
        bins=[-1, 2, 5, 10, 20, 100],
        labels=["0-2 yrs", "3-5 yrs", "6-10 yrs", "11-20 yrs", "20+ yrs"],
    ).astype(str)

    # Descriptive ordinal labels for Power BI and EDA readability
    cleaned["EducationLabel"] = cleaned["Education"].map(EDUCATION_MAP)
    cleaned["JobSatisfactionLabel"] = cleaned["JobSatisfaction"].map(SATISFACTION_MAP)
    cleaned["EnvironmentSatisfactionLabel"] = cleaned["EnvironmentSatisfaction"].map(SATISFACTION_MAP)
    cleaned["RelationshipSatisfactionLabel"] = cleaned["RelationshipSatisfaction"].map(SATISFACTION_MAP)
    cleaned["WorkLifeBalanceLabel"] = cleaned["WorkLifeBalance"].map(WORK_LIFE_MAP)
    cleaned["JobInvolvementLabel"] = cleaned["JobInvolvement"].map(INVOLVEMENT_MAP)
    cleaned["PerformanceRatingLabel"] = cleaned["PerformanceRating"].map(PERFORMANCE_MAP)

    return cleaned


def run_cleaning_pipeline(
    raw_path: Path | str = RAW_DATA_PATH,
    output_path: Path | str = PROCESSED_DATA_PATH,
    summary_path: Path | str = CLEANING_SUMMARY_PATH,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Execute full cleaning workflow and persist cleaned CSV and summary JSON."""
    raw_df = load_raw_data(raw_path)
    quality_report = inspect_data_quality(raw_df)
    cleaned_df = clean_attrition_data(raw_df)

    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    cleaned_df.to_csv(out_file, index=False)

    summary = {
        "raw_shape": list(raw_df.shape),
        "cleaned_shape": list(cleaned_df.shape),
        "dropped_columns": {
            "columns": [c for c in CONSTANT_COLUMNS if c in raw_df.columns],
            "reason": "Zero-variance constant columns (EmployeeCount=1, Over18='Y', StandardHours=80).",
        },
        "retained_outliers_rationale": (
            "IQR-flagged upper values in MonthlyIncome, TotalWorkingYears, YearsAtCompany, "
            "and YearsSinceLastPromotion represent valid senior/long-tenured employees and "
            "passed all logical consistency checks; retained to preserve workforce reality."
        ),
        "added_columns": [
            "AttritionFlag",
            "OverTimeFlag",
            "AgeGroup",
            "IncomeBand",
            "TenureBand",
            "EducationLabel",
            "JobSatisfactionLabel",
            "EnvironmentSatisfactionLabel",
            "RelationshipSatisfactionLabel",
            "WorkLifeBalanceLabel",
            "JobInvolvementLabel",
            "PerformanceRatingLabel",
        ],
        "quality_report": quality_report,
        "attrition_counts": {
            str(k): int(v) for k, v in cleaned_df["Attrition"].value_counts().items()
        },
        "attrition_rate_pct": round(float(cleaned_df["AttritionFlag"].mean() * 100), 2),
    }

    sum_file = Path(summary_path)
    sum_file.parent.mkdir(parents=True, exist_ok=True)
    sum_file.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    return cleaned_df, summary


if __name__ == "__main__":
    df_clean, report = run_cleaning_pipeline()
    print(f"Cleaning complete: {report['raw_shape']} -> {report['cleaned_shape']}")
    print(f"Attrition rate: {report['attrition_rate_pct']}% ({report['attrition_counts']})")
    print(f"Saved cleaned dataset to: {PROCESSED_DATA_PATH}")
    print(f"Saved summary report to: {CLEANING_SUMMARY_PATH}")
