# Power BI Dashboard Specification

A practical blueprint to build the **Employee Attrition & HR Analytics** report in Power BI Desktop in **1–2 hours** using the exported CSVs in `powerbi/`.

---

## 1. Data Loading & Sorting Setup

1. Open Power BI Desktop → **Get Data → Text/CSV**.
2. Load `powerbi/hr_employees_powerbi.csv` (rename table to `hr_employees_powerbi`).
3. Optionally load `powerbi/job_role_summary_powerbi.csv` for quick reference benchmarks.
4. Set **Sort by Column** on band columns so charts appear in logical order (not alphabetical):
   - `AgeGroup` → sort by `AgeGroupSort`
   - `IncomeBand` → sort by `IncomeBandSort`
   - `TenureBand` → sort by `TenureBandSort`
   - `WorkLifeBalanceLabel` → sort by `WorkLifeBalance`
   - `JobSatisfactionLabel` → sort by `JobSatisfaction`
5. Create a blank table named `_Measures` and paste the DAX formulas from `dax_measures.md`.

---

## 2. Color Palette & Typography

Keep the design clean, accessible, and consistent with the Python charts:

| Role | Color Name | Hex |
|---|---|---|
| Primary / Retained / Neutral Bars | Deep Steel Blue | `#1F4E78` |
| Attrition / High-Risk Highlight | Muted Crimson | `#C0392B` |
| Benchmark Line / Secondary Text | Slate Gray | `#7F8C8D` |
| Page Canvas Background | Off-White | `#F7F9FB` |
| Card / Visual Background | White | `#FFFFFF` |
| Subtle Gridlines / Borders | Light Gray | `#E5E9F0` |

- **Font**: `Segoe UI` (native to Power BI, crisp at small sizes).
- **Header size**: 18 pt bold; KPI values: 24–28 pt bold; labels: 9–10 pt.

---

## 3. Global Slicers (Top Filter Bar or Synced Left Rail)

Sync these slicers across all 3 pages (**View → Sync slicers**):
1. `Department` (Dropdown / Tile)
2. `OverTime` (Button slicer: All / Yes / No)
3. `Gender` (Dropdown)
4. `AgeGroup` (Dropdown)
5. `RiskSegment` (Button slicer: High-Risk Profile / Other Employees)

---

## 4. Page-by-Page Layout

### Page 1: Executive Overview
**Audience**: HR Director / Leadership  
**Goal**: Answer *"How big is attrition, and where should we focus first?"*

- **Top KPI Row (5 Card visuals)**
  - `Total Employees`
  - `Attrition Count`
  - `Attrition Rate %` (accent in `#C0392B`)
  - `Avg Income`
  - `Avg Tenure`
- **Main Visuals (2×2 grid)**
  1. **Clustered Column Chart**: Attrition Rate % by `OverTime` (add constant line for overall average).
  2. **Horizontal Bar Chart**: Attrition Rate % by `JobRole` (sorted descending; conditional formatting in `#C0392B` if above overall avg).
  3. **Donut Chart**: Headcount split by `Department` (with `Attrition Rate %` in tooltip).
  4. **Clustered Column Chart**: Attrition Rate % by `IncomeBand`.

### Page 2: Drivers & Risk Segmentation
**Audience**: HR Business Partners / People Analytics  
**Goal**: Explore tenure, satisfaction, travel, and the high-risk employee profile.

- **Top Banner KPI Row (3 Cards)**
  - `High-Risk Count`
  - `High-Risk Attrition Rate %`
  - `High-Risk Share of All Leavers %`
- **Main Visuals (2×2 grid)**
  1. **Column Chart**: Attrition Rate % by `TenureBand` (highlights early-tenure spike).
  2. **Column Chart**: Attrition Rate % by `WorkLifeBalanceLabel`.
  3. **Bar Chart**: Attrition Rate % by `BusinessTravel` and `MaritalStatus` (use small multiples or stacked bar).
  4. **Scatter Plot**: `MonthlyIncome` (X) vs `YearsAtCompany` (Y), legend = `Attrition`, size = `TotalWorkingYears` (shows low-income / low-tenure cluster).

### Page 3: Employee Detail & Drill-Through
**Audience**: HR Managers investigating specific teams or roles.  
**Goal**: Inspect individual employee rows driving a segment's attrition rate.

- **Drill-Through Setup**: Add `Department`, `JobRole`, and `OverTime` to the **Drill through** well so users can right-click any bar on Pages 1–2 and jump straight to the matching employees.
- **Main Visual**: **Table / Matrix**
  - Columns: `EmployeeNumber`, `Department`, `JobRole`, `OverTime`, `MonthlyIncome`, `YearsAtCompany`, `Age`, `WorkLifeBalanceLabel`, `JobSatisfactionLabel`, `RiskSegment`, `Attrition`.
  - Conditional formatting: highlight `Attrition = "Yes"` rows in soft crimson tint and `RiskSegment = "High-Risk Profile"` with a warning icon.
- **Summary Strip**: Mini KPI cards showing filtered `Total Employees`, `Attrition Count`, and `Attrition Rate %`.

---

## 5. Build Checklist (~90 minutes)
- [ ] Import CSV and verify column types (`MonthlyIncome` = Whole Number, `YearsAtCompany` = Whole Number).
- [ ] Apply **Sort by Column** on `AgeGroup`, `IncomeBand`, `TenureBand`, `WorkLifeBalanceLabel`, `JobSatisfactionLabel`.
- [ ] Paste DAX measures into `_Measures` and apply formatting (`0.0%`, `$#,##0`).
- [ ] Build Pages 1, 2, and 3 and sync global slicers.
- [ ] Test drill-through from `Sales Representative` bar on Page 1 → Page 3.
- [ ] Export a PDF or screenshot of your finished dashboard for your portfolio README.
