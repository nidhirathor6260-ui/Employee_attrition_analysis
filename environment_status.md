# Environment Status Report

**Inspection Date:** 2026-12-08  
**Operating System:** Windows  
**Project Directory:** `C:\Users\Nidhi Rathor\.gemini\antigravity\scratch\employee-attrition-analysis`

---

## 1. Python & Package Environment

- **Python:** `3.14.7` (`C:\Users\Nidhi Rathor\AppData\Local\Python\pythoncore-3.14-64\python.exe`)
- **pip:** `26.2.1`

### Installed Python Packages

| Package | Import / Metadata Name | Status | Version |
|---|---|---|---|
| Pandas | `pandas` | Installed | `3.1.0` |
| NumPy | `numpy` | Installed | `2.5.3` |
| Matplotlib | `matplotlib` | Installed | `3.11.2` |
| Seaborn | `seaborn` | Installed | `0.13.2` |
| Scikit-learn | `scikit-learn` (`sklearn`) | Installed | `1.9.1` |
| SciPy | `scipy` | Installed | `1.18.1` |
| Jupyter / Notebook | `jupyter` / `notebook` | Installed | `notebook 7.6.6`, `ipykernel 7.4.0`, `nbformat 5.11.1`, `nbconvert 7.17.2` |
| Plotly | `plotly` | Installed | `7.2.0` |
| Streamlit | `streamlit` | Installed | `1.68.0` |
| python-dotenv | `python-dotenv` | Installed | `1.2.4` |
| MySQL Connector | `mysql-connector-python` | Installed | `26.10.0` |
| OpenPyXL | `openpyxl` | Installed | `3.1.5` |
| Joblib | `joblib` | Installed | `1.6.0` |
| Pytest | `pytest` | Not Installed | N/A (Python built-in `unittest` is available for testing without extra installs) |

> **Action Required:** None for core packages. All required libraries, including `mysql-connector-python`, are already installed and will not be reinstalled.

---

## 2. MySQL Environment

- **MySQL Server CLI:** `C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe`
- **MySQL Server Version:** `8.0.46` (MySQL Community Server - GPL, Win64)
- **Windows Service (`MySQL80`):** `Running`
- **TCP Port `127.0.0.1:3306`:** Listening (`TcpTestSucceeded: True`)
- **Connection Status (without password):** `ERROR 1045 (28000): Access denied for user 'root'@'localhost' (using password: NO)` — MySQL server is running and properly secured with a password.
- **MySQL Workbench:** Installed (`C:\Program Files\MySQL\MySQL Workbench 8.0\MySQLWorkbench.exe`, Version `8.0.47`)

> **Action Required (for Phase 4):** To execute SQL scripts and load data into `employee_attrition_db`, local MySQL credentials will need to be configured in a gitignored `.env` file (or run manually in MySQL Workbench / MySQL CLI using your password).

---

## 3. Power BI Desktop

- **Status:** Installed via Microsoft Store
- **Package:** `Microsoft.MicrosoftPowerBIDesktop`
- **Version:** `2.159.883.0`
- **Install Location:** `C:\Program Files\WindowsApps\Microsoft.MicrosoftPowerBIDesktop_2.159.883.0_x64__8wekyb3d8bbwe`

> **Note:** Power BI Desktop `.pbix` files cannot be authored programmatically from scratch via CLI on Windows. In Phase 6, we will prepare analysis-ready CSV exports, MySQL reporting views, DAX measures, and a complete step-by-step Power BI Desktop build guide.

---

## 4. Git & GitHub Setup

- **Git:** `git version 2.52.0.windows.1`
- **Global `user.name`:** `Nidhi Rathor`
- **Global `user.email`:** `nidhirathor6260@gmail.com`
- **GitHub CLI (`gh`):** Not installed

> **Action Required (for Phase 8):** You will provide your new empty GitHub repository URL and approve before any `git push` is executed.

---

## 5. Dataset Availability

- **Status:** Found locally on disk
- **Source File:** `C:\Users\Nidhi Rathor\Downloads\archive\WA_Fn-UseC_-HR-Employee-Attrition.csv`
- **File Size:** `227,977` bytes
- **Verified Shape:** `1,470` rows × `35` columns
- **Target (`Attrition`) Distribution:** `No = 1,233`, `Yes = 237` (16.12% attrition rate)

> **Action Required:** Copy this verified CSV into `data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv` during Phase 2 (keeping raw data gitignored).
