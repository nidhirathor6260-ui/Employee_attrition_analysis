# Power BI Dashboard Build Guide — Employee Attrition Analysis

> **Important Note:** Power BI Desktop `.pbix` binary files are authored interactively in Power BI Desktop (no `.pbix` file was generated programmatically). All analysis-ready CSV exports, MySQL reporting views, DAX measures, and exact visual specifications are prepared below so you can assemble the 4-page report in Power BI Desktop in ~15 minutes.

---

## 1. Data Sources Prepared

You can connect Power BI Desktop using **either** option:

### Option A: Local CSV Files (Fastest, Zero Server Dependency)
- `powerbi/powerbi_employee_master.csv` (`1,470` rows × `50` columns — cleaned attributes + `OperationalRiskTier`, `PredictedAttritionProbability`, `PredictedAttritionRiskBand`, and axis sort keys)
- `powerbi/powerbi_high_risk_summary.csv` (pre-aggregated department/role/risk-tier action summary for Page 4)

### Option B: Live MySQL 8 Database (`employee_attrition_db`)
Connect via **Get Data -> Database -> MySQL database** (`Server: localhost`, `Database: employee_attrition_db`) and select the views created in `sql/views.sql`:
- `vw_employee_master`
- `vw_department_attrition_summary`
- `vw_job_role_attrition_summary`
- `vw_active_high_risk_watchlist`

---

## 2. Data Model & Sort Order Setup

1. Load `powerbi_employee_master.csv` as table **`powerbi_employee_master`** and `powerbi_high_risk_summary.csv` as **`powerbi_high_risk_summary`**.
2. In **Data View**, select each band column and apply **Sort by column** so chart axes appear in logical order:
   - `AgeGroup` -> Sort by `AgeGroupSort`
   - `IncomeBand` -> Sort by `IncomeBandSort`
   - `TenureBand` -> Sort by `TenureBandSort`
   - `JobSatisfactionLabel` -> Sort by `JobSatisfaction`
   - `WorkLifeBalanceLabel` -> Sort by `WorkLifeBalance`
3. Format `[Attrition Rate]`, `[Retention Rate]`, `[Overtime Share]`, and `[Avg Predicted Attrition Risk]` as **Percentage (2 decimals)**; format `[Average Monthly Income]` as **Currency (`$#,##0`)**.
4. Create a dedicated `_Measures` table (via **Enter Data**) and copy all measures from [dax_measures.dax](file:///C:/Users/Nidhi%20Rathor/.gemini/antigravity/scratch/employee-attrition-analysis/powerbi/dax_measures.dax).

---

## 3. Recommended Theme & Color Palette
- **Primary Navy / Steel Blue (Stayed / Low Risk):** `#2E86AB`
- **Alert Coral / Red (Left / High Risk):** `#C0392B` / `#E74C3C`
- **Amber (Watch / Medium Risk):** `#E67E22`
- **Background Canvas:** `#F8FAFC` with white (`#FFFFFF`) card containers and subtle borders.

---

## 4. Page-by-Page Layout & Visual Field Mappings

### Page 1: HR Overview
**Top Slicer Bar:** `Department`, `OverTime`, `Gender`  
**KPI Card Row (4 Cards):**
1. **Total Employees** -> `[Total Employees]` (`1,470`)
2. **Employees Left** -> `[Employees Left]` (`237`)
3. **Employees Stayed** -> `[Employees Stayed]` (`1,233`)
4. **Attrition Rate** -> `[Attrition Rate]` (`16.12%`)

**Visuals:**
- **Donut Chart — Overall Attrition Share:** Legend = `Attrition`, Values = `[Total Employees]`
- **Clustered Column Chart — Attrition Rate by Department:** X-axis = `Department`, Y-axis = `[Attrition Rate]`, Data labels = On, Conditional color = `[Attrition Risk Color]`
- **Clustered Bar Chart — Headcount Stayed vs. Left by Department:** Y-axis = `Department`, X-axis = `[Total Employees]`, Legend = `Attrition`
- **Table — Department Executive Summary:** Columns = `Department`, `[Total Employees]`, `[Employees Left]`, `[Attrition Rate]`, `[Average Monthly Income]`, `[Overtime Share]`

---

### Page 2: Employee Demographics
**Top Slicer Bar:** `Department`, `Attrition`, `MaritalStatus`  
**Visuals:**
- **Line & Clustered Column Chart — Headcount & Attrition Rate by Age Group:** X-axis = `AgeGroup`, Column Y-axis = `[Total Employees]`, Line Y-axis = `[Attrition Rate]`
- **Clustered Bar Chart — Attrition by Gender:** Y-axis = `Gender`, X-axis = `[Attrition Rate]`, Tooltips = `[Total Employees]`, `[Employees Left]`
- **Clustered Column Chart — Attrition by Marital Status:** X-axis = `MaritalStatus`, Y-axis = `[Attrition Rate]`
- **Matrix / Stacked Bar — Education Level & Education Field:** Rows = `EducationLabel`, Columns = `EducationField`, Values = `[Attrition Rate]` (or `[Employees Left]`)
- **Horizontal Bar Chart — Attrition Rate by Job Role:** Y-axis = `JobRole`, X-axis = `[Attrition Rate]`, Conditional color = `[Attrition Risk Color]`

---

### Page 3: Attrition Analysis
**Top Slicer Bar:** `Department`, `JobRole`, `AgeGroup`  
**KPI Callout Cards:** `[Overtime Attrition Rate]` (`30.53%`), `[Non-Overtime Attrition Rate]` (`10.44%`), `[Average Income (Left)]` (`$4,787`), `[Average Income (Stayed)]` (`$6,833`)  
**Visuals:**
- **Clustered Column Chart — Attrition by Overtime:** X-axis = `OverTime`, Y-axis = `[Attrition Rate]`
- **Clustered Column Chart — Attrition by Job Satisfaction:** X-axis = `JobSatisfactionLabel`, Y-axis = `[Attrition Rate]`
- **Clustered Column Chart — Attrition by Monthly Income Band:** X-axis = `IncomeBand`, Y-axis = `[Attrition Rate]`
- **Line & Column Chart — Attrition by Tenure Band (`YearsAtCompany`):** X-axis = `TenureBand`, Column Y-axis = `[Total Employees]`, Line Y-axis = `[Attrition Rate]`
- **Clustered Column Chart — Attrition by Work-Life Balance:** X-axis = `WorkLifeBalanceLabel`, Y-axis = `[Attrition Rate]`

---

### Page 4: HR Recommendations
**Top Slicer Bar:** `Department`, `OperationalRiskTier`, `PredictedAttritionRiskBand`  
**KPI Cards:** `[Active High-Risk Headcount]`, `[Active ML High-Risk Employees]`, `[Avg Predicted Attrition Risk]`  
**Visuals:**
- **Stacked Bar Chart — Active Workforce by Risk Tier & Department:** Y-axis = `Department`, X-axis = `[Employees Stayed]`, Legend = `OperationalRiskTier`
- **Scatter Plot — Monthly Income vs. Tenure (Active Employees Watchlist):** Filter `Attrition = "No"`, X-axis = `YearsAtCompany`, Y-axis = `MonthlyIncome`, Legend = `PredictedAttritionRiskBand`, Size = `PredictedAttritionProbability`
- **Action Matrix (`powerbi_high_risk_summary`):** Columns = `Department`, `JobRole`, `OperationalRiskTier`, `TotalEmployees`, `ObservedAttritionRatePct`, `ActiveEmployees`, `RecommendedHRAction`
- **Text / Narrative Callout Box — Key Attrition Drivers & Priority Actions:**
  1. **Overtime Burnout (`30.53%` vs `10.44%`):** Cap sustained overtime and redistribute shifts in Sales & R&D Labs.
  2. **Role Hotspots (`Sales Representative 39.76%`, `Lab Tech 23.94%`):** Rebalance base pay vs. commission and clarify Level-1 promotion paths.
  3. **0–2 Year Onboarding Cliff (`29.82%` attrition):** Institute 30/60/90-day check-ins, manager coaching, and early-career mentorship.
  4. **Compensation & Equity (`<3k` income `28.61%`, `StockOptionLevel=0` `24.41%`):** Benchmark entry-level pay bands and expand targeted equity/retention bonuses.
