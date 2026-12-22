-- 02_overall_attrition.sql
-- Purpose: Calculate headline employee count, leavers, stayers, and overall attrition rate (%).

SELECT
    COUNT(*) AS total_employees,
    SUM(AttritionFlag) AS attrition_count,
    COUNT(*) - SUM(AttritionFlag) AS retained_count,
    ROUND(100.0 * SUM(AttritionFlag) / COUNT(*), 2) AS attrition_rate_pct
FROM employees;
