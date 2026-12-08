-- ============================================================================
-- Employee Attrition Analysis - MySQL 8 Data Loading Reference Script
-- ============================================================================
-- Recommended method:
--   Run `python -m src.database` after configuring `.env` from `.env.example`.
--   `src/database.py` uses parameterized batch inserts via mysql-connector-python,
--   normalized into `departments`, `job_roles`, `employees`, and `retention_interventions`.
--
-- Alternative SQL-only method (requires MySQL server `local_infile = 1` or
-- placing the CSV inside MySQL's `secure_file_priv` directory):
-- ============================================================================

USE employee_attrition_db;

-- Optional staging table matching data/processed/employee_attrition_cleaned.csv
DROP TEMPORARY TABLE IF EXISTS stg_employee_attrition;
CREATE TEMPORARY TABLE stg_employee_attrition (
    age INT,
    attrition VARCHAR(10),
    business_travel VARCHAR(40),
    daily_rate INT,
    department VARCHAR(60),
    distance_from_home INT,
    education TINYINT,
    education_field VARCHAR(50),
    employee_number INT,
    environment_satisfaction TINYINT,
    gender VARCHAR(10),
    hourly_rate INT,
    job_involvement TINYINT,
    job_level TINYINT,
    job_role VARCHAR(80),
    job_satisfaction TINYINT,
    marital_status VARCHAR(20),
    monthly_income INT,
    monthly_rate INT,
    num_companies_worked INT,
    over_time VARCHAR(10),
    percent_salary_hike INT,
    performance_rating TINYINT,
    relationship_satisfaction TINYINT,
    stock_option_level TINYINT,
    total_working_years INT,
    training_times_last_year INT,
    work_life_balance TINYINT,
    years_at_company INT,
    years_in_current_role INT,
    years_since_last_promotion INT,
    years_with_curr_manager INT,
    attrition_flag TINYINT,
    over_time_flag TINYINT,
    age_group VARCHAR(15),
    income_band VARCHAR(30),
    tenure_band VARCHAR(20),
    education_label VARCHAR(30),
    job_satisfaction_label VARCHAR(20),
    environment_satisfaction_label VARCHAR(20),
    relationship_satisfaction_label VARCHAR(20),
    work_life_balance_label VARCHAR(20),
    job_involvement_label VARCHAR(20),
    performance_rating_label VARCHAR(20)
);

-- Update the path below if loading manually via MySQL CLI / Workbench:
-- SET GLOBAL local_infile = 1;
-- LOAD DATA LOCAL INFILE 'C:/Users/Nidhi Rathor/.gemini/antigravity/scratch/employee-attrition-analysis/data/processed/employee_attrition_cleaned.csv'
-- INTO TABLE stg_employee_attrition
-- FIELDS TERMINATED BY ','
-- ENCLOSED BY '"'
-- LINES TERMINATED BY '\n'
-- IGNORE 1 ROWS;

-- Seed dimension tables from staging (when using staging load)
INSERT IGNORE INTO departments (department_name)
SELECT DISTINCT department FROM stg_employee_attrition;

INSERT IGNORE INTO job_roles (job_role_name)
SELECT DISTINCT job_role FROM stg_employee_attrition;

INSERT INTO employees (
    employee_number, age, attrition, attrition_flag, business_travel, daily_rate,
    department_id, distance_from_home, education, education_label, education_field,
    environment_satisfaction, environment_satisfaction_label, gender, hourly_rate,
    job_involvement, job_involvement_label, job_level, job_role_id,
    job_satisfaction, job_satisfaction_label, marital_status, monthly_income,
    monthly_rate, num_companies_worked, over_time, over_time_flag,
    percent_salary_hike, performance_rating, performance_rating_label,
    relationship_satisfaction, relationship_satisfaction_label, stock_option_level,
    total_working_years, training_times_last_year, work_life_balance,
    work_life_balance_label, years_at_company, years_in_current_role,
    years_since_last_promotion, years_with_curr_manager, age_group,
    income_band, tenure_band
)
SELECT
    s.employee_number, s.age, s.attrition, s.attrition_flag, s.business_travel, s.daily_rate,
    d.department_id, s.distance_from_home, s.education, s.education_label, s.education_field,
    s.environment_satisfaction, s.environment_satisfaction_label, s.gender, s.hourly_rate,
    s.job_involvement, s.job_involvement_label, s.job_level, jr.job_role_id,
    s.job_satisfaction, s.job_satisfaction_label, s.marital_status, s.monthly_income,
    s.monthly_rate, s.num_companies_worked, s.over_time, s.over_time_flag,
    s.percent_salary_hike, s.performance_rating, s.performance_rating_label,
    s.relationship_satisfaction, s.relationship_satisfaction_label, s.stock_option_level,
    s.total_working_years, s.training_times_last_year, s.work_life_balance,
    s.work_life_balance_label, s.years_at_company, s.years_in_current_role,
    s.years_since_last_promotion, s.years_with_curr_manager, s.age_group,
    s.income_band, s.tenure_band
FROM stg_employee_attrition s
INNER JOIN departments d ON s.department = d.department_name
INNER JOIN job_roles jr ON s.job_role = jr.job_role_name;

-- Seed HR retention programs for highest-attrition job roles
INSERT IGNORE INTO retention_interventions (job_role_id, risk_priority, recommended_action, program_owner)
SELECT jr.job_role_id, v.risk_priority, v.recommended_action, v.program_owner
FROM job_roles jr
INNER JOIN (
    SELECT 'Sales Representative' AS role_name, 'Critical' AS risk_priority,
           'Redesign base-plus-commission floor, cap travel, and add 90-day mentoring' AS recommended_action,
           'Sales Operations & HRBP' AS program_owner
    UNION ALL
    SELECT 'Laboratory Technician', 'High',
           'Audit shift overtime, expand Level-1 to Level-2 promotion pathway',
           'R&D Lab Leadership'
    UNION ALL
    SELECT 'Human Resources', 'High',
           'Balance HR generalist caseloads and review mid-band compensation',
           'VP People Operations'
    UNION ALL
    SELECT 'Sales Executive', 'Moderate',
           'Optimize territory quotas and rotate frequent-travel accounts',
           'Regional Sales Directors'
) v ON jr.job_role_name = v.role_name;
