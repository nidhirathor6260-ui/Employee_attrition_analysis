# Employee Attrition Analysis — Business Insights & Evidence

**Dataset:** IBM HR Analytics Employee Attrition & Performance (`employee_attrition_cleaned.csv`, $N = 1,470$ employees)  
**Overall Attrition Rate:** **16.12%** (`237` employees left vs. `1,233` stayed)

> **Analytical Note:** Statistical tests use non-parametric Mann-Whitney U tests for continuous/ordinal comparisons (stayed vs. left) and Chi-square tests with Cramér's $V$ for categorical associations. Correlation and group differences indicate statistical association—not direct causation.

---

## 1. Overtime Is the Single Strongest Operational Attrition Signal
- **Insight:** Employees who work overtime leave at nearly **3 times the rate** of employees who do not. Over half of all departures in the company come from the overtime group.
- **Evidence:**
  - `OverTime = Yes`: **30.53%** attrition (`127` left out of `416`)
  - `OverTime = No`: **10.44%** attrition (`110` left out of `1,054`)
  - Statistical test: $\chi^2 = 87.56, p < 0.0001$, Cramér's $V = 0.2441$ (highest among all categorical factors); Pearson $r = 0.2461$.
- **HR Action:** Audit overtime distribution by team, cap sustained overtime hours, and add staffing or workload automation in high-overtime units.

## 2. Sales and HR Departments Experience Above-Average Turnover
- **Insight:** Sales has the highest attrition rate among departments, while Research & Development has the lowest rate but the highest absolute headcount loss due to its size.
- **Evidence:**
  - `Sales`: **20.63%** (`92 / 446`)
  - `Human Resources`: **19.05%** (`12 / 63`)
  - `Research & Development`: **13.84%** (`133 / 961`)
  - Statistical test: $\chi^2 = 10.80, p = 0.0045$.
- **HR Action:** Prioritize targeted retention interventions in Sales (quota pressure/compensation) and R&D junior technical roles (volume impact).

## 3. Sales Representatives Face Nearly 40% Attrition, Followed by Lab Technicians
- **Insight:** Turnover is heavily concentrated in specific entry- and mid-level operational roles rather than leadership positions.
- **Evidence:**
  - `Sales Representative`: **39.76%** (`33 / 83`)
  - `Laboratory Technician`: **23.94%** (`62 / 259`)
  - `Human Resources`: **23.08%** (`12 / 52`)
  - `Sales Executive`: **17.48%** (`57 / 326`)
  - `Research Scientist`: **16.10%** (`47 / 292`)
  - `Research Director` & `Manager`: **2.50%** (`2 / 80`) and **4.90%** (`5 / 102`)
  - Statistical test: $\chi^2 = 86.19, p < 0.0001$, Cramér's $V = 0.2421$.
- **HR Action:** Redesign onboarding, commission structure, and career-progression ladders for Sales Representatives and Laboratory Technicians.

## 4. Early-Career Employees (Ages 18–25) Leave at More Than Double the Company Rate
- **Insight:** Younger employees are substantially more mobile and far more likely to leave than mid-career colleagues.
- **Evidence:**
  - `18–25`: **35.77%** (`44 / 123`)
  - `26–35`: **19.14%** (`116 / 606`)
  - `36–45`: **9.19%** (`43 / 468`)
  - `46–55`: **11.50%** (`26 / 226`)
  - `56+`: **17.02%** (`8 / 47`)
  - Median age of leavers is **32.0 years** (mean `33.61`) vs. **36.0 years** (mean `37.56`) for stayers (Mann-Whitney $p < 0.0001$).
- **HR Action:** Build structured early-career mentorship, clearer 12–24 month promotion milestones, and skill-development tracks for staff under 30.

## 5. The First Two Years of Tenure Represent the Highest Exit Window
- **Insight:** Nearly **3 in 10** employees with 0–2 years at the company leave, after which retention stabilizes sharply.
- **Evidence:**
  - `0–2 yrs`: **29.82%** (`102 / 342`) — accounts for `43.0%` of all `237` departures
  - `3–5 yrs`: **13.82%** (`60 / 434`)
  - `6–10 yrs`: **12.28%** (`55 / 448`)
  - `11–20 yrs`: **6.67%** (`12 / 180`)
  - Median tenure at company: **3.0 years** (mean `5.13`) for leavers vs. **6.0 years** (mean `7.37`) for stayers (Mann-Whitney $p < 0.0001$).
- **HR Action:** Strengthen 30/60/90-day onboarding check-ins and first-year manager coaching (`YearsWithCurrManager` also shows $p < 0.0001$: median `2.0` vs. `3.0` yrs).

## 6. Low Monthly Income Drives Attrition Far More Than Annual Hike Percentages
- **Insight:** Employees in the lowest monthly income tier leave at over 3 times the rate of high earners, whereas percentage salary hikes barely differ between stayers and leavers.
- **Evidence:**
  - `Low (<3k)`: **28.61%** (`113 / 395`)
  - `Lower-Mid (3k-5k)`: **14.12%** (`50 / 354`)
  - `Upper-Mid (5k-10k)`: **11.14%** (`49 / 440`)
  - `High (10k+)`: **8.90%** (`25 / 281`)
  - Median `MonthlyIncome`: **\$3,202** (mean `\$4,787.09`) for leavers vs. **\$5,204** (mean `\$6,832.74`) for stayers (Mann-Whitney $p < 0.0001$).
  - `PercentSalaryHike`: Median `14.0%` for both groups (mean `15.10%` vs. `15.23%`, $p = 0.3655$ — not significant).
- **HR Action:** Benchmark entry-level base compensation against market rates rather than relying solely on uniform annual percentage raises.

## 7. Employees Without Stock Options Leave at More Than Double the Rate of Those With Equity
- **Insight:** Equity/stock participation is strongly associated with lower turnover across the workforce.
- **Evidence:**
  - `StockOptionLevel = 0`: **24.41%** (`154 / 631`)
  - `StockOptionLevel = 1`: **9.40%** (`56 / 596`)
  - `StockOptionLevel = 2`: **7.59%** (`12 / 158`)
  - `StockOptionLevel = 3`: **17.65%** (`15 / 85`)
  - Mann-Whitney test: $p < 0.0001$.
- **HR Action:** Evaluate extending modest stock option grants or long-term retention bonuses to high-potential early-career staff currently at level 0.

## 8. Low Job Satisfaction and Poor Work Environment Double Exit Risk
- **Insight:** Employees reporting "Low" satisfaction with either their job or workplace environment leave at roughly twice the rate of highly satisfied peers.
- **Evidence:**
  - `JobSatisfaction = Low`: **22.84%** (`66 / 289`) vs. `Very High`: **11.33%** (`52 / 459`) ($\chi^2 = 17.51, p = 0.000556$).
  - `EnvironmentSatisfaction = Low`: **25.35%** (`72 / 284`) vs. `Very High`: **13.45%** (`60 / 446`) ($\chi^2 = 22.50, p = 0.000051$).
- **HR Action:** Conduct quarterly pulse surveys to flag low-satisfaction teams early and address manager support, tooling, and workspace friction.

## 9. Poor Work-Life Balance ("Bad") Triggers 31.25% Attrition
- **Insight:** Employees who rate their work-life balance as "Bad" experience nearly double the company-wide attrition rate.
- **Evidence:**
  - `Bad` (1): **31.25%** (`25 / 80`)
  - `Good` (2): **16.86%** (`58 / 344`)
  - `Better` (3): **14.22%** (`127 / 893`)
  - `Best` (4): **17.65%** (`27 / 153`)
  - Statistical test: $\chi^2 = 16.33, p = 0.000973$.
- **HR Action:** Combine overtime tracking with workload rebalancing and flexible scheduling options for employees reporting poor work-life balance.

## 10. Frequent Business Travel Triples Attrition Compared to Non-Travel Roles
- **Insight:** High travel frequency places sustained strain on employees and correlates with significantly higher turnover.
- **Evidence:**
  - `Travel_Frequently`: **24.91%** (`69 / 277`)
  - `Travel_Rarely`: **14.96%** (`156 / 1,043`)
  - `Non-Travel`: **8.00%** (`12 / 150`)
  - Statistical test: $\chi^2 = 24.18, p = 0.000006$.
- **HR Action:** Rotate heavy-travel client assignments, offer travel recovery days, or substitute remote client check-ins where feasible.

## 11. Single Marital Status & Longer Commutes Correlate with Higher Mobility
- **Insight:** Single employees leave at more than double the rate of married or divorced peers, and leavers tend to live farther from the office.
- **Evidence:**
  - `MaritalStatus`: `Single` = **25.53%** (`120 / 470`), `Married` = **12.48%** (`84 / 673`), `Divorced` = **10.09%** (`33 / 327`) ($\chi^2 = 46.16, p < 0.0001$).
  - `DistanceFromHome`: Leavers average **10.63 miles** (median `9.0`) vs. **8.92 miles** (median `7.0`) for stayers (Mann-Whitney $p = 0.0024$).
- **HR Action:** Offer hybrid work arrangements or commuter stipends for staff living >10 miles from work, especially younger/single early-career employees.

## 12. Gender Differences in Attrition Are Not Statistically Significant
- **Insight:** Although male employees show a slightly higher raw attrition percentage than female employees, the gap is statistically indistinguishable from random variation.
- **Evidence:**
  - `Male`: **17.01%** (`150 / 882`)
  - `Female`: **14.80%** (`87 / 588`)
  - Statistical test: $\chi^2 = 1.12, p = 0.2906$, Cramér's $V = 0.0276$.
- **HR Action:** Focus retention budgets on statistically proven drivers—overtime, role-specific burnout, early-tenure onboarding, and entry-level pay—rather than gender-segmented policies.
