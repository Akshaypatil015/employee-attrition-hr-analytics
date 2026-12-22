# Power BI DAX Measures

These measures are written for the `hr_employees_powerbi` table exported by `src/export_for_powerbi.py`.
In Power BI Desktop, create a blank table called `_Measures` (Home → Enter Data) to keep all KPIs organized in one place.

---

## Core KPI Measures

### Total Employees
```dax
Total Employees =
COUNTROWS ( hr_employees_powerbi )
```

### Attrition Count
```dax
Attrition Count =
CALCULATE (
    COUNTROWS ( hr_employees_powerbi ),
    hr_employees_powerbi[Attrition] = "Yes"
)
```

### Retained Employees
```dax
Retained Employees =
[Total Employees] - [Attrition Count]
```

### Attrition Rate %
Format this measure as **Percentage** with 1 decimal place (`0.0%`).
```dax
Attrition Rate % =
DIVIDE ( [Attrition Count], [Total Employees], 0 )
```

---

## Workforce & Compensation Measures

### Avg Income
Format as **Currency** (`$#,##0`).
```dax
Avg Income =
AVERAGE ( hr_employees_powerbi[MonthlyIncome] )
```

### Avg Income (Leavers)
```dax
Avg Income (Leavers) =
CALCULATE (
    AVERAGE ( hr_employees_powerbi[MonthlyIncome] ),
    hr_employees_powerbi[Attrition] = "Yes"
)
```

### Avg Income (Stayers)
```dax
Avg Income (Stayers) =
CALCULATE (
    AVERAGE ( hr_employees_powerbi[MonthlyIncome] ),
    hr_employees_powerbi[Attrition] = "No"
)
```

### Avg Tenure
Format as **Decimal Number** with 2 decimal places (`0.00`).
```dax
Avg Tenure =
AVERAGE ( hr_employees_powerbi[YearsAtCompany] )
```

### Overtime Rate %
Format as **Percentage** with 1 decimal place (`0.0%`).
```dax
Overtime Rate % =
DIVIDE (
    CALCULATE (
        COUNTROWS ( hr_employees_powerbi ),
        hr_employees_powerbi[OverTime] = "Yes"
    ),
    [Total Employees],
    0
)
```

---

## High-Risk Profile Measures

### High-Risk Count
Counts employees who work overtime, earn under `$3,000/month`, and have `0–3 years` of tenure.
```dax
High-Risk Count =
CALCULATE (
    COUNTROWS ( hr_employees_powerbi ),
    hr_employees_powerbi[HighRiskFlag] = 1
)
```

### High-Risk Attrition Rate %
Format as **Percentage** with 1 decimal place (`0.0%`).
```dax
High-Risk Attrition Rate % =
DIVIDE (
    CALCULATE (
        COUNTROWS ( hr_employees_powerbi ),
        hr_employees_powerbi[HighRiskFlag] = 1,
        hr_employees_powerbi[Attrition] = "Yes"
    ),
    [High-Risk Count],
    0
)
```

### High-Risk Share of All Leavers %
```dax
High-Risk Share of All Leavers % =
DIVIDE (
    CALCULATE (
        COUNTROWS ( hr_employees_powerbi ),
        hr_employees_powerbi[HighRiskFlag] = 1,
        hr_employees_powerbi[Attrition] = "Yes"
    ),
    [Attrition Count],
    0
)
```
