-- ============================================================================
-- Employee Attrition Analysis - MySQL 8 Analytical Queries
-- Demonstrates: SELECT, WHERE, ORDER BY, GROUP BY, HAVING, Aggregates,
--               INNER JOIN, LEFT JOIN, Subqueries, CASE, and Window Functions.
-- ============================================================================

USE employee_attrition_db;

-- 1. Overall workforce attrition KPIs
SELECT
    COUNT(*) AS total_employees,
    SUM(attrition_flag) AS employees_left,
    COUNT(*) - SUM(attrition_flag) AS employees_stayed,
    ROUND(AVG(attrition_flag) * 100, 2) AS attrition_rate_pct,
    ROUND(AVG(monthly_income), 2) AS avg_monthly_income
FROM employees;

-- 2. Department-level attrition using INNER JOIN + GROUP BY + ORDER BY
SELECT
    d.department_name,
    COUNT(*) AS total_employees,
    SUM(e.attrition_flag) AS employees_left,
    ROUND(AVG(e.attrition_flag) * 100, 2) AS attrition_rate_pct,
    ROUND(AVG(e.monthly_income), 2) AS avg_monthly_income,
    ROUND(AVG(e.over_time_flag) * 100, 2) AS overtime_pct
FROM employees e
INNER JOIN departments d ON e.department_id = d.department_id
GROUP BY d.department_name
ORDER BY attrition_rate_pct DESC;

-- 3. High-attrition job roles exceeding 15% attrition using GROUP BY + HAVING + Window Rank
SELECT
    jr.job_role_name,
    d.department_name,
    COUNT(*) AS total_employees,
    SUM(e.attrition_flag) AS employees_left,
    ROUND(AVG(e.attrition_flag) * 100, 2) AS attrition_rate_pct,
    ROUND(AVG(e.monthly_income), 2) AS avg_monthly_income,
    RANK() OVER (ORDER BY AVG(e.attrition_flag) DESC) AS risk_rank
FROM employees e
INNER JOIN job_roles jr ON e.job_role_id = jr.job_role_id
INNER JOIN departments d ON e.department_id = d.department_id
GROUP BY jr.job_role_name, d.department_name
HAVING ROUND(AVG(e.attrition_flag) * 100, 2) > 15.00
ORDER BY attrition_rate_pct DESC;

-- 4. LEFT JOIN: Audit all job roles vs. active HR retention interventions
--    Identifies roles with above-average attrition that lack a formal program
SELECT
    jr.job_role_name,
    COUNT(e.employee_number) AS headcount,
    ROUND(AVG(e.attrition_flag) * 100, 2) AS attrition_rate_pct,
    COALESCE(ri.risk_priority, 'Unassigned') AS intervention_priority,
    COALESCE(ri.recommended_action, 'No formal retention program assigned yet') AS retention_program
FROM job_roles jr
INNER JOIN employees e ON jr.job_role_id = e.job_role_id
LEFT JOIN retention_interventions ri ON jr.job_role_id = ri.job_role_id
GROUP BY jr.job_role_name, ri.risk_priority, ri.recommended_action
ORDER BY attrition_rate_pct DESC;

-- 5. Attrition by Overtime & Work-Life Balance (GROUP BY + ORDER BY)
SELECT
    e.over_time,
    e.work_life_balance_label,
    COUNT(*) AS total_employees,
    SUM(e.attrition_flag) AS employees_left,
    ROUND(AVG(e.attrition_flag) * 100, 2) AS attrition_rate_pct
FROM employees e
GROUP BY e.over_time, e.work_life_balance, e.work_life_balance_label
ORDER BY e.over_time DESC, e.work_life_balance ASC;

-- 6. CASE Statement: Employee Risk Tier Segmentation across active & former staff
SELECT
    risk_tier,
    COUNT(*) AS employee_count,
    SUM(attrition_flag) AS actual_attrition_count,
    ROUND(AVG(attrition_flag) * 100, 2) AS observed_attrition_rate_pct
FROM (
    SELECT
        e.employee_number,
        e.attrition_flag,
        CASE
            WHEN e.over_time = 'Yes' AND e.monthly_income < 3500 AND e.years_at_company <= 2 THEN 'Critical Risk'
            WHEN e.over_time = 'Yes' AND (e.job_satisfaction <= 2 OR e.work_life_balance = 1) THEN 'High Risk'
            WHEN e.years_at_company <= 2 OR e.monthly_income < 3000 THEN 'Moderate Risk'
            ELSE 'Low Risk'
        END AS risk_tier
    FROM employees e
) tiered
GROUP BY risk_tier
ORDER BY observed_attrition_rate_pct DESC;

-- 7. Subquery: Employees earning below their own department average who work overtime
SELECT
    e.employee_number,
    d.department_name,
    jr.job_role_name,
    e.age,
    e.monthly_income,
    e.years_at_company,
    e.job_satisfaction_label,
    e.attrition
FROM employees e
INNER JOIN departments d ON e.department_id = d.department_id
INNER JOIN job_roles jr ON e.job_role_id = jr.job_role_id
WHERE e.over_time = 'Yes'
  AND e.monthly_income < (
      SELECT AVG(e2.monthly_income)
      FROM employees e2
      WHERE e2.department_id = e.department_id
  )
ORDER BY e.attrition_flag DESC, e.monthly_income ASC
LIMIT 25;

-- 8. Subquery: Job roles whose attrition rate exceeds the company-wide average
SELECT
    jr.job_role_name,
    COUNT(*) AS total_employees,
    SUM(e.attrition_flag) AS employees_left,
    ROUND(AVG(e.attrition_flag) * 100, 2) AS role_attrition_pct
FROM employees e
INNER JOIN job_roles jr ON e.job_role_id = jr.job_role_id
GROUP BY jr.job_role_name
HAVING AVG(e.attrition_flag) > (SELECT AVG(attrition_flag) FROM employees)
ORDER BY role_attrition_pct DESC;

-- 9. Tenure & Income Band cross-analysis
SELECT
    e.tenure_band,
    e.income_band,
    COUNT(*) AS headcount,
    SUM(e.attrition_flag) AS leavers,
    ROUND(AVG(e.attrition_flag) * 100, 2) AS attrition_rate_pct
FROM employees e
GROUP BY e.tenure_band, e.income_band
HAVING COUNT(*) >= 10
ORDER BY attrition_rate_pct DESC;
