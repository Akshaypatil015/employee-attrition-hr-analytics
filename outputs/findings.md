# Employee Attrition & HR Analytics — Key Findings

**Dataset**: IBM HR Analytics Employee Attrition & Performance (`WA_Fn-UseC_-HR-Employee-Attrition.csv`)  
**Source URL**: https://raw.githubusercontent.com/AIOmarRehan/hr-analytics-dashboard/main/WA_Fn-UseC_-HR-Employee-Attrition.csv  
**Records Analyzed**: 1,470 employees (0 duplicates, 0 missing values; 3 constant columns dropped: `EmployeeCount`, `Over18`, `StandardHours`)  
**Significance Level**: $\alpha = 0.05$

---

## 1. Headline Numbers

| Metric | Value |
|---|---|
| Total Employees | **1,470** |
| Employees Who Left (`Attrition = Yes`) | **237** |
| Employees Who Stayed (`Attrition = No`) | **1,233** |
| Overall Attrition Rate | **16.12%** |
| Avg Monthly Income — Leavers vs Stayers | **$4,787.09** vs **$6,832.74** (−$2,045.65 gap) |
| Avg Tenure at Company — Leavers vs Stayers | **5.13 yrs** vs **7.37 yrs** (−2.24 yrs gap) |
| Overtime Share — Leavers vs Stayers | **53.59%** vs **23.44%** |

---

## 2. Sanity Check Against Resume Claims

| Claim | Computed Value | Match? |
|---|---|---|
| 1,470 records | **1,470** records | Exact match |
| 16.1% attrition | **16.12%** (rounds to 16.1%) | Exact match |
| 237 leavers | **237** leavers | Exact match |
| Overtime ~31% vs ~10% | **30.53%** (127/416) vs **10.44%** (110/1,054) | Exact match |
| Sales Representative highest among roles | **Sales Representative: 39.76%** (33/83) | Exact match |

All 5 resume claims align with the real computed values from the dataset.

---

## 3. Top Attrition Drivers

1. **Overtime is the strongest single driver**: Employees working overtime left at **30.53%** (127/416) compared to **10.44%** (110/1,054) for non-overtime employees — nearly **3× higher**.
2. **Job role concentration**: Attrition varies sharply across roles:
   - **Sales Representative**: **39.76%** (33/83, avg income $2,626.00, avg tenure 2.92 yrs)
   - **Laboratory Technician**: **23.94%** (62/259, avg income $3,237.17, avg tenure 5.02 yrs)
   - **Human Resources**: **23.08%** (12/52, avg income $4,235.75, avg tenure 5.33 yrs)
   - **Research Director**: **2.50%** (2/80, avg income $16,033.55, avg tenure 10.94 yrs)
   - **Manager (overall)**: **4.90%** (5/102 across all departments)
3. **Low income and early tenure amplify risk**:
   - **Low (<$3k/month)**: **28.61%** attrition (113/395) vs **8.90%** (25/281) for **$10k+**.
   - **0–1 year tenure**: **34.88%** attrition (75/215) vs **8.13%** (20/246) for **10+ years**.
   - **Age 18–25**: **35.77%** attrition (44/123) vs **9.19%** (43/468) for ages **36–45**.
4. **High-risk employee profile (OverTime + <$3k + 0–3 yrs tenure)**:
   - Only **64 employees** (4.35% of the workforce) fall into this segment, yet **42 left** — a **65.63%** attrition rate (accounting for **17.7%** of all company leavers), compared to **13.87%** (195/1,406) for all other employees.
5. **Other notable categorical signals**:
   - **Travel frequency**: `Travel_Frequently` = **24.91%** vs `Travel_Rarely` = **14.96%** vs `Non-Travel` = **8.00%**.
   - **Marital status**: `Single` = **25.53%** vs `Married` = **12.48%** vs `Divorced` = **10.09%**.
   - **Work-life balance**: `1 - Bad` = **31.25%** vs `3 - Better` = **14.22%**.
   - **Job satisfaction**: `1 - Low` = **22.84%** vs `4 - Very High` = **11.33%**.

---

## 4. Statistical Hypothesis Tests ($\alpha = 0.05$)

| Test | Statistic | p-value | Effect Size | Assumptions | Decision |
|---|---|---|---|---|---|
| Chi-square: `Attrition` vs `OverTime` | $\chi^2 = 87.5643$ (df = 1) | `8.16e-21` | Cramér's V = **0.2441** (small) | Min expected = 67.07 ≥ 5 (Met) | **Reject $H_0$** |
| Welch t-test: `MonthlyIncome` (Leavers vs Stayers) | $t = -7.4826$ | `4.43e-13` | Cohen's d = **−0.4791** (small) | Levene p = `1.18e-04` → Welch used | **Reject $H_0$** |
| Chi-square: `Attrition` vs `Department` | $\chi^2 = 10.7960$ (df = 2) | `4.53e-03` | Cramér's V = **0.0857** (negligible) | Min expected = 10.16 ≥ 5 (Met) | **Reject $H_0$** |
| Chi-square: `Attrition` vs `JobRole` | $\chi^2 = 86.1903$ (df = 8) | `2.75e-15` | Cramér's V = **0.2421** (small) | Min expected = 8.38 ≥ 5 (Met) | **Reject $H_0$** |

### Multivariate Check: Logistic Regression Odds Ratios (Top 6)

Holding all other model variables constant (numeric features standardized to 1 SD):

| Feature | Coefficient | Odds Ratio | Interpretation |
|---|---:|---:|---|
| `OverTime_Yes` | +1.5871 | **4.89** | Working overtime multiplies attrition odds by ~4.9× |
| `BusinessTravel_Travel_Frequently` | +1.2969 | **3.66** | Frequent travel vs Non-Travel increases odds ~3.7× |
| `MaritalStatus_Single` | +1.1186 | **3.06** | Single vs Divorced increases odds ~3.1× |
| `Department_Research & Development` | −0.5995 | **0.55** | Lower attrition odds vs Human Resources baseline |
| `JobSatisfaction` (per 1 SD) | −0.3966 | **0.67** | Higher satisfaction lowers attrition odds by ~33% |
| `MonthlyIncome` (per 1 SD) | −0.3955 | **0.67** | Higher pay lowers attrition odds by ~33% |

> **Important**: Because this is a cross-sectional survey-style dataset, these tests demonstrate **statistical association, not causation**.

---

## 5. Three Actionable HR Retention Recommendations

1. **Cap and rebalance overtime in high-burnout roles first.**  
   Overtime employees leave at **30.53%** vs **10.44%** (OR = 4.89). Audit workload distribution and introduce scheduling limits, flex-time, or temporary staffing support specifically for **Sales Representatives** (39.76% attrition) and **Laboratory Technicians** (23.94% attrition). Track overtime hours alongside monthly exit surveys to measure impact.
2. **Redesign onboarding and compensation checkpoints for the first 3 years.**  
   Employees earning under **$3,000/month** leave at **28.61%**, and **0–1 year tenure** leaves at **34.88%**. Combined with overtime, that 64-person segment has a **65.63%** attrition rate. Implement structured 6-month and 12-month career/pay reviews, mentor pairing, and transparent promotion milestones for entry-level staff.
3. **Target frequent-travel and low-satisfaction cohorts with pulse checks.**  
   Frequent travelers leave at **24.91%** (vs **8.00%** non-travelers), and employees with `1 - Bad` work-life balance leave at **31.25%**. Offer remote/hybrid recovery days after heavy travel weeks, run quarterly pulse surveys focusing on `JobSatisfaction` and `EnvironmentSatisfaction`, and intervene early when scores drop to 1.
