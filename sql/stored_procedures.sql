-- ============================================================================
-- Employee Attrition Analysis - MySQL 8 Stored Procedures
-- ============================================================================

USE employee_attrition_db;

DROP PROCEDURE IF EXISTS sp_get_department_attrition_summary;
DROP PROCEDURE IF EXISTS sp_get_high_risk_employees;
DROP PROCEDURE IF EXISTS sp_get_role_retention_benchmark;

DELIMITER //

-- 1. Retrieve attrition breakdown by job role for a specific department (or 'ALL')
CREATE PROCEDURE sp_get_department_attrition_summary(IN p_department_name VARCHAR(60))
BEGIN
    SELECT
        d.department_name AS department,
        jr.job_role_name AS job_role,
        COUNT(*) AS total_employees,
        SUM(e.attrition_flag) AS employees_left,
        ROUND(AVG(e.attrition_flag) * 100, 2) AS attrition_rate_pct,
        ROUND(AVG(e.monthly_income), 2) AS avg_monthly_income,
        ROUND(AVG(e.over_time_flag) * 100, 2) AS overtime_pct
    FROM employees e
    INNER JOIN departments d ON e.department_id = d.department_id
    INNER JOIN job_roles jr ON e.job_role_id = jr.job_role_id
    WHERE (p_department_name = 'ALL' OR d.department_name = p_department_name)
    GROUP BY d.department_name, jr.job_role_name
    ORDER BY attrition_rate_pct DESC, total_employees DESC;
END //

-- 2. Filter currently active employees at elevated attrition risk
CREATE PROCEDURE sp_get_high_risk_employees(
    IN p_max_income INT,
    IN p_overtime_only TINYINT
)
BEGIN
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
      AND monthly_income <= p_max_income
      AND (p_overtime_only = 0 OR over_time_flag = 1)
      AND retention_risk_tier IN ('Critical Risk', 'High Risk', 'Moderate Risk')
    ORDER BY FIELD(retention_risk_tier, 'Critical Risk', 'High Risk', 'Moderate Risk'),
             monthly_income ASC;
END //

-- 3. Compare a given job role's metrics against the overall company baseline
CREATE PROCEDURE sp_get_role_retention_benchmark(IN p_job_role VARCHAR(80))
BEGIN
    SELECT
        jr.job_role_name AS job_role,
        COUNT(*) AS role_headcount,
        ROUND(AVG(e.attrition_flag) * 100, 2) AS role_attrition_pct,
        (SELECT ROUND(AVG(attrition_flag) * 100, 2) FROM employees) AS company_attrition_pct,
        ROUND(AVG(e.monthly_income), 2) AS role_avg_income,
        (SELECT ROUND(AVG(monthly_income), 2) FROM employees) AS company_avg_income,
        ROUND(AVG(e.years_at_company), 2) AS role_avg_tenure,
        ROUND(AVG(e.over_time_flag) * 100, 2) AS role_overtime_pct
    FROM employees e
    INNER JOIN job_roles jr ON e.job_role_id = jr.job_role_id
    WHERE jr.job_role_name = p_job_role
    GROUP BY jr.job_role_name;
END //

DELIMITER ;
