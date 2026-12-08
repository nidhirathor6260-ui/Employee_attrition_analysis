-- ============================================================================
-- Employee Attrition Analysis - MySQL 8 Reporting Views (Power BI Ready)
-- ============================================================================

USE employee_attrition_db;

-- 1. Denormalized Employee Master View with computed Risk Tier for Power BI
CREATE OR REPLACE VIEW vw_employee_master AS
SELECT
    e.employee_number,
    e.age,
    e.age_group,
    e.gender,
    e.marital_status,
    e.education,
    e.education_label,
    e.education_field,
    d.department_name AS department,
    jr.job_role_name AS job_role,
    e.job_level,
    e.business_travel,
    e.distance_from_home,
    e.attrition,
    e.attrition_flag,
    e.over_time,
    e.over_time_flag,
    e.monthly_income,
    e.income_band,
    e.daily_rate,
    e.hourly_rate,
    e.monthly_rate,
    e.percent_salary_hike,
    e.stock_option_level,
    e.performance_rating,
    e.performance_rating_label,
    e.job_satisfaction,
    e.job_satisfaction_label,
    e.environment_satisfaction,
    e.environment_satisfaction_label,
    e.relationship_satisfaction,
    e.relationship_satisfaction_label,
    e.work_life_balance,
    e.work_life_balance_label,
    e.job_involvement,
    e.job_involvement_label,
    e.total_working_years,
    e.num_companies_worked,
    e.training_times_last_year,
    e.years_at_company,
    e.tenure_band,
    e.years_in_current_role,
    e.years_since_last_promotion,
    e.years_with_curr_manager,
    CASE
        WHEN e.over_time = 'Yes' AND e.monthly_income < 3500 AND e.years_at_company <= 2 THEN 'Critical Risk'
        WHEN e.over_time = 'Yes' AND (e.job_satisfaction <= 2 OR e.work_life_balance = 1) THEN 'High Risk'
        WHEN e.years_at_company <= 2 OR e.monthly_income < 3000 THEN 'Moderate Risk'
        ELSE 'Low Risk'
    END AS retention_risk_tier
FROM employees e
INNER JOIN departments d ON e.department_id = d.department_id
INNER JOIN job_roles jr ON e.job_role_id = jr.job_role_id;

-- 2. Department Attrition Summary View
CREATE OR REPLACE VIEW vw_department_attrition_summary AS
SELECT
    d.department_name AS department,
    COUNT(*) AS total_employees,
    SUM(e.attrition_flag) AS employees_left,
    COUNT(*) - SUM(e.attrition_flag) AS employees_stayed,
    ROUND(AVG(e.attrition_flag) * 100, 2) AS attrition_rate_pct,
    ROUND(AVG(e.monthly_income), 2) AS avg_monthly_income,
    ROUND(AVG(e.age), 1) AS avg_age,
    ROUND(AVG(e.over_time_flag) * 100, 2) AS overtime_rate_pct
FROM employees e
INNER JOIN departments d ON e.department_id = d.department_id
GROUP BY d.department_name;

-- 3. Job Role Attrition & Intervention Coverage View
CREATE OR REPLACE VIEW vw_job_role_attrition_summary AS
SELECT
    jr.job_role_name AS job_role,
    d.department_name AS department,
    COUNT(*) AS total_employees,
    SUM(e.attrition_flag) AS employees_left,
    ROUND(AVG(e.attrition_flag) * 100, 2) AS attrition_rate_pct,
    ROUND(AVG(e.monthly_income), 2) AS avg_monthly_income,
    COALESCE(ri.risk_priority, 'Standard Monitoring') AS risk_priority,
    COALESCE(ri.recommended_action, 'Baseline HR retention review') AS recommended_action
FROM employees e
INNER JOIN job_roles jr ON e.job_role_id = jr.job_role_id
INNER JOIN departments d ON e.department_id = d.department_id
LEFT JOIN retention_interventions ri ON jr.job_role_id = ri.job_role_id
GROUP BY jr.job_role_name, d.department_name, ri.risk_priority, ri.recommended_action;

-- 4. Demographics & Satisfaction Summary View
CREATE OR REPLACE VIEW vw_demographics_attrition AS
SELECT
    e.age_group,
    e.gender,
    e.marital_status,
    e.education_label,
    COUNT(*) AS total_employees,
    SUM(e.attrition_flag) AS employees_left,
    ROUND(AVG(e.attrition_flag) * 100, 2) AS attrition_rate_pct
FROM employees e
GROUP BY e.age_group, e.gender, e.marital_status, e.education_label;

-- 5. Active High-Risk Employees Watchlist View (employees currently retained who fit risk criteria)
CREATE OR REPLACE VIEW vw_active_high_risk_watchlist AS
SELECT
    employee_number,
    department,
    job_role,
    age,
    monthly_income,
    over_time,
    years_at_company,
    job_satisfaction_label,
    work_life_balance_label,
    retention_risk_tier
FROM vw_employee_master
WHERE attrition = 'No'
  AND retention_risk_tier IN ('Critical Risk', 'High Risk')
ORDER BY FIELD(retention_risk_tier, 'Critical Risk', 'High Risk'), monthly_income ASC;
