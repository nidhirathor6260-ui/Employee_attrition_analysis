"""MySQL 8 database setup, CSV loading, SQL runner, and verification utilities."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import mysql.connector
from mysql.connector import Error as MySQLError
import pandas as pd
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SQL_DIR = PROJECT_ROOT / "sql"
CLEANED_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "employee_attrition_cleaned.csv"

INTERVENTION_PROGRAMS = [
    (
        "Sales Representative",
        "Critical",
        "Redesign base-plus-commission floor, cap travel, and add 90-day mentoring",
        "Sales Operations & HRBP",
    ),
    (
        "Laboratory Technician",
        "High",
        "Audit shift overtime, expand Level-1 to Level-2 promotion pathway",
        "R&D Lab Leadership",
    ),
    (
        "Human Resources",
        "High",
        "Balance HR generalist caseloads and review mid-band compensation",
        "VP People Operations",
    ),
    (
        "Sales Executive",
        "Moderate",
        "Optimize territory quotas and rotate frequent-travel accounts",
        "Regional Sales Directors",
    ),
]


def get_db_config(include_database: bool = True) -> dict[str, Any]:
    """Load MySQL connection configuration from local .env without hardcoding secrets."""
    load_dotenv(PROJECT_ROOT / ".env")
    password = os.getenv("MYSQL_PASSWORD", "")
    config: dict[str, Any] = {
        "host": os.getenv("MYSQL_HOST", "localhost"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": password,
    }
    if include_database:
        config["database"] = os.getenv("MYSQL_DATABASE", "employee_attrition_db")
    return config


def get_connection(include_database: bool = True):
    """Create and return a MySQL connector connection."""
    cfg = get_db_config(include_database=include_database)
    if not cfg.get("password"):
        raise ValueError(
            "MYSQL_PASSWORD is not set. Copy .env.example to .env and configure your local MySQL credentials."
        )
    return mysql.connector.connect(**cfg)


def check_connection() -> dict[str, Any]:
    """Test MySQL server connectivity without exposing credentials."""
    cfg = get_db_config(include_database=False)
    if not cfg.get("password"):
        return {
            "connected": False,
            "reason": "Missing .env or MYSQL_PASSWORD. Copy .env.example to .env locally.",
        }
    try:
        conn = get_connection(include_database=False)
        cursor = conn.cursor()
        cursor.execute("SELECT VERSION();")
        version = cursor.fetchone()[0]
        cursor.close()
        conn.close()
        return {"connected": True, "server_version": version, "host": cfg["host"], "port": cfg["port"]}
    except MySQLError as exc:
        return {"connected": False, "reason": str(exc)}


def parse_sql_statements(sql_text: str) -> list[str]:
    """Split a MySQL script into executable statements, supporting DELIMITER blocks."""
    statements: list[str] = []
    delimiter = ";"
    buffer: list[str] = []

    for raw_line in sql_text.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("--"):
            continue
        if stripped.upper().startswith("DELIMITER "):
            delimiter = stripped.split(None, 1)[1].strip()
            continue

        buffer.append(raw_line)
        joined = "\n".join(buffer).strip()
        if joined.endswith(delimiter):
            stmt = joined[: -len(delimiter)].strip()
            if stmt:
                statements.append(stmt)
            buffer = []

    leftover = "\n".join(buffer).strip()
    if leftover:
        statements.append(leftover)
    return statements


def execute_sql_file(sql_path: Path | str, include_database: bool = True) -> int:
    """Execute all statements in a SQL file and return the statement count."""
    path = Path(sql_path)
    sql_text = path.read_text(encoding="utf-8")
    statements = parse_sql_statements(sql_text)

    conn = get_connection(include_database=include_database)
    cursor = conn.cursor()
    try:
        for stmt in statements:
            cursor.execute(stmt)
        conn.commit()
    finally:
        cursor.close()
        conn.close()
    return len(statements)


def load_cleaned_data_to_mysql(csv_path: Path | str = CLEANED_DATA_PATH) -> dict[str, int]:
    """Load cleaned CSV into normalized MySQL tables via parameterized batch inserts."""
    df = pd.read_csv(csv_path)
    conn = get_connection(include_database=True)
    cursor = conn.cursor()

    try:
        # Clear child-to-parent for idempotent reload
        cursor.execute("DELETE FROM retention_interventions")
        cursor.execute("DELETE FROM employees")
        cursor.execute("DELETE FROM job_roles")
        cursor.execute("DELETE FROM departments")

        # 1. Insert departments
        departments = sorted(df["Department"].unique().tolist())
        cursor.executemany(
            "INSERT INTO departments (department_name) VALUES (%s)",
            [(d,) for d in departments],
        )
        cursor.execute("SELECT department_id, department_name FROM departments")
        dept_map = {name: dept_id for dept_id, name in cursor.fetchall()}

        # 2. Insert job_roles
        roles = sorted(df["JobRole"].unique().tolist())
        cursor.executemany(
            "INSERT INTO job_roles (job_role_name) VALUES (%s)",
            [(role,) for role in roles],
        )
        cursor.execute("SELECT job_role_id, job_role_name FROM job_roles")
        role_map = {name: role_id for role_id, name in cursor.fetchall()}

        # 3. Insert employees
        insert_emp_sql = """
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
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
            )
        """
        emp_rows = [
            (
                int(r.EmployeeNumber),
                int(r.Age),
                str(r.Attrition),
                int(r.AttritionFlag),
                str(r.BusinessTravel),
                int(r.DailyRate),
                dept_map[str(r.Department)],
                int(r.DistanceFromHome),
                int(r.Education),
                str(r.EducationLabel),
                str(r.EducationField),
                int(r.EnvironmentSatisfaction),
                str(r.EnvironmentSatisfactionLabel),
                str(r.Gender),
                int(r.HourlyRate),
                int(r.JobInvolvement),
                str(r.JobInvolvementLabel),
                int(r.JobLevel),
                role_map[str(r.JobRole)],
                int(r.JobSatisfaction),
                str(r.JobSatisfactionLabel),
                str(r.MaritalStatus),
                int(r.MonthlyIncome),
                int(r.MonthlyRate),
                int(r.NumCompaniesWorked),
                str(r.OverTime),
                int(r.OverTimeFlag),
                int(r.PercentSalaryHike),
                int(r.PerformanceRating),
                str(r.PerformanceRatingLabel),
                int(r.RelationshipSatisfaction),
                str(r.RelationshipSatisfactionLabel),
                int(r.StockOptionLevel),
                int(r.TotalWorkingYears),
                int(r.TrainingTimesLastYear),
                int(r.WorkLifeBalance),
                str(r.WorkLifeBalanceLabel),
                int(r.YearsAtCompany),
                int(r.YearsInCurrentRole),
                int(r.YearsSinceLastPromotion),
                int(r.YearsWithCurrManager),
                str(r.AgeGroup),
                str(r.IncomeBand),
                str(r.TenureBand),
            )
            for r in df.itertuples(index=False)
        ]
        cursor.executemany(insert_emp_sql, emp_rows)

        # 4. Seed retention interventions
        intervention_rows = [
            (role_map[role], priority, action, owner)
            for role, priority, action, owner in INTERVENTION_PROGRAMS
            if role in role_map
        ]
        cursor.executemany(
            """
            INSERT INTO retention_interventions
                (job_role_id, risk_priority, recommended_action, program_owner)
            VALUES (%s, %s, %s, %s)
            """,
            intervention_rows,
        )

        conn.commit()
        return {
            "departments": len(departments),
            "job_roles": len(role_map),
            "employees": len(emp_rows),
            "retention_interventions": len(intervention_rows),
        }
    finally:
        cursor.close()
        conn.close()


def run_query(sql: str, params: tuple[Any, ...] | None = None) -> pd.DataFrame:
    """Execute a SELECT query and return results as a pandas DataFrame."""
    conn = get_connection(include_database=True)
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(sql, params or ())
        rows = cursor.fetchall()
        return pd.DataFrame(rows)
    finally:
        cursor.close()
        conn.close()


def setup_and_verify_database() -> dict[str, Any]:
    """Run schema creation, CSV load, views, stored procedures, and verification queries."""
    status = check_connection()
    if not status["connected"]:
        return {"status": "blocked", "connection": status}

    create_stmts = execute_sql_file(SQL_DIR / "create_tables.sql", include_database=False)
    load_counts = load_cleaned_data_to_mysql()
    view_stmts = execute_sql_file(SQL_DIR / "views.sql", include_database=True)
    proc_stmts = execute_sql_file(SQL_DIR / "stored_procedures.sql", include_database=True)

    dept_summary = run_query("SELECT * FROM vw_department_attrition_summary")
    return {
        "status": "success",
        "connection": status,
        "statements_executed": {
            "create_tables": create_stmts,
            "views": view_stmts,
            "stored_procedures": proc_stmts,
        },
        "loaded_counts": load_counts,
        "department_view_preview": dept_summary.to_dict(orient="records"),
    }


if __name__ == "__main__":
    result = setup_and_verify_database()
    if result["status"] != "success":
        print("MySQL setup skipped/blocked:", result["connection"]["reason"])
        print("SQL scripts are ready in:", SQL_DIR)
    else:
        print("MySQL setup succeeded:", result["loaded_counts"])
        print("Department summary view:")
        print(pd.DataFrame(result["department_view_preview"]).to_string(index=False))
