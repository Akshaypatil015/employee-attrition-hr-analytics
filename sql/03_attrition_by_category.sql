-- 03_attrition_by_category.sql
-- Purpose: Break down attrition count and rate (%) across key categorical dimensions:
-- Department, JobRole, OverTime, MaritalStatus, and BusinessTravel.
-- Uses UNION ALL with a dimension column so one query produces a tidy comparison table.

SELECT
    'Department' AS dimension,
    Department AS category,
    COUNT(*) AS total_employees,
    SUM(AttritionFlag) AS attrition_count,
    ROUND(100.0 * SUM(AttritionFlag) / COUNT(*), 2) AS attrition_rate_pct
FROM employees
GROUP BY Department

UNION ALL

SELECT
    'JobRole' AS dimension,
    JobRole AS category,
    COUNT(*) AS total_employees,
    SUM(AttritionFlag) AS attrition_count,
    ROUND(100.0 * SUM(AttritionFlag) / COUNT(*), 2) AS attrition_rate_pct
FROM employees
GROUP BY JobRole

UNION ALL

SELECT
    'OverTime' AS dimension,
    OverTime AS category,
    COUNT(*) AS total_employees,
    SUM(AttritionFlag) AS attrition_count,
    ROUND(100.0 * SUM(AttritionFlag) / COUNT(*), 2) AS attrition_rate_pct
FROM employees
GROUP BY OverTime

UNION ALL

SELECT
    'MaritalStatus' AS dimension,
    MaritalStatus AS category,
    COUNT(*) AS total_employees,
    SUM(AttritionFlag) AS attrition_count,
    ROUND(100.0 * SUM(AttritionFlag) / COUNT(*), 2) AS attrition_rate_pct
FROM employees
GROUP BY MaritalStatus

UNION ALL

SELECT
    'BusinessTravel' AS dimension,
    BusinessTravel AS category,
    COUNT(*) AS total_employees,
    SUM(AttritionFlag) AS attrition_count,
    ROUND(100.0 * SUM(AttritionFlag) / COUNT(*), 2) AS attrition_rate_pct
FROM employees
GROUP BY BusinessTravel

ORDER BY dimension, attrition_rate_pct DESC;
