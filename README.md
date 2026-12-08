# Employee Attrition Analysis & Retention Prediction

An end-to-end HR Analytics, SQL, Machine Learning, Power BI, and Streamlit project analyzing why employees leave an organization, identifying high-risk workforce segments, and predicting individual attrition risk using the **IBM HR Analytics Employee Attrition & Performance** dataset (`1,470` employees, `35` raw features).

---

## Problem Statement

Employee turnover creates substantial recruiting, onboarding, and institutional-knowledge costs. HR teams often rely on reactive exit surveys rather than early risk detection. This project combines statistical exploratory analysis, relational MySQL 8 analytics, interpretable machine learning, a 4-page Power BI blueprint, and an interactive Streamlit web application to uncover attrition drivers and surface actionable retention strategies.

## Project Objectives

1. **Diagnose Attrition Drivers:** Quantify how department, job role, overtime, compensation, tenure, age, satisfaction, travel frequency, and work-life balance relate to employee exits.
2. **Build Relational HR Analytics (MySQL 8):** Design a normalized MySQL 8 schema (`employee_attrition_db`) with constraints, analytical queries, Power BI-ready views, and stored procedures.
3. **Predict Attrition Risk (Scikit-learn):** Train and benchmark Logistic Regression, Decision Tree, and Random Forest models using a leakage-safe preprocessing pipeline and imbalance-aware metrics.
4. **Deliver Executive & Interactive Reporting:** Provide both a 4-page Power BI dashboard specification and a live Streamlit application for workforce filtering and individual attrition risk scoring.

---

## Technologies Used

- **Language & Data Processing:** Python `3.14`, Pandas, NumPy, SciPy
- **Visualization:** Matplotlib, Seaborn, Plotly
- **Machine Learning:** Scikit-learn (`Pipeline`, `ColumnTransformer`, `LogisticRegression`, `DecisionTreeClassifier`, `RandomForestClassifier`), Joblib
- **Database & SQL:** MySQL Server `8.0`, MySQL Workbench, `mysql-connector-python`, `python-dotenv`
- **Web App & BI:** Streamlit, Power BI Desktop (DAX & CSV/MySQL integration)
- **Notebooks & Version Control:** Jupyter Notebook, Git & GitHub

---

## Dataset Source

- **Source:** [IBM HR Analytics Employee Attrition & Performance (Kaggle)](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset)
- **Raw File Location (gitignored):** `data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv`
- **Verified Raw Size:** `1,470` records × `35` columns (`0` missing values, `0` duplicate rows)
- **Target Distribution:** `Attrition = Yes`: `237` (**16.12%**), `Attrition = No`: `1,233` (**83.88%**)

---

## Project Folder Structure

```text
employee-attrition-analysis/
├── app/
│   └── streamlit_app.py              # Interactive Streamlit dashboard & ML predictor
├── data/
│   ├── raw/                          # Raw Kaggle CSV (gitignored)
│   └── processed/
│       ├── employee_attrition_cleaned.csv
│       └── cleaning_summary.json
├── models/
│   ├── best_attrition_model.joblib   # Persisted Logistic Regression sklearn pipeline
│   ├── model_comparison.csv
│   └── model_metadata.json
├── notebooks/
│   ├── 01_data_understanding.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_exploratory_data_analysis.ipynb
│   └── 04_machine_learning.ipynb
├── powerbi/
│   ├── POWER_BI_DASHBOARD_GUIDE.md   # 4-page layout & field-mapping guide
│   ├── dax_measures.dax              # Ready-to-use DAX KPIs & risk measures
│   ├── powerbi_employee_master.csv   # Enriched master CSV with ML risk scores
│   └── powerbi_high_risk_summary.csv # Department/Role/RiskTier action summary
├── reports/
│   ├── figures/                      # 15 static PNG charts + 2 Plotly HTMLs
│   ├── eda_summary.json
│   └── insights.md                   # 12 evidence-backed business insights
├── sql/
│   ├── create_tables.sql             # MySQL 8 normalized schema & CHECK constraints
│   ├── data_loading.sql              # SQL reference load script
│   ├── analysis_queries.sql          # Joins, subqueries, CASE, HAVING, window rank
│   ├── views.sql                     # 5 Power BI-ready reporting views
│   └── stored_procedures.sql         # 3 parameterized HR stored procedures
├── src/
│   ├── __init__.py
│   ├── data_cleaning.py
│   ├── eda.py
│   ├── database.py
│   ├── model_training.py
│   ├── prediction.py
│   └── export_powerbi_data.py
├── tests/
│   ├── __init__.py
│   └── test_pipeline.py              # End-to-end unittest suite
├── .env.example                      # Placeholder MySQL credentials template
├── .gitignore
├── environment_status.md
├── PROJECT_STATUS.md
├── README.md
└── requirements.txt
```

---

## Installation Instructions

1. Clone the repository and enter the project directory:
   ```bash
   git clone https://github.com/nidhirathor6260-ui/Employee_attrition_analysis.git
   cd Employee_attrition_analysis
   ```
2. Install Python dependencies (create/activate a virtual environment first if preferred):
   ```bash
   pip install -r requirements.txt
   ```
3. Download `WA_Fn-UseC_-HR-Employee-Attrition.csv` from Kaggle and place it at:
   `data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv`

---

## MySQL 8 Setup & Database Instructions

1. Ensure MySQL Server 8.0+ is running (`MySQL80` service on Windows).
2. Copy `.env.example` to `.env` and fill in your local MySQL credentials (never commit `.env`):
   ```ini
   MYSQL_HOST=localhost
   MYSQL_PORT=3306
   MYSQL_USER=root
   MYSQL_PASSWORD=your_mysql_password_here
   MYSQL_DATABASE=employee_attrition_db
   ```
3. Initialize the schema, load all `1,470` records, and create views & stored procedures:
   ```bash
   python -m src.database
   ```
   *(Alternatively, open `sql/create_tables.sql`, `sql/views.sql`, `sql/stored_procedures.sql`, and `sql/analysis_queries.sql` in MySQL Workbench.)*

---

## Running the Python Analysis & Tests

Run each stage from the repository root:

```bash
# 1. Data cleaning & quality summary
python -m src.data_cleaning

# 2. Exploratory Data Analysis & chart generation
python -m src.eda

# 3. Train, evaluate, and export ML models
python -m src.model_training

# 4. Export Power BI-enriched CSV datasets
python -m src.export_powerbi_data

# 5. Run automated unit & integration tests
python -m unittest discover -s tests -v
```

---

## Running the Streamlit Application

```bash
streamlit run app/streamlit_app.py
```
*(If `streamlit` is not on your Windows `PATH`, run `python -m streamlit run app/streamlit_app.py`.)*

---

## Power BI Dashboard Instructions

Power BI Desktop `.pbix` files are assembled in the Power BI Desktop UI. Follow [powerbi/POWER_BI_DASHBOARD_GUIDE.md](powerbi/POWER_BI_DASHBOARD_GUIDE.md) and paste the measures from [powerbi/dax_measures.dax](powerbi/dax_measures.dax) to build the 4-page report (**HR Overview**, **Employee Demographics**, **Attrition Analysis**, **HR Recommendations**) using either `powerbi/powerbi_employee_master.csv` or the live MySQL views in `employee_attrition_db`.

---

## Machine Learning Results

Models were trained on a stratified 80/20 split (`1,176` train / `294` test, `random_state=42`) using a leakage-safe `ColumnTransformer` (`StandardScaler` + `OneHotEncoder`) and class-balanced weighting:

| Model | 5-Fold CV ROC-AUC | Test Accuracy | Precision | Recall | F1-Score | Test ROC-AUC |
|---|---:|---:|---:|---:|---:|---:|
| **Logistic Regression** (Selected) | **0.8282** | 0.7551 | 0.3529 | **0.6383** | 0.4545 | **0.8070** |
| Random Forest | 0.8019 | 0.8435 | 0.5122 | 0.4468 | 0.4773 | 0.7938 |
| Decision Tree | 0.6853 | 0.7517 | 0.3289 | 0.5319 | 0.4065 | 0.6855 |

- **Why Accuracy Alone Is Misleading:** On the imbalanced test set (`84.01%` stayers), predicting `"No Attrition"` for every employee achieves `84.01%` accuracy with `0.00` recall. Logistic Regression was selected because it achieved the highest CV/test ROC-AUC and caught **`63.83%`** (`30 / 47`) of actual leavers.
- **Correlation vs. Feature Importance vs. Causation:** Univariate correlations (e.g., `OverTimeFlag` $r = +0.2461$) and multivariate model weights (`JobRole_Laboratory Technician`, `JobRole_Research Director`, `BusinessTravel_Non-Travel`, `JobRole_Sales Representative`, `OverTime_Yes`) show predictive association—not proof of direct causation without controlled HR interventions.

---

## Key Business Insights

1. **Overtime Triples Attrition:** `30.53%` (`127/416`) for overtime staff vs. `10.44%` (`110/1,054`) for non-overtime ($\chi^2 = 87.56, p < 0.0001$).
2. **Department & Role Hotspots:** `Sales` (`20.63%`) and `Sales Representative` (`39.76%`, `33/83`), `Laboratory Technician` (`23.94%`, `62/259`), and `Human Resources` (`23.08%`, `12/52`) lead turnover.
3. **Early-Career & Early-Tenure Cliff:** Ages `18–25` leave at `35.77%` (`44/123`), and `0–2 yrs` tenure at `29.82%` (`102/342` — `43%` of all exits).
4. **Base Pay vs. Annual Hike:** Low earners (`<$3k/mo`) leave at `28.61%` (median leaver pay `\$3,202` vs. `\$5,204` for stayers, $p < 0.0001$), while `PercentSalaryHike` shows no significant difference ($p = 0.3655$).
5. **Equity, Satisfaction & Balance:** `StockOptionLevel = 0` (`24.41%`), `Low` Job Satisfaction (`22.84%`), `Bad` Work-Life Balance (`31.25%`), and `Travel_Frequently` (`24.91%`) strongly elevate exit risk.
6. **Gender Is Not Significant:** Male (`17.01%`) vs. Female (`14.80%`) shows $\chi^2 = 1.12, p = 0.2906$.

See all 12 documented insights in [reports/insights.md](reports/insights.md).

---

## Visual Previews & Screenshots

| Overall Attrition | Role Hotspots | ML ROC Curves |
|---|---|---|
| ![Overall Attrition](reports/figures/01_overall_attrition.png) | ![Attrition by Job Role](reports/figures/05_attrition_by_job_role.png) | ![ML ROC Curves](reports/figures/15_ml_roc_curves.png) |

> **Dashboard Screenshot Placeholders:** Add screenshots of your running Streamlit UI (`docs/streamlit_screenshot.png`) and completed Power BI Desktop report (`docs/powerbi_screenshot.png`) after opening Power BI Desktop.

---

## Future Improvements

- Calibrate decision thresholds or cost-sensitive weighting using department-specific turnover replacement costs.
- Add SHAP explainability plots per employee inside the Streamlit Predictor tab.
- Automate Power BI refresh directly from the MySQL 8 `vw_employee_master` view with scheduled data updates.
