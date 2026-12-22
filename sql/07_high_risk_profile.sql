-- 07_high_risk_profile.sql
-- Purpose: Isolate the high-risk employee segment combining:
--   1. OverTime = 'Yes'
--   2. Low income band ('Low (<3k)', i.e. MonthlyIncome <= 3000)
--   3. Short tenure ('0-1 yr' or '2-3 yrs', i.e. YearsAtCompany <= 3)
-- Compares this segment's attrition rate against the rest of the workforce.

WITH segmented AS (
    SELECT
        CASE
            WHEN OverTime = 'Yes'
             AND IncomeBand = 'Low (<3k)'
             AND TenureBand IN ('0-1 yr', '2-3 yrs')
            THEN 'High-Risk Profile (OT + <3k + 0-3 yrs)'
            ELSE 'All Other Employees'
        END AS risk_segment,
        AttritionFlag,
        MonthlyIncome,
        YearsAtCompany
    FROM employees
)
SELECT
    risk_segment,
    COUNT(*) AS total_employees,
    SUM(AttritionFlag) AS attrition_count,
    ROUND(100.0 * SUM(AttritionFlag) / COUNT(*), 2) AS attrition_rate_pct,
    ROUND(AVG(MonthlyIncome), 2) AS avg_monthly_income,
    ROUND(AVG(YearsAtCompany), 2) AS avg_years_at_company
FROM segmented
GROUP BY risk_segment
ORDER BY attrition_rate_pct DESC;
