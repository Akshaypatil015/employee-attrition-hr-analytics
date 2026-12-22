-- 06_income_tenure_leavers_vs_stayers.sql
-- Purpose: Compare average (and min/max) MonthlyIncome and YearsAtCompany
-- between employees who left (Attrition = 'Yes') and those who stayed ('No').

SELECT
    Attrition,
    COUNT(*) AS employee_count,
    ROUND(AVG(MonthlyIncome), 2) AS avg_monthly_income,
    MIN(MonthlyIncome) AS min_monthly_income,
    MAX(MonthlyIncome) AS max_monthly_income,
    ROUND(AVG(YearsAtCompany), 2) AS avg_years_at_company,
    ROUND(AVG(Age), 2) AS avg_age,
    ROUND(AVG(TotalWorkingYears), 2) AS avg_total_working_years,
    ROUND(100.0 * SUM(OverTimeFlag) / COUNT(*), 2) AS overtime_pct
FROM employees
GROUP BY Attrition
ORDER BY Attrition DESC;
