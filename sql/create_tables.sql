-- ============================================================================
-- Employee Attrition Analysis - MySQL 8 Database Schema
-- Target DBMS: MySQL 8.0+
-- ============================================================================

CREATE DATABASE IF NOT EXISTS employee_attrition_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE employee_attrition_db;

-- Drop dependent tables in reverse foreign-key order for clean re-runs
DROP TABLE IF EXISTS retention_interventions;
DROP TABLE IF EXISTS employees;
DROP TABLE IF EXISTS job_roles;
DROP TABLE IF EXISTS departments;

-- 1. Departments dimension table
CREATE TABLE departments (
    department_id INT AUTO_INCREMENT PRIMARY KEY,
    department_name VARCHAR(60) NOT NULL UNIQUE
) ENGINE=InnoDB;

-- 2. Job Roles dimension table
CREATE TABLE job_roles (
    job_role_id INT AUTO_INCREMENT PRIMARY KEY,
    job_role_name VARCHAR(80) NOT NULL UNIQUE
) ENGINE=InnoDB;

-- 3. Core Employees fact/entity table (matches cleaned IBM HR dataset)
CREATE TABLE employees (
    employee_number INT PRIMARY KEY,
    age INT NOT NULL,
    attrition ENUM('Yes', 'No') NOT NULL,
    attrition_flag TINYINT NOT NULL,
    business_travel VARCHAR(40) NOT NULL,
    daily_rate INT NOT NULL,
    department_id INT NOT NULL,
    distance_from_home INT NOT NULL,
    education TINYINT NOT NULL,
    education_label VARCHAR(30) NOT NULL,
    education_field VARCHAR(50) NOT NULL,
    environment_satisfaction TINYINT NOT NULL,
    environment_satisfaction_label VARCHAR(20) NOT NULL,
    gender ENUM('Male', 'Female') NOT NULL,
    hourly_rate INT NOT NULL,
    job_involvement TINYINT NOT NULL,
    job_involvement_label VARCHAR(20) NOT NULL,
    job_level TINYINT NOT NULL,
    job_role_id INT NOT NULL,
    job_satisfaction TINYINT NOT NULL,
    job_satisfaction_label VARCHAR(20) NOT NULL,
    marital_status VARCHAR(20) NOT NULL,
    monthly_income INT NOT NULL,
    monthly_rate INT NOT NULL,
    num_companies_worked INT NOT NULL,
    over_time ENUM('Yes', 'No') NOT NULL,
    over_time_flag TINYINT NOT NULL,
    percent_salary_hike INT NOT NULL,
    performance_rating TINYINT NOT NULL,
    performance_rating_label VARCHAR(20) NOT NULL,
    relationship_satisfaction TINYINT NOT NULL,
    relationship_satisfaction_label VARCHAR(20) NOT NULL,
    stock_option_level TINYINT NOT NULL,
    total_working_years INT NOT NULL,
    training_times_last_year INT NOT NULL,
    work_life_balance TINYINT NOT NULL,
    work_life_balance_label VARCHAR(20) NOT NULL,
    years_at_company INT NOT NULL,
    years_in_current_role INT NOT NULL,
    years_since_last_promotion INT NOT NULL,
    years_with_curr_manager INT NOT NULL,
    age_group VARCHAR(15) NOT NULL,
    income_band VARCHAR(30) NOT NULL,
    tenure_band VARCHAR(20) NOT NULL,
    CONSTRAINT fk_employees_department
        FOREIGN KEY (department_id) REFERENCES departments(department_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT fk_employees_job_role
        FOREIGN KEY (job_role_id) REFERENCES job_roles(job_role_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT chk_age CHECK (age >= 18),
    CONSTRAINT chk_attrition_flag CHECK (attrition_flag IN (0, 1)),
    CONSTRAINT chk_overtime_flag CHECK (over_time_flag IN (0, 1)),
    CONSTRAINT chk_monthly_income CHECK (monthly_income >= 0),
    CONSTRAINT chk_tenure_bounds CHECK (
        years_at_company >= 0
        AND years_in_current_role <= years_at_company
        AND years_with_curr_manager <= years_at_company
        AND years_since_last_promotion <= years_at_company
    )
) ENGINE=InnoDB;

CREATE INDEX idx_employees_attrition ON employees (attrition_flag);
CREATE INDEX idx_employees_department ON employees (department_id);
CREATE INDEX idx_employees_job_role ON employees (job_role_id);
CREATE INDEX idx_employees_overtime ON employees (over_time_flag);
CREATE INDEX idx_employees_income ON employees (monthly_income);

-- 4. HR Retention Interventions table (tracks active retention programs per role)
CREATE TABLE retention_interventions (
    intervention_id INT AUTO_INCREMENT PRIMARY KEY,
    job_role_id INT NOT NULL UNIQUE,
    risk_priority ENUM('Critical', 'High', 'Moderate') NOT NULL,
    recommended_action VARCHAR(255) NOT NULL,
    program_owner VARCHAR(80) NOT NULL,
    CONSTRAINT fk_interventions_job_role
        FOREIGN KEY (job_role_id) REFERENCES job_roles(job_role_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE
) ENGINE=InnoDB;
