# Factor writeup — Forensic Four

## Hypothesis (as locked at standup)

We hypothesize that the poverty rate in the City of Dallas is associated with Dallas homicide
clearance, in the **negative** direction (higher poverty, lower clearance).

## Data

Clearance: `reports/dallas_series.csv` (FBI UCR via Murder Accountability Project), years
1965–2025, FBI definition (cleared by arrest or exceptional means, can include prior-year cases).

Factor: Census Bureau ACS 1-year poverty rate (`B17001_002E` / `B17001_001E`) for Dallas city
(`state:48`, `place:19000`), fetched by `src/get_census.py` into `data/census_dallas.csv`.
ACS 1-year estimates exist from 2005 on, with no 2020 release (withdrawn by the Bureau).

After merging on year and dropping 2025 (partial year, see `src/series.py` `PARTIAL_YEAR`):
**19 rows, 2005–2024** for the primary model; **17 rows** for the lag-1 variant (2005 and 2021
have no prior-year poverty value to lag from).

## Result

clearance ~ factor: coef = +1.507, p = 0.046, R² = 0.214 (n = 19)
Lag-1 variant: coef = +1.521, p = 0.100, R² = 0.170 (n = 17)

**This is the opposite sign from what we pre-registered.** Higher poverty in a given year is
associated with a *higher*, not lower, clearance rate that same year (statistically significant
at p = 0.046), and the same positive direction holds, more weakly, for last year's poverty rate
(not significant at p = 0.100). We did not re-run the model with a different specification to
chase a result that matched our hypothesis; this is the pre-registered primary and lag-1 pair,
reported as found.

## Two named confounders

1. **Detective staffing / department resources.** Both poverty and clearance may move with the
   city's overall economic cycle and municipal budget, which also funds the Investigations
   bureau. If staffing rose during some of the same years poverty rose (e.g. budget increases
   funded by a growing tax base even as poverty persisted in parts of the city), that could
   produce a positive clearance–poverty correlation that has nothing to do with poverty itself.
2. **Case-mix and counting-rule changes over 2005–2024.** The FBI UCR program's shift toward
   NIBRS reporting, and any changes in how exceptional-means clearances are counted, happened
   over the same two decades as the ACS poverty series. A reporting change that raised measured
   clearance in some years would be picked up by this regression as if it were about poverty,
   because both series simply trend over the same calendar years.

## Verdict

Over 2005–2024, the Dallas poverty rate is **associated with** Dallas homicide clearance, but in
the positive direction, not the negative direction we pre-registered. We do not claim causation
because the window is short (19 non-consecutive years), the relationship is not robust in the
lag-1 variant (p = 0.100), and at least two confounders — department resources and reporting-rule
changes — plausibly drive both series independently of poverty.

## Cross-examination

The two strongest attacks received in cross-examination were:

1. **[SQUAD TO FILL IN: attack 1]** Our response: **[SQUAD TO FILL IN]**
2. **[SQUAD TO FILL IN: attack 2]** Our response: **[SQUAD TO FILL IN]**
