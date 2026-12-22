# Employee Attrition & HR Analytics

An end-to-end, portfolio-ready Data Analytics project analyzing employee turnover drivers using **SQL (SQLite)**, **Python (Pandas, SciPy, scikit-learn, Matplotlib, Seaborn)**, and **Power BI preparation assets**.

---

## 1. Business Problem

High employee attrition increases recruiting costs, slows team productivity, and erodes institutional knowledge. This project answers three core HR questions:
1. **What is the overall attrition rate**, and which roles, departments, and demographic bands experience the highest turnover?
2. **Which workplace factors** (overtime, compensation, tenure, travel, work-life balance, job satisfaction) are *statistically associated* with attrition?
3. **Who belongs in the highest-risk employee segment**, and what targeted retention actions should HR prioritize?

---

## 2. Dataset Source

- **Dataset**: IBM HR Analytics Employee Attrition & Performance (`WA_Fn-UseC_-HR-Employee-Attrition.csv`)
- **Public Mirror Used**: https://raw.githubusercontent.com/AIOmarRehan/hr-analytics-dashboard/main/WA_Fn-UseC_-HR-Employee-Attrition.csv
- **Size**: 1,470 rows × 35 original columns (0 nulls, 0 duplicates)
- **Target**: `Attrition` (`Yes`: 237 / 16.12%, `No`: 1,233 / 83.88%)

> **Note on Data Lineage**: Constant columns (`EmployeeCount`, `Over18`, `StandardHours`) are dropped during cleaning because they carry zero variance. `EmployeeNumber` is retained in SQLite for record traceability but excluded from modeling.

---

## 3. Project Structure

```text
employee-attrition-hr-analytics/
├── .github/workflows/ci.yml        # GitHub Actions CI running pytest
├── data/
│   ├── raw/                        # Original WA_Fn-UseC_-HR-Employee-Attrition.csv
│   └── processed/                  # Cleaned CSV & generated SQLite DB
├── sql/
│   ├── 01_schema.sql               # SQLite table definition with constraints
│   ├── 02_overall_attrition.sql    # Headline count and attrition %
│   ├── 03_attrition_by_category.sql
│   ├── 04_attrition_by_bands_and_ratings.sql
│   ├── 05_rank_job_roles.sql       # CTE + RANK() highest-risk roles
│   ├── 06_income_tenure_leavers_vs_stayers.sql
│   └── 07_high_risk_profile.sql    # OT + low income + short tenure segment
├── src/
│   ├── load_clean.py               # Validation, cleaning, feature engineering, SQLite load
│   ├── run_sql.py                  # Executes all analytical SQL files
│   ├── stats_tests.py              # Chi-square, Welch t-test, LogReg, PNG charts
│   └── export_for_powerbi.py       # Exports sorted Power BI CSV tables
├── notebooks/
│   └── analysis.ipynb              # Narrative walkthrough with outputs & charts
├── powerbi/
│   ├── dax_measures.md             # Ready-to-paste DAX KPIs
│   ├── dashboard_spec.md           # 3-page layout, slicers, drill-through, palette
│   ├── hr_employees_powerbi.csv    # Employee-level BI dataset
│   └── job_role_summary_powerbi.csv
├── outputs/
│   ├── findings.md                 # Full results, sanity check, recommendations
│   └── *.png                       # 6 labeled analytical charts
├── tests/
│   └── test_clean.py               # 8 pytest unit tests for cleaning logic
├── requirements.txt
└── .gitignore
```

---

## 4. Methodology

1. **Data Validation & Cleaning (`src/load_clean.py`)**: Verified schema, trimmed text whitespace, checked duplicates (0) and nulls (0), dropped 3 constant columns, encoded `AttritionFlag` and `OverTimeFlag` (1/0), engineered `AgeGroup`, `IncomeBand`, `TenureBand`, rating labels, and `HighRiskFlag`, and loaded the result into SQLite (`data/processed/hr_analytics.db`).
2. **SQL Analysis (`sql/02–07_*.sql`, `src/run_sql.py`)**: Answered core HR KPI, segmentation, window-function ranking (`CTE` + `RANK()`), leavers-vs-stayers, and high-risk profile questions directly inside SQLite.
3. **Statistical Testing (`src/stats_tests.py`)**: Ran Chi-square tests of independence (with Cramér's V and expected-count assumption checks), Welch's two-sample t-test (with Cohen's d and Levene's variance check), and a standardized logistic regression to rank attrition drivers by odds ratio at $\alpha = 0.05$.
4. **Visualization & BI Prep (`outputs/*.png`, `powerbi/`)**: Exported 6 color-consistent PNG charts plus Power BI-ready CSVs with explicit sort keys, DAX measures, and a 3-page dashboard build specification.

---

## 5. Key Findings

See [outputs/findings.md](outputs/findings.md) for the complete breakdown and statistical tables.

- **Overall attrition**: **16.12%** (**237** leavers out of **1,470** employees).
- **Overtime effect**: **30.53%** attrition for overtime staff (127/416) vs **10.44%** for non-overtime staff (110/1,054) — $\chi^2 = 87.56$, $p = 8.16 \times 10^{-21}$, Cramér's V = **0.244** (Logistic Regression OR = **4.89**).
- **Highest-risk job role**: **Sales Representative** at **39.76%** (33/83), followed by **Laboratory Technician** (**23.94%**, 62/259) and **Human Resources** (**23.08%**, 12/52).
- **Compensation & tenure gap**: Leavers earned **$4,787.09/month** on average vs **$6,832.74/month** for stayers (Welch $t = -7.48$, $p = 4.43 \times 10^{-13}$, Cohen's $d = -0.48$) and stayed **5.13 years** vs **7.37 years**.
- **High-risk profile**: Employees with **OverTime = Yes**, **MonthlyIncome < $3,000**, and **0–3 years tenure** represent just **64 employees** (4.35% of staff) but suffered **65.63%** attrition (42 leavers — **17.7%** of all company turnover).

---

## 6. How to Run

From inside `employee-attrition-hr-analytics/`:

```bash
# 1. Create and activate a virtual environment (optional, recommended)
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the end-to-end pipeline
python src/load_clean.py
python src/run_sql.py
python src/stats_tests.py
python src/export_for_powerbi.py

# 4. Run unit tests
pytest -v
```

---

## 7. Tech Stack

- **Data & Stats**: Python, Pandas, NumPy, SciPy, scikit-learn
- **Database & Querying**: SQLite, SQL (CTEs, `RANK()` window functions, `UNION ALL`, `CASE WHEN`)
- **Visualization**: Matplotlib, Seaborn
- **BI Reporting**: Power BI Desktop prep (CSV exports, DAX measures, dashboard spec)
- **Quality & Automation**: pytest, GitHub Actions CI, Jupyter Notebook

---

## 8. Limitations

- **Observational / cross-sectional data**: Because this is a static, survey-style snapshot (not a randomized experiment or longitudinal panel), findings show **correlation and association, not causation**.
- **Class imbalance & sample size**: Certain sub-segments (e.g., `Human Resources` Manager: 11 rows; high-risk profile: 64 rows) are small, so percentages can shift noticeably with just a few employees.
- **Unobserved factors**: External job market conditions, manager coaching quality, commute time beyond distance, and qualitative exit-interview reasons are not captured.

---

## 9. Resume Bullets (Based on Verified Results)

- Analyzed **1,470** IBM HR employee records using **Python (Pandas, SciPy)** and **SQLite** to diagnose drivers of **16.12% overall attrition (237 leavers)**, engineering reusable cleaning scripts backed by **8 pytest unit tests** and GitHub Actions CI.
- Identified **overtime** as the strongest attrition driver via **SQL segmentation** and **Chi-square / Logistic Regression** testing (**30.53% vs 10.44%** turnover; $\chi^2 = 87.56, p < 0.001$, Cramér's V = **0.244**, OR = **4.89**).
- Uncovered a **64-employee high-risk profile** (overtime + income <$3k + tenure 0–3 yrs) with **65.63% attrition** (accounting for **17.7%** of all leavers) and ranked **Sales Representative** highest among roles (**39.76%**) using SQL **CTEs and `RANK()`**.
- Built an interactive **Power BI** reporting package (cleaned exports, **12 DAX measures**, 3-page layout spec with drill-through) and **6 publication-ready charts** translating statistical gaps (leavers avg **$4,787 vs $6,833/mo**, Welch $p < 0.001$) into 3 retention recommendations.
