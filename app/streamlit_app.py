"""Interactive Streamlit dashboard for Employee Attrition Analysis & Prediction."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.eda import compute_group_attrition  # noqa: E402
from src.model_training import CLEANED_DATA_PATH, MODELS_DIR  # noqa: E402
from src.prediction import predict_single_employee  # noqa: E402


st.set_page_config(
    page_title="Employee Attrition Analytics & Prediction",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

ATTRITION_COLORS = {"No": "#2E86AB", "Yes": "#E74C3C"}


@st.cache_data
def load_dataset() -> pd.DataFrame:
    """Load the cleaned HR dataset."""
    if not CLEANED_DATA_PATH.exists():
        raise FileNotFoundError(
            f"Cleaned dataset missing at {CLEANED_DATA_PATH}. Run `python -m src.data_cleaning` first."
        )
    return pd.read_csv(CLEANED_DATA_PATH)


@st.cache_data
def load_ml_metadata() -> dict:
    """Load persisted ML model evaluation metrics and feature importances."""
    meta_path = MODELS_DIR / "model_metadata.json"
    if not meta_path.exists():
        return {}
    return json.loads(meta_path.read_text(encoding="utf-8"))


def render_kpi_row(df: pd.DataFrame) -> None:
    """Display top-level workforce attrition KPI cards."""
    total = len(df)
    left = int(df["AttritionFlag"].sum()) if total else 0
    stayed = total - left
    rate = (left / total * 100) if total else 0.0
    avg_income = float(df["MonthlyIncome"].mean()) if total else 0.0

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Employees", f"{total:,}")
    c2.metric("Employees Stayed", f"{stayed:,}")
    c3.metric("Employees Left", f"{left:,}")
    c4.metric("Attrition Rate", f"{rate:.2f}%")
    c5.metric("Avg Monthly Income", f"${avg_income:,.0f}")


def render_overview_and_eda(filtered_df: pd.DataFrame) -> None:
    """Render dataset summary and interactive attrition exploration charts."""
    st.subheader("Workforce Attrition Overview")
    if filtered_df.empty:
        st.warning("No employees match the selected sidebar filters. Broaden your filter selection.")
        return

    render_kpi_row(filtered_df)
    st.divider()

    col_left, col_right = st.columns(2)
    with col_left:
        counts = (
            filtered_df["Attrition"]
            .value_counts()
            .reindex(["No", "Yes"], fill_value=0)
            .reset_index()
        )
        counts.columns = ["Attrition", "Count"]
        fig_donut = px.pie(
            counts,
            names="Attrition",
            values="Count",
            hole=0.5,
            color="Attrition",
            color_discrete_map=ATTRITION_COLORS,
            title="Overall Attrition Split",
        )
        st.plotly_chart(fig_donut, width="stretch")

    with col_right:
        ot_df = compute_group_attrition(filtered_df, "OverTime", order=["No", "Yes"])
        fig_ot = px.bar(
            ot_df,
            x="OverTime",
            y="attrition_rate_pct",
            color="OverTime",
            color_discrete_map={"No": "#2E86AB", "Yes": "#E74C3C"},
            text="attrition_rate_pct",
            hover_data=["total_employees", "attrition_yes"],
            title="Attrition Rate by Overtime Status (%)",
            labels={"attrition_rate_pct": "Attrition Rate (%)"},
        )
        fig_ot.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig_ot.update_layout(showlegend=False, yaxis_range=[0, max(ot_df["attrition_rate_pct"].max() * 1.25, 10)])
        st.plotly_chart(fig_ot, width="stretch")

    c1, c2 = st.columns(2)
    with c1:
        age_df = compute_group_attrition(
            filtered_df, "AgeGroup", order=["18-25", "26-35", "36-45", "46-55", "56+"]
        )
        fig_age = px.bar(
            age_df,
            x="AgeGroup",
            y="attrition_rate_pct",
            text="attrition_rate_pct",
            hover_data=["total_employees", "attrition_yes"],
            title="Attrition Rate by Age Group (%)",
            labels={"attrition_rate_pct": "Attrition Rate (%)"},
            color_discrete_sequence=["#E67E22"],
        )
        fig_age.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig_age.update_layout(yaxis_range=[0, max(age_df["attrition_rate_pct"].max() * 1.25, 10)])
        st.plotly_chart(fig_age, width="stretch")

    with c2:
        inc_df = compute_group_attrition(
            filtered_df,
            "IncomeBand",
            order=["Low (<3k)", "Lower-Mid (3k-5k)", "Upper-Mid (5k-10k)", "High (10k+)"],
        )
        fig_inc = px.bar(
            inc_df,
            x="IncomeBand",
            y="attrition_rate_pct",
            text="attrition_rate_pct",
            hover_data=["total_employees", "attrition_yes"],
            title="Attrition Rate by Monthly Income Band (%)",
            labels={"attrition_rate_pct": "Attrition Rate (%)"},
            color_discrete_sequence=["#2E86AB"],
        )
        fig_inc.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig_inc.update_layout(yaxis_range=[0, max(inc_df["attrition_rate_pct"].max() * 1.25, 10)])
        st.plotly_chart(fig_inc, width="stretch")

    c3, c4 = st.columns(2)
    with c3:
        sat_df = compute_group_attrition(
            filtered_df, "JobSatisfactionLabel", order=["Low", "Medium", "High", "Very High"]
        )
        fig_sat = px.bar(
            sat_df,
            x="JobSatisfactionLabel",
            y="attrition_rate_pct",
            text="attrition_rate_pct",
            hover_data=["total_employees", "attrition_yes"],
            title="Attrition Rate by Job Satisfaction (%)",
            labels={"JobSatisfactionLabel": "Job Satisfaction", "attrition_rate_pct": "Attrition Rate (%)"},
            color_discrete_sequence=["#34495E"],
        )
        fig_sat.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig_sat.update_layout(yaxis_range=[0, max(sat_df["attrition_rate_pct"].max() * 1.25, 10)])
        st.plotly_chart(fig_sat, width="stretch")

    with c4:
        wlb_df = compute_group_attrition(
            filtered_df, "WorkLifeBalanceLabel", order=["Bad", "Good", "Better", "Best"]
        )
        fig_wlb = px.bar(
            wlb_df,
            x="WorkLifeBalanceLabel",
            y="attrition_rate_pct",
            text="attrition_rate_pct",
            hover_data=["total_employees", "attrition_yes"],
            title="Attrition Rate by Work-Life Balance (%)",
            labels={"WorkLifeBalanceLabel": "Work-Life Balance", "attrition_rate_pct": "Attrition Rate (%)"},
            color_discrete_sequence=["#C0392B"],
        )
        fig_wlb.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig_wlb.update_layout(yaxis_range=[0, max(wlb_df["attrition_rate_pct"].max() * 1.25, 10)])
        st.plotly_chart(fig_wlb, width="stretch")

    with st.expander("View Filtered Dataset Preview & Summary Statistics"):
        st.dataframe(filtered_df.head(50), width="stretch")


def render_department_analysis(filtered_df: pd.DataFrame) -> None:
    """Render department and job-role deep dive."""
    st.subheader("Department & Job Role Analysis")
    if filtered_df.empty:
        st.warning("No records available for the current filters.")
        return

    dept_df = compute_group_attrition(filtered_df, "Department")
    role_df = compute_group_attrition(filtered_df, "JobRole")

    c1, c2 = st.columns(2)
    with c1:
        fig_dept = px.bar(
            dept_df,
            x="Department",
            y="attrition_rate_pct",
            color="attrition_rate_pct",
            color_continuous_scale="RdYlBu_r",
            text="attrition_rate_pct",
            hover_data=["total_employees", "attrition_yes"],
            title="Attrition Rate by Department (%)",
            labels={"attrition_rate_pct": "Attrition Rate (%)"},
        )
        fig_dept.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
        fig_dept.update_layout(yaxis_range=[0, max(dept_df["attrition_rate_pct"].max() * 1.25, 10)])
        st.plotly_chart(fig_dept, width="stretch")

    with c2:
        fig_role = px.bar(
            role_df.sort_values("attrition_rate_pct", ascending=True),
            y="JobRole",
            x="attrition_rate_pct",
            orientation="h",
            color="attrition_rate_pct",
            color_continuous_scale="RdYlBu_r",
            text="attrition_rate_pct",
            hover_data=["total_employees", "attrition_yes"],
            title="Attrition Rate by Job Role (%)",
            labels={"attrition_rate_pct": "Attrition Rate (%)"},
        )
        fig_role.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig_role.update_layout(xaxis_range=[0, max(role_df["attrition_rate_pct"].max() * 1.25, 10)])
        st.plotly_chart(fig_role, width="stretch")

    tenure_df = compute_group_attrition(
        filtered_df, "TenureBand", order=["0-2 yrs", "3-5 yrs", "6-10 yrs", "11-20 yrs", "20+ yrs"]
    )
    fig_ten = px.line(
        tenure_df,
        x="TenureBand",
        y="attrition_rate_pct",
        markers=True,
        title="Attrition Rate Across Tenure Bands (%)",
        labels={"attrition_rate_pct": "Attrition Rate (%)", "TenureBand": "Years at Company"},
    )
    fig_ten.update_traces(line=dict(width=3, color="#E74C3C"), marker=dict(size=9))
    st.plotly_chart(fig_ten, width="stretch")

    st.markdown("#### Department Summary Table")
    st.dataframe(dept_df, width="stretch")


def render_insights_tab() -> None:
    """Render verified business insights and HR retention recommendations."""
    st.subheader("Key Business Insights & Retention Strategy")
    insights = [
        ("1. Overtime Triples Attrition Risk", "OverTime = Yes employees leave at **30.53%** (127/416) vs. **10.44%** (110/1,054) for non-overtime staff (Chi-square p < 0.0001)."),
        ("2. Sales & HR Lead Department Turnover", "Sales has **20.63%** attrition (92/446) and HR has **19.05%** (12/63), vs. **13.84%** in R&D (133/961)."),
        ("3. High-Risk Roles: Sales Reps & Lab Techs", "Sales Representatives leave at **39.76%** (33/83) and Laboratory Technicians at **23.94%** (62/259), vs. **2.50%** for Research Directors (2/80)."),
        ("4. Early-Career Cliff (Ages 18–25)", "Employees aged 18–25 leave at **35.77%** (44/123). Median age of leavers is **32.0** vs. **36.0** for stayers."),
        ("5. First Two Years Are Critical", "Employees with 0–2 years at the company leave at **29.82%** (102/342), representing **43.0%** of all 237 exits."),
        ("6. Base Compensation Matters More Than Hike %", "Low earners (<$3k/mo) leave at **28.61%** vs. **8.90%** for $10k+ earners. Median leaver income is **$3,202** vs. **$5,204** for stayers; hike % shows no significant difference (p = 0.366)."),
        ("7. Stock Options Improve Retention", "StockOptionLevel = 0 employees leave at **24.41%** (154/631) vs. **9.40%** at level 1 and **7.59%** at level 2."),
        ("8. Satisfaction & Work-Life Balance", "Low Job Satisfaction (**22.84%**), Low Environment Satisfaction (**25.35%**), and Bad Work-Life Balance (**31.25%**) double exit risk."),
        ("9. Frequent Business Travel Strain", "Frequent travelers leave at **24.91%** (69/277) vs. **8.00%** for non-travelers (12/150)."),
        ("10. Gender Is Not Statistically Significant", "Male (**17.01%**) vs. Female (**14.80%**) shows p = 0.2906; retention programs should target role, workload, pay, and tenure."),
    ]
    for title, body in insights:
        with st.container(border=True):
            st.markdown(f"**{title}**")
            st.write(body)


def render_ml_performance(metadata: dict) -> None:
    """Render ML model benchmark comparison, feature drivers, and caveats."""
    st.subheader("Machine Learning Model Benchmark")
    if not metadata:
        st.error("Model metadata not found. Run `python -m src.model_training` first.")
        return

    st.info(
        f"**Selected Best Model:** `{metadata['best_model']}` | "
        f"**Majority-Class Baseline Accuracy:** `{metadata['majority_class_baseline_accuracy'] * 100:.2f}%` "
        "(Why accuracy alone is misleading: predicting 'No' for everyone achieves 84.01% accuracy with 0% recall on leavers.)"
    )

    comp_df = pd.DataFrame(metadata["comparison"])
    st.dataframe(comp_df, width="stretch")

    c1, c2 = st.columns(2)
    with c1:
        melted = comp_df.melt(
            id_vars="model",
            value_vars=["roc_auc", "recall", "precision", "f1_score", "accuracy"],
            var_name="Metric",
            value_name="Score",
        )
        fig_cmp = px.bar(
            melted,
            x="Metric",
            y="Score",
            color="model",
            barmode="group",
            title="Test Set Evaluation Metrics Across Models",
        )
        fig_cmp.update_layout(yaxis_range=[0, 1.05])
        st.plotly_chart(fig_cmp, width="stretch")

    with c2:
        feat_df = pd.DataFrame(metadata["top_15_features_best_model"]).iloc[::-1]
        fig_feat = px.bar(
            feat_df,
            x="importance",
            y="feature",
            orientation="h",
            color="direction",
            color_discrete_map={
                "increases_attrition": "#E74C3C",
                "decreases_attrition": "#2E86AB",
                "non_directional": "#34495E",
            },
            title=f"Top 15 Predictive Features ({metadata['best_model']})",
            labels={"importance": "Coefficient Magnitude", "feature": "Feature"},
        )
        st.plotly_chart(fig_feat, width="stretch")

    st.caption(
        "Analytical distinction: **Correlation** measures pairwise linear relationship; "
        "**Model feature importance** reflects conditional predictive weight across all 30 features; "
        "**Causation** requires controlled intervention rather than observational snapshots."
    )


def render_prediction_interface(df: pd.DataFrame) -> None:
    """Render interactive employee attrition risk prediction form with validation."""
    st.subheader("Predict Individual Employee Attrition Risk")
    st.write("Adjust employee attributes below to estimate attrition probability using the trained Logistic Regression pipeline.")

    with st.form("attrition_prediction_form"):
        c1, c2, c3 = st.columns(3)
        with c1:
            age = st.number_input("Age", min_value=18, max_value=70, value=28)
            gender = st.selectbox("Gender", sorted(df["Gender"].unique()))
            marital_status = st.selectbox("Marital Status", sorted(df["MaritalStatus"].unique()))
            education = st.selectbox("Education Level (1=Below College, 5=Doctor)", [1, 2, 3, 4, 5], index=2)
            education_field = st.selectbox("Education Field", sorted(df["EducationField"].unique()))
            distance_from_home = st.slider("Distance From Home (Miles)", 1, 30, 10)
            num_companies_worked = st.number_input("Prior Companies Worked", min_value=0, max_value=15, value=2)
            total_working_years = st.number_input("Total Working Years", min_value=0, max_value=45, value=5)

        with c2:
            department = st.selectbox("Department", sorted(df["Department"].unique()))
            job_role = st.selectbox("Job Role", sorted(df["JobRole"].unique()))
            job_level = st.selectbox("Job Level", [1, 2, 3, 4, 5], index=0)
            business_travel = st.selectbox("Business Travel", sorted(df["BusinessTravel"].unique()))
            over_time = st.selectbox("Works Overtime?", ["No", "Yes"], index=1)
            monthly_income = st.number_input("Monthly Income ($)", min_value=1000, max_value=30000, value=2800, step=100)
            percent_salary_hike = st.slider("Last Salary Hike (%)", 10, 25, 13)
            stock_option_level = st.selectbox("Stock Option Level", [0, 1, 2, 3], index=0)

        with c3:
            years_at_company = st.number_input("Years at Company", min_value=0, max_value=40, value=1)
            years_in_current_role = st.number_input("Years in Current Role", min_value=0, max_value=25, value=1)
            years_since_last_promotion = st.number_input("Years Since Last Promotion", min_value=0, max_value=20, value=0)
            years_with_curr_manager = st.number_input("Years With Current Manager", min_value=0, max_value=25, value=1)
            job_satisfaction = st.selectbox("Job Satisfaction (1=Low, 4=Very High)", [1, 2, 3, 4], index=1)
            environment_satisfaction = st.selectbox("Environment Satisfaction (1=Low, 4=Very High)", [1, 2, 3, 4], index=1)
            work_life_balance = st.selectbox("Work-Life Balance (1=Bad, 4=Best)", [1, 2, 3, 4], index=0)
            job_involvement = st.selectbox("Job Involvement (1=Low, 4=Very High)", [1, 2, 3, 4], index=2)

        submitted = st.form_submit_button("Predict Attrition Risk", type="primary")

    if submitted:
        payload = {
            "Age": age,
            "DailyRate": int(df["DailyRate"].median()),
            "DistanceFromHome": distance_from_home,
            "Education": education,
            "EnvironmentSatisfaction": environment_satisfaction,
            "HourlyRate": int(df["HourlyRate"].median()),
            "JobInvolvement": job_involvement,
            "JobLevel": job_level,
            "JobSatisfaction": job_satisfaction,
            "MonthlyIncome": monthly_income,
            "MonthlyRate": int(df["MonthlyRate"].median()),
            "NumCompaniesWorked": num_companies_worked,
            "PercentSalaryHike": percent_salary_hike,
            "PerformanceRating": 3,
            "RelationshipSatisfaction": 3,
            "StockOptionLevel": stock_option_level,
            "TotalWorkingYears": total_working_years,
            "TrainingTimesLastYear": 2,
            "WorkLifeBalance": work_life_balance,
            "YearsAtCompany": years_at_company,
            "YearsInCurrentRole": years_in_current_role,
            "YearsSinceLastPromotion": years_since_last_promotion,
            "YearsWithCurrManager": years_with_curr_manager,
            "BusinessTravel": business_travel,
            "Department": department,
            "EducationField": education_field,
            "Gender": gender,
            "JobRole": job_role,
            "MaritalStatus": marital_status,
            "OverTime": over_time,
        }
        try:
            res = predict_single_employee(payload)
        except (ValueError, FileNotFoundError) as exc:
            st.error(f"Input validation error: {exc}")
            return

        r1, r2, r3 = st.columns(3)
        r1.metric("Predicted Attrition", res["prediction"])
        r2.metric("Attrition Probability", f"{res['attrition_probability_pct']:.1f}%")
        r3.metric("Risk Tier", res["risk_band"])

        fig_gauge = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=res["attrition_probability_pct"],
                number={"suffix": "%"},
                title={"text": "Estimated Attrition Probability"},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": "#E74C3C" if res["attrition_probability_pct"] >= 60 else "#E67E22" if res["attrition_probability_pct"] >= 35 else "#2E86AB"},
                    "steps": [
                        {"range": [0, 35], "color": "#EBF5FB"},
                        {"range": [35, 60], "color": "#FEF5E7"},
                        {"range": [60, 100], "color": "#FDEDEC"},
                    ],
                },
            )
        )
        fig_gauge.update_layout(height=260, margin=dict(t=40, b=10, l=20, r=20))
        st.plotly_chart(fig_gauge, width="stretch")

        actions = []
        if over_time == "Yes":
            actions.append("Audit and cap recurring overtime hours.")
        if work_life_balance <= 2:
            actions.append("Introduce flexible scheduling or workload balancing.")
        if monthly_income < 3500:
            actions.append("Review base compensation against market benchmarks.")
        if years_at_company <= 2:
            actions.append("Pair employee with a peer mentor and run 90-day stay check-ins.")
        if stock_option_level == 0:
            actions.append("Evaluate eligibility for retention equity or milestone bonus.")
        if actions:
            st.markdown("#### Recommended Retention Actions")
            for act in actions:
                st.write(f"- {act}")


def main() -> None:
    """Main Streamlit entrypoint."""
    st.title("Employee Attrition Analysis & Retention Dashboard")
    st.caption("IBM HR Analytics Dataset (N = 1,470) | Python • MySQL 8 • Scikit-learn • Plotly • Streamlit")

    try:
        df = load_dataset()
    except FileNotFoundError as exc:
        st.error(str(exc))
        st.stop()

    metadata = load_ml_metadata()

    # Sidebar interactive filters
    st.sidebar.header("Workforce Filters")
    selected_depts = st.sidebar.multiselect(
        "Department", sorted(df["Department"].unique()), default=sorted(df["Department"].unique())
    )
    selected_roles = st.sidebar.multiselect(
        "Job Role", sorted(df["JobRole"].unique()), default=sorted(df["JobRole"].unique())
    )
    selected_gender = st.sidebar.multiselect(
        "Gender", sorted(df["Gender"].unique()), default=sorted(df["Gender"].unique())
    )
    selected_ot = st.sidebar.multiselect(
        "OverTime", sorted(df["OverTime"].unique()), default=sorted(df["OverTime"].unique())
    )
    selected_age = st.sidebar.multiselect(
        "Age Group",
        ["18-25", "26-35", "36-45", "46-55", "56+"],
        default=["18-25", "26-35", "36-45", "46-55", "56+"],
    )

    filtered_df = df[
        df["Department"].isin(selected_depts)
        & df["JobRole"].isin(selected_roles)
        & df["Gender"].isin(selected_gender)
        & df["OverTime"].isin(selected_ot)
        & df["AgeGroup"].isin(selected_age)
    ].copy()

    tabs = st.tabs(
        [
            "Overview & EDA",
            "Department & Role Deep Dive",
            "Business Insights",
            "ML Model Performance",
            "Attrition Predictor",
        ]
    )

    with tabs[0]:
        render_overview_and_eda(filtered_df)
    with tabs[1]:
        render_department_analysis(filtered_df)
    with tabs[2]:
        render_insights_tab()
    with tabs[3]:
        render_ml_performance(metadata)
    with tabs[4]:
        render_prediction_interface(df)


if __name__ == "__main__":
    main()
