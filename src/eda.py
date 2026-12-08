"""Exploratory Data Analysis (EDA) charts, summary tables, and statistical tests."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import seaborn as sns
from scipy import stats


PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEANED_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "employee_attrition_cleaned.csv"
FIGURES_DIR = PROJECT_ROOT / "reports" / "figures"
EDA_SUMMARY_PATH = PROJECT_ROOT / "reports" / "eda_summary.json"

ATTRITION_PALETTE = {"No": "#2E86AB", "Yes": "#E74C3C"}


def load_cleaned_data(filepath: Path | str = CLEANED_DATA_PATH) -> pd.DataFrame:
    """Load the cleaned employee attrition dataset."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(
            f"Cleaned dataset not found at {path}. Run src/data_cleaning.py first."
        )
    return pd.read_csv(path)


def compute_group_attrition(
    df: pd.DataFrame, group_col: str, order: list[str] | None = None
) -> pd.DataFrame:
    """Compute headcount, leavers, stayers, and attrition rate (%) for a category."""
    summary = (
        df.groupby(group_col, observed=False)
        .agg(
            total_employees=("AttritionFlag", "count"),
            attrition_yes=("AttritionFlag", "sum"),
        )
        .reset_index()
    )
    summary["attrition_no"] = summary["total_employees"] - summary["attrition_yes"]
    summary["attrition_rate_pct"] = (
        summary["attrition_yes"] / summary["total_employees"] * 100
    ).round(2)
    if order is not None:
        cat_type = pd.CategoricalDtype(categories=order, ordered=True)
        summary[group_col] = summary[group_col].astype(cat_type)
        summary = summary.sort_values(group_col).reset_index(drop=True)
        summary[group_col] = summary[group_col].astype(str)
    else:
        summary = summary.sort_values("attrition_rate_pct", ascending=False).reset_index(
            drop=True
        )
    return summary


def compute_stayed_vs_left_comparison(df: pd.DataFrame) -> pd.DataFrame:
    """Compare key numeric metrics between employees who stayed vs. left with Mann-Whitney tests."""
    metrics = [
        "Age",
        "MonthlyIncome",
        "TotalWorkingYears",
        "YearsAtCompany",
        "YearsInCurrentRole",
        "YearsWithCurrManager",
        "YearsSinceLastPromotion",
        "DistanceFromHome",
        "PercentSalaryHike",
        "JobSatisfaction",
        "EnvironmentSatisfaction",
        "WorkLifeBalance",
        "StockOptionLevel",
        "TrainingTimesLastYear",
    ]
    stayed = df[df["Attrition"] == "No"]
    left = df[df["Attrition"] == "Yes"]

    rows: list[dict[str, Any]] = []
    for col in metrics:
        u_stat, p_val = stats.mannwhitneyu(
            left[col], stayed[col], alternative="two-sided"
        )
        rows.append(
            {
                "metric": col,
                "stayed_mean": round(float(stayed[col].mean()), 2),
                "left_mean": round(float(left[col].mean()), 2),
                "stayed_median": round(float(stayed[col].median()), 2),
                "left_median": round(float(left[col].median()), 2),
                "mann_whitney_u": round(float(u_stat), 1),
                "p_value": round(float(p_val), 6),
            }
        )
    return pd.DataFrame(rows).sort_values("p_value").reset_index(drop=True)


def compute_categorical_chi_square(df: pd.DataFrame) -> pd.DataFrame:
    """Run Chi-square tests of independence between categorical drivers and Attrition."""
    cat_cols = [
        "OverTime",
        "JobRole",
        "Department",
        "MaritalStatus",
        "BusinessTravel",
        "AgeGroup",
        "IncomeBand",
        "TenureBand",
        "JobSatisfactionLabel",
        "WorkLifeBalanceLabel",
        "EnvironmentSatisfactionLabel",
        "Gender",
        "EducationField",
    ]
    rows: list[dict[str, Any]] = []
    for col in cat_cols:
        ct = pd.crosstab(df[col], df["Attrition"])
        chi2, p_val, dof, _ = stats.chi2_contingency(ct)
        n = ct.to_numpy().sum()
        min_dim = min(ct.shape) - 1
        cramers_v = float(np.sqrt(chi2 / (n * min_dim))) if min_dim > 0 else 0.0
        rows.append(
            {
                "feature": col,
                "chi2": round(float(chi2), 2),
                "dof": int(dof),
                "p_value": round(float(p_val), 6),
                "cramers_v": round(cramers_v, 4),
            }
        )
    return pd.DataFrame(rows).sort_values("cramers_v", ascending=False).reset_index(drop=True)


def _save_fig(fig: plt.Figure, out_path: Path) -> None:
    """Save figure tightly and close to free memory."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def _plot_rate_bar(
    summary: pd.DataFrame,
    group_col: str,
    title: str,
    xlabel: str,
    out_path: Path,
    horizontal: bool = False,
    overall_rate: float = 16.12,
) -> None:
    """Render a clean attrition-rate bar chart with headcount annotations."""
    fig, ax = plt.subplots(figsize=(9, 5) if not horizontal else (10, 5.8))
    colors = [
        "#C0392B" if r >= overall_rate * 1.25 else "#2E86AB" if r < overall_rate else "#E67E22"
        for r in summary["attrition_rate_pct"]
    ]

    if horizontal:
        bars = ax.barh(summary[group_col], summary["attrition_rate_pct"], color=colors, edgecolor="none")
        ax.invert_yaxis()
        ax.axvline(overall_rate, color="#34495E", linestyle="--", linewidth=1.2, label=f"Company Avg ({overall_rate:.2f}%)")
        for bar, row in zip(bars, summary.itertuples()):
            ax.text(
                bar.get_width() + 0.6,
                bar.get_y() + bar.get_height() / 2,
                f"{row.attrition_rate_pct:.1f}% ({row.attrition_yes}/{row.total_employees})",
                va="center",
                fontsize=9,
                fontweight="bold",
                bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", pad=1.2),
            )
        ax.set_xlabel("Attrition Rate (%)")
        ax.set_ylabel(xlabel)
        ax.set_xlim(0, max(summary["attrition_rate_pct"]) * 1.28)
        ax.legend(loc="lower right", frameon=True)
    else:
        bars = ax.bar(summary[group_col], summary["attrition_rate_pct"], color=colors, edgecolor="none", width=0.58)
        ax.axhline(overall_rate, color="#34495E", linestyle="--", linewidth=1.2, label=f"Company Avg ({overall_rate:.2f}%)")
        for bar, row in zip(bars, summary.itertuples()):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 0.6,
                f"{row.attrition_rate_pct:.1f}%\n({row.attrition_yes}/{row.total_employees})",
                ha="center",
                va="bottom",
                fontsize=9,
                fontweight="bold",
                bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", pad=1.2),
            )
        ax.set_ylabel("Attrition Rate (%)")
        ax.set_xlabel(xlabel)
        ax.set_ylim(0, max(summary["attrition_rate_pct"]) * 1.25)
        ax.legend(loc="upper right", frameon=True)

    ax.set_title(title, fontsize=13, fontweight="bold", pad=12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    _save_fig(fig, out_path)


def generate_static_charts(df: pd.DataFrame, figures_dir: Path = FIGURES_DIR) -> list[Path]:
    """Generate and save all static EDA charts to reports/figures/."""
    sns.set_theme(style="whitegrid", context="notebook")
    overall_rate = float(df["AttritionFlag"].mean() * 100)
    generated: list[Path] = []

    # 1. Overall attrition distribution
    counts = df["Attrition"].value_counts().reindex(["No", "Yes"])
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.5))
    bars = axes[0].bar(counts.index, counts.values, color=[ATTRITION_PALETTE["No"], ATTRITION_PALETTE["Yes"]], width=0.5)
    for bar, val in zip(bars, counts.values):
        pct = val / len(df) * 100
        axes[0].text(bar.get_x() + bar.get_width() / 2, val + 20, f"{val:,}\n({pct:.2f}%)", ha="center", fontweight="bold")
    axes[0].set_title("Employee Count by Attrition", fontweight="bold")
    axes[0].set_ylabel("Number of Employees")
    axes[0].set_ylim(0, max(counts.values) * 1.18)
    axes[0].spines["top"].set_visible(False)
    axes[0].spines["right"].set_visible(False)

    axes[1].pie(
        counts.values,
        labels=[f"Stayed ({counts['No']})", f"Left ({counts['Yes']})"],
        autopct="%1.2f%%",
        startangle=140,
        colors=[ATTRITION_PALETTE["No"], ATTRITION_PALETTE["Yes"]],
        wedgeprops={"width": 0.45, "edgecolor": "white"},
        textprops={"fontsize": 10, "fontweight": "bold"},
    )
    axes[1].set_title("Overall Attrition Share", fontweight="bold")
    fig.suptitle("Overall Employee Attrition Distribution (N = 1,470)", fontsize=13, fontweight="bold", y=1.02)
    p1 = figures_dir / "01_overall_attrition.png"
    _save_fig(fig, p1)
    generated.append(p1)

    # 2. Attrition by Department
    p2 = figures_dir / "02_attrition_by_department.png"
    _plot_rate_bar(
        compute_group_attrition(df, "Department"),
        "Department",
        "Attrition Rate by Department",
        "Department",
        p2,
        overall_rate=overall_rate,
    )
    generated.append(p2)

    # 3. Attrition by Age Group
    p3 = figures_dir / "03_attrition_by_age_group.png"
    _plot_rate_bar(
        compute_group_attrition(df, "AgeGroup", order=["18-25", "26-35", "36-45", "46-55", "56+"]),
        "AgeGroup",
        "Attrition Rate by Age Group",
        "Age Group (Years)",
        p3,
        overall_rate=overall_rate,
    )
    generated.append(p3)

    # 4. Attrition by Gender
    p4 = figures_dir / "04_attrition_by_gender.png"
    _plot_rate_bar(
        compute_group_attrition(df, "Gender"),
        "Gender",
        "Attrition Rate by Gender",
        "Gender",
        p4,
        overall_rate=overall_rate,
    )
    generated.append(p4)

    # 5. Attrition by Job Role
    p5 = figures_dir / "05_attrition_by_job_role.png"
    _plot_rate_bar(
        compute_group_attrition(df, "JobRole"),
        "JobRole",
        "Attrition Rate by Job Role",
        "Job Role",
        p5,
        horizontal=True,
        overall_rate=overall_rate,
    )
    generated.append(p5)

    # 6. Attrition by Monthly Income (Distribution + Income Band)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    sns.boxplot(
        data=df,
        x="Attrition",
        y="MonthlyIncome",
        hue="Attrition",
        order=["No", "Yes"],
        palette=ATTRITION_PALETTE,
        legend=False,
        ax=axes[0],
    )
    axes[0].set_title("Monthly Income Distribution by Attrition", fontweight="bold")
    axes[0].set_xlabel("Attrition")
    axes[0].set_ylabel("Monthly Income ($)")

    inc_summary = compute_group_attrition(
        df, "IncomeBand", order=["Low (<3k)", "Lower-Mid (3k-5k)", "Upper-Mid (5k-10k)", "High (10k+)"]
    )
    inc_colors = [
        "#C0392B" if r >= overall_rate * 1.25 else "#2E86AB" if r < overall_rate else "#E67E22"
        for r in inc_summary["attrition_rate_pct"]
    ]
    bars = axes[1].bar(inc_summary["IncomeBand"], inc_summary["attrition_rate_pct"], color=inc_colors, width=0.55)
    axes[1].axhline(overall_rate, color="#34495E", linestyle="--", linewidth=1.2, label=f"Avg ({overall_rate:.2f}%)")
    for bar, row in zip(bars, inc_summary.itertuples()):
        axes[1].text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.6,
            f"{row.attrition_rate_pct:.1f}%\n({row.attrition_yes}/{row.total_employees})",
            ha="center",
            fontsize=9,
            fontweight="bold",
            bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", pad=1.2),
        )
    axes[1].set_title("Attrition Rate by Monthly Income Band", fontweight="bold")
    axes[1].set_ylabel("Attrition Rate (%)")
    axes[1].set_ylim(0, max(inc_summary["attrition_rate_pct"]) * 1.25)
    axes[1].tick_params(axis="x", rotation=12)
    axes[1].legend()
    for ax in axes:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    p6 = figures_dir / "06_attrition_by_monthly_income.png"
    _save_fig(fig, p6)
    generated.append(p6)

    # 7. Attrition by OverTime
    p7 = figures_dir / "07_attrition_by_overtime.png"
    _plot_rate_bar(
        compute_group_attrition(df, "OverTime", order=["No", "Yes"]),
        "OverTime",
        "Attrition Rate by Overtime Status",
        "Overtime Worked",
        p7,
        overall_rate=overall_rate,
    )
    generated.append(p7)

    # 8. Attrition by Years at Company (Distribution + Tenure Band)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    sns.kdeplot(data=df, x="YearsAtCompany", hue="Attrition", palette=ATTRITION_PALETTE, fill=True, common_norm=False, ax=axes[0])
    axes[0].set_title("Years at Company Density: Stayed vs. Left", fontweight="bold")
    axes[0].set_xlabel("Years at Company")

    ten_summary = compute_group_attrition(
        df, "TenureBand", order=["0-2 yrs", "3-5 yrs", "6-10 yrs", "11-20 yrs", "20+ yrs"]
    )
    ten_colors = [
        "#C0392B" if r >= overall_rate * 1.25 else "#2E86AB" if r < overall_rate else "#E67E22"
        for r in ten_summary["attrition_rate_pct"]
    ]
    bars = axes[1].bar(ten_summary["TenureBand"], ten_summary["attrition_rate_pct"], color=ten_colors, width=0.55)
    axes[1].axhline(overall_rate, color="#34495E", linestyle="--", linewidth=1.2, label=f"Avg ({overall_rate:.2f}%)")
    for bar, row in zip(bars, ten_summary.itertuples()):
        axes[1].text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.6,
            f"{row.attrition_rate_pct:.1f}%\n({row.attrition_yes}/{row.total_employees})",
            ha="center",
            fontsize=9,
            fontweight="bold",
            bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", pad=1.2),
        )
    axes[1].set_title("Attrition Rate by Company Tenure Band", fontweight="bold")
    axes[1].set_ylabel("Attrition Rate (%)")
    axes[1].set_ylim(0, max(ten_summary["attrition_rate_pct"]) * 1.25)
    axes[1].legend()
    for ax in axes:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    p8 = figures_dir / "08_attrition_by_years_at_company.png"
    _save_fig(fig, p8)
    generated.append(p8)

    # 9. Attrition by Job Satisfaction
    p9 = figures_dir / "09_attrition_by_job_satisfaction.png"
    _plot_rate_bar(
        compute_group_attrition(df, "JobSatisfactionLabel", order=["Low", "Medium", "High", "Very High"]),
        "JobSatisfactionLabel",
        "Attrition Rate by Job Satisfaction Level",
        "Job Satisfaction",
        p9,
        overall_rate=overall_rate,
    )
    generated.append(p9)

    # 10. Attrition by Work-Life Balance
    p10 = figures_dir / "10_attrition_by_work_life_balance.png"
    _plot_rate_bar(
        compute_group_attrition(df, "WorkLifeBalanceLabel", order=["Bad", "Good", "Better", "Best"]),
        "WorkLifeBalanceLabel",
        "Attrition Rate by Work-Life Balance Rating",
        "Work-Life Balance",
        p10,
        overall_rate=overall_rate,
    )
    generated.append(p10)

    # 11. Correlation Heatmap
    corr_cols = [
        "AttritionFlag",
        "OverTimeFlag",
        "Age",
        "MonthlyIncome",
        "JobLevel",
        "TotalWorkingYears",
        "YearsAtCompany",
        "YearsInCurrentRole",
        "YearsWithCurrManager",
        "DistanceFromHome",
        "StockOptionLevel",
        "JobSatisfaction",
        "EnvironmentSatisfaction",
        "WorkLifeBalance",
        "JobInvolvement",
        "PercentSalaryHike",
    ]
    corr_matrix = df[corr_cols].corr()
    fig, ax = plt.subplots(figsize=(12, 9.5))
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
    sns.heatmap(
        corr_matrix,
        mask=mask,
        annot=True,
        fmt=".2f",
        cmap="RdBu_r",
        center=0,
        vmin=-1,
        vmax=1,
        linewidths=0.5,
        annot_kws={"size": 8},
        ax=ax,
    )
    ax.set_title("Correlation Matrix of Key HR & Attrition Features", fontsize=13, fontweight="bold", pad=12)
    p11 = figures_dir / "11_correlation_heatmap.png"
    _save_fig(fig, p11)
    generated.append(p11)

    # 12. Stayed vs Left Multi-Metric Comparison
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.8))
    compare_cols = [
        ("Age", "Age (Years)"),
        ("TotalWorkingYears", "Total Working Years"),
        ("DistanceFromHome", "Distance From Home (Miles)"),
    ]
    for ax, (col, label) in zip(axes, compare_cols):
        sns.boxplot(
            data=df,
            x="Attrition",
            y=col,
            hue="Attrition",
            order=["No", "Yes"],
            palette=ATTRITION_PALETTE,
            legend=False,
            ax=ax,
        )
        ax.set_title(label, fontweight="bold")
        ax.set_xlabel("Attrition")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    fig.suptitle("Profile Comparison: Employees Who Stayed vs. Left", fontsize=13, fontweight="bold", y=1.02)
    p12 = figures_dir / "12_stayed_vs_left_comparison.png"
    _save_fig(fig, p12)
    generated.append(p12)

    return generated


def build_plotly_department_sunburst(df: pd.DataFrame) -> go.Figure:
    """Create an interactive Plotly sunburst chart for Department -> JobRole -> Attrition."""
    grouped = (
        df.groupby(["Department", "JobRole", "Attrition"], as_index=False)
        .agg(EmployeeCount=("EmployeeNumber", "count"))
    )
    fig = px.sunburst(
        grouped,
        path=["Department", "JobRole", "Attrition"],
        values="EmployeeCount",
        color="Attrition",
        color_discrete_map={"No": "#2E86AB", "Yes": "#E74C3C", "(?)": "#95A5A6"},
        title="Interactive Workforce Breakdown: Department > Job Role > Attrition",
    )
    fig.update_layout(margin=dict(t=50, l=10, r=10, b=10))
    return fig


def build_plotly_income_age_scatter(df: pd.DataFrame) -> go.Figure:
    """Create an interactive Plotly scatter of Age vs MonthlyIncome colored by Attrition."""
    fig = px.scatter(
        df,
        x="Age",
        y="MonthlyIncome",
        color="Attrition",
        color_discrete_map=ATTRITION_PALETTE,
        hover_data=["Department", "JobRole", "OverTime", "YearsAtCompany", "JobSatisfactionLabel"],
        opacity=0.72,
        title="Age vs. Monthly Income by Attrition Status",
    )
    fig.update_layout(margin=dict(t=50, l=20, r=20, b=20))
    return fig


def run_eda_pipeline() -> dict[str, Any]:
    """Run all EDA tables, statistical tests, and charts, saving summary JSON."""
    df = load_cleaned_data()
    charts = generate_static_charts(df)

    # Save interactive Plotly HTML figures for portfolio exploration
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    build_plotly_department_sunburst(df).write_html(
        FIGURES_DIR / "13_interactive_department_role_sunburst.html"
    )
    build_plotly_income_age_scatter(df).write_html(
        FIGURES_DIR / "14_interactive_age_income_scatter.html"
    )

    stayed_vs_left = compute_stayed_vs_left_comparison(df)
    chi_sq = compute_categorical_chi_square(df)

    corr_with_attrition = (
        df.select_dtypes(include="number")
        .corr()["AttritionFlag"]
        .drop("AttritionFlag")
        .sort_values()
    )

    summary = {
        "total_employees": int(len(df)),
        "attrition_yes": int(df["AttritionFlag"].sum()),
        "attrition_no": int((df["AttritionFlag"] == 0).sum()),
        "attrition_rate_pct": round(float(df["AttritionFlag"].mean() * 100), 2),
        "by_department": compute_group_attrition(df, "Department").to_dict(orient="records"),
        "by_age_group": compute_group_attrition(
            df, "AgeGroup", ["18-25", "26-35", "36-45", "46-55", "56+"]
        ).to_dict(orient="records"),
        "by_gender": compute_group_attrition(df, "Gender").to_dict(orient="records"),
        "by_job_role": compute_group_attrition(df, "JobRole").to_dict(orient="records"),
        "by_income_band": compute_group_attrition(
            df, "IncomeBand", ["Low (<3k)", "Lower-Mid (3k-5k)", "Upper-Mid (5k-10k)", "High (10k+)"]
        ).to_dict(orient="records"),
        "by_overtime": compute_group_attrition(df, "OverTime", ["No", "Yes"]).to_dict(orient="records"),
        "by_tenure_band": compute_group_attrition(
            df, "TenureBand", ["0-2 yrs", "3-5 yrs", "6-10 yrs", "11-20 yrs", "20+ yrs"]
        ).to_dict(orient="records"),
        "by_job_satisfaction": compute_group_attrition(
            df, "JobSatisfactionLabel", ["Low", "Medium", "High", "Very High"]
        ).to_dict(orient="records"),
        "by_work_life_balance": compute_group_attrition(
            df, "WorkLifeBalanceLabel", ["Bad", "Good", "Better", "Best"]
        ).to_dict(orient="records"),
        "by_marital_status": compute_group_attrition(df, "MaritalStatus").to_dict(orient="records"),
        "by_business_travel": compute_group_attrition(df, "BusinessTravel").to_dict(orient="records"),
        "by_stock_option_level": compute_group_attrition(df, "StockOptionLevel").to_dict(orient="records"),
        "by_environment_satisfaction": compute_group_attrition(
            df, "EnvironmentSatisfactionLabel", ["Low", "Medium", "High", "Very High"]
        ).to_dict(orient="records"),
        "stayed_vs_left_numeric": stayed_vs_left.to_dict(orient="records"),
        "categorical_chi_square": chi_sq.to_dict(orient="records"),
        "top_negative_correlations_with_attrition": {
            k: round(float(v), 4) for k, v in corr_with_attrition.head(8).items()
        },
        "top_positive_correlations_with_attrition": {
            k: round(float(v), 4) for k, v in corr_with_attrition.tail(8).items()
        },
        "generated_charts": [str(p.relative_to(PROJECT_ROOT)) for p in charts],
    }

    EDA_SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    EDA_SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    result = run_eda_pipeline()
    print(f"Generated {len(result['generated_charts'])} static PNGs + 2 interactive Plotly HTML charts.")
    print(f"Overall attrition rate: {result['attrition_rate_pct']}% ({result['attrition_yes']}/{result['total_employees']})")
    print(f"Saved EDA summary to: {EDA_SUMMARY_PATH}")
