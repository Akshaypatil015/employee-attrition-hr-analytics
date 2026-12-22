-- 01_schema.sql
-- Purpose: Define the SQLite schema for the cleaned IBM HR Attrition dataset.
-- Constant columns (EmployeeCount, StandardHours, Over18) are excluded because
-- they carry no variance. Derived bands and binary flags are included for
-- straightforward SQL and Power BI reporting.

DROP TABLE IF EXISTS employees;

CREATE TABLE employees (
    Age                      INTEGER NOT NULL,
    Attrition                TEXT    NOT NULL CHECK (Attrition IN ('Yes', 'No')),
    BusinessTravel           TEXT    NOT NULL,
    DailyRate                INTEGER NOT NULL,
    Department               TEXT    NOT NULL,
    DistanceFromHome         INTEGER NOT NULL,
    Education                INTEGER NOT NULL,
    EducationField           TEXT    NOT NULL,
    EmployeeNumber           INTEGER PRIMARY KEY,
    EnvironmentSatisfaction  INTEGER NOT NULL,
    Gender                   TEXT    NOT NULL,
    HourlyRate               INTEGER NOT NULL,
    JobInvolvement           INTEGER NOT NULL,
    JobLevel                 INTEGER NOT NULL,
    JobRole                  TEXT    NOT NULL,
    JobSatisfaction          INTEGER NOT NULL,
    MaritalStatus            TEXT    NOT NULL,
    MonthlyIncome            INTEGER NOT NULL,
    MonthlyRate              INTEGER NOT NULL,
    NumCompaniesWorked       INTEGER NOT NULL,
    OverTime                 TEXT    NOT NULL CHECK (OverTime IN ('Yes', 'No')),
    PercentSalaryHike        INTEGER NOT NULL,
    PerformanceRating        INTEGER NOT NULL,
    RelationshipSatisfaction INTEGER NOT NULL,
    StockOptionLevel         INTEGER NOT NULL,
    TotalWorkingYears        INTEGER NOT NULL,
    TrainingTimesLastYear    INTEGER NOT NULL,
    WorkLifeBalance          INTEGER NOT NULL,
    YearsAtCompany           INTEGER NOT NULL,
    YearsInCurrentRole       INTEGER NOT NULL,
    YearsSinceLastPromotion  INTEGER NOT NULL,
    YearsWithCurrManager     INTEGER NOT NULL,
    AttritionFlag            INTEGER NOT NULL CHECK (AttritionFlag IN (0, 1)),
    OverTimeFlag             INTEGER NOT NULL CHECK (OverTimeFlag IN (0, 1)),
    AgeGroup                 TEXT    NOT NULL,
    IncomeBand               TEXT    NOT NULL,
    TenureBand               TEXT    NOT NULL,
    WorkLifeBalanceLabel     TEXT    NOT NULL,
    JobSatisfactionLabel     TEXT    NOT NULL,
    HighRiskFlag             INTEGER NOT NULL CHECK (HighRiskFlag IN (0, 1))
);
