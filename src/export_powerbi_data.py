"""Export Power BI-ready datasets enriched with ML attrition risk predictions."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.model_training import CLEANED_DATA_PATH, FEATURE_COLUMNS
from src.prediction import classify_risk_band, load_model


PROJECT_ROOT = Path(__file__).resolve().parent.parent
POWERBI_DIR = PROJECT_ROOT / "powerbi"


def export_powerbi_datasets() -> tuple[Path, Path]:
    """Create enriched Power BI master CSV and high-risk HR recommendations summary CSV."""
    df = pd.read_csv(CLEANED_DATA_PATH)
    model = load_model()

    probs = model.predict_proba(df[FEATURE_COLUMNS])[:, 1]
    df["PredictedAttritionProbability"] = np.round(probs, 4)
    df["PredictedAttritionRiskBand"] = [classify_risk_band(float(p)) for p in probs]

    # Rule-based operational risk tier (matches MySQL vw_employee_master logic)
    conditions = [
        (df["OverTime"] == "Yes") & (df["MonthlyIncome"] < 3500) & (df["YearsAtCompany"] <= 2),
        (df["OverTime"] == "Yes") & ((df["JobSatisfaction"] <= 2) | (df["WorkLifeBalance"] == 1)),
        (df["YearsAtCompany"] <= 2) | (df["MonthlyIncome"] < 3000),
    ]
    choices = ["Critical Risk", "High Risk", "Moderate Risk"]
    df["OperationalRiskTier"] = np.select(conditions, choices, default="Low Risk")

    # Sort order keys for clean Power BI axis sorting
    df["AgeGroupSort"] = df["AgeGroup"].map(
        {"18-25": 1, "26-35": 2, "36-45": 3, "46-55": 4, "56+": 5}
    )
    df["IncomeBandSort"] = df["IncomeBand"].map(
        {"Low (<3k)": 1, "Lower-Mid (3k-5k)": 2, "Upper-Mid (5k-10k)": 3, "High (10k+)": 4}
    )
    df["TenureBandSort"] = df["TenureBand"].map(
        {"0-2 yrs": 1, "3-5 yrs": 2, "6-10 yrs": 3, "11-20 yrs": 4, "20+ yrs": 5}
    )

    POWERBI_DIR.mkdir(parents=True, exist_ok=True)
    master_path = POWERBI_DIR / "powerbi_employee_master.csv"
    df.to_csv(master_path, index=False)

    # High-risk group summary table for Page 4 (HR Recommendations)
    risk_groups = (
        df.groupby(["Department", "JobRole", "OperationalRiskTier"], as_index=False)
        .agg(
            TotalEmployees=("EmployeeNumber", "count"),
            EmployeesLeft=("AttritionFlag", "sum"),
            ActiveEmployees=("AttritionFlag", lambda s: int((s == 0).sum())),
            AvgMonthlyIncome=("MonthlyIncome", "mean"),
            AvgPredictedRiskPct=("PredictedAttritionProbability", lambda s: round(float(s.mean() * 100), 2)),
        )
    )
    risk_groups["ObservedAttritionRatePct"] = (
        risk_groups["EmployeesLeft"] / risk_groups["TotalEmployees"] * 100
    ).round(2)
    risk_groups["AvgMonthlyIncome"] = risk_groups["AvgMonthlyIncome"].round(2)

    action_map = {
        "Critical Risk": "Immediate manager check-in, overtime cap, and entry-level pay/commission review",
        "High Risk": "Rebalance workload, address job/work-life friction, and schedule stay interview",
        "Moderate Risk": "Strengthen 0-2 yr onboarding mentorship and career-path clarity",
        "Low Risk": "Standard quarterly engagement pulse and recognition",
    }
    risk_groups["RecommendedHRAction"] = risk_groups["OperationalRiskTier"].map(action_map)
    risk_groups = risk_groups.sort_values(
        ["ObservedAttritionRatePct", "TotalEmployees"], ascending=[False, False]
    ).reset_index(drop=True)

    summary_path = POWERBI_DIR / "powerbi_high_risk_summary.csv"
    risk_groups.to_csv(summary_path, index=False)

    return master_path, summary_path


if __name__ == "__main__":
    m_path, s_path = export_powerbi_datasets()
    print("Exported Power BI master CSV:", m_path)
    print("Exported Power BI high-risk summary CSV:", s_path)
