-- 05_rank_job_roles.sql
-- Purpose: Rank job roles from highest to lowest attrition risk using a CTE and RANK().
-- Also shows average monthly income and average tenure per role for business context.

WITH role_metrics AS (
    SELECT
        JobRole,
        Department,
        COUNT(*) AS total_employees,
        SUM(AttritionFlag) AS attrition_count,
        ROUND(100.0 * SUM(AttritionFlag) / COUNT(*), 2) AS attrition_rate_pct,
        ROUND(AVG(MonthlyIncome), 2) AS avg_monthly_income,
        ROUND(AVG(YearsAtCompany), 2) AS avg_years_at_company
    FROM employees
    GROUP BY JobRole, Department
)
SELECT
    RANK() OVER (ORDER BY attrition_rate_pct DESC) AS risk_rank,
    JobRole,
    Department,
    total_employees,
    attrition_count,
    attrition_rate_pct,
    avg_monthly_income,
    avg_years_at_company
FROM role_metrics
ORDER BY risk_rank, attrition_count DESC;
