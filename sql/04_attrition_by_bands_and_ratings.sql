-- 04_attrition_by_bands_and_ratings.sql
-- Purpose: Break down attrition count and rate (%) across engineered bands and survey ratings:
-- IncomeBand, TenureBand, AgeGroup, WorkLifeBalanceLabel, and JobSatisfactionLabel.

SELECT
    'IncomeBand' AS dimension,
    IncomeBand AS category,
    COUNT(*) AS total_employees,
    SUM(AttritionFlag) AS attrition_count,
    ROUND(100.0 * SUM(AttritionFlag) / COUNT(*), 2) AS attrition_rate_pct
FROM employees
GROUP BY IncomeBand

UNION ALL

SELECT
    'TenureBand' AS dimension,
    TenureBand AS category,
    COUNT(*) AS total_employees,
    SUM(AttritionFlag) AS attrition_count,
    ROUND(100.0 * SUM(AttritionFlag) / COUNT(*), 2) AS attrition_rate_pct
FROM employees
GROUP BY TenureBand

UNION ALL

SELECT
    'AgeGroup' AS dimension,
    AgeGroup AS category,
    COUNT(*) AS total_employees,
    SUM(AttritionFlag) AS attrition_count,
    ROUND(100.0 * SUM(AttritionFlag) / COUNT(*), 2) AS attrition_rate_pct
FROM employees
GROUP BY AgeGroup

UNION ALL

SELECT
    'WorkLifeBalance' AS dimension,
    WorkLifeBalanceLabel AS category,
    COUNT(*) AS total_employees,
    SUM(AttritionFlag) AS attrition_count,
    ROUND(100.0 * SUM(AttritionFlag) / COUNT(*), 2) AS attrition_rate_pct
FROM employees
GROUP BY WorkLifeBalanceLabel

UNION ALL

SELECT
    'JobSatisfaction' AS dimension,
    JobSatisfactionLabel AS category,
    COUNT(*) AS total_employees,
    SUM(AttritionFlag) AS attrition_count,
    ROUND(100.0 * SUM(AttritionFlag) / COUNT(*), 2) AS attrition_rate_pct
FROM employees
GROUP BY JobSatisfactionLabel

ORDER BY dimension, attrition_rate_pct DESC;
