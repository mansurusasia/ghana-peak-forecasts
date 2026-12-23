# Design (LOCKED 2026-12-19): Ghana's official monthly peak forecasts

Locked before any model was fitted to peak demand. Changes after this point are added below as dated amendments.
Already seen when locking: the official forecasts' own errors (Question 1) and the pilot on SUPPLY at 3 months ahead.

## Aim
To assess the accuracy of Ghana's official monthly peak demand forecasts and whether simple and transparent methods can improve them.

## Data
- Forecasts: `data/ghana/official_peak_forecasts_2017_2026.csv`, ten years. Main series: Supply Plan base case 2017 to 2020, Energy
  Outlook 2021 to 2026 (the 2021 and 2022 Outlooks repeat the Supply Plan). Reported separately: the 2019 high case and the 2025 Supply Plan,
  whose file is dated June 2025, so it cannot be shown to be a year-ahead forecast.
- Actual: monthly system (coincident) peak, 2016-01 to 2026-09. September and November 2024 are not published and are never scored;
  as model inputs only they are Ghana peak + export (3,553 and 3,675 MW). November 2017: bulletin 2,122.1 MW (main),
  Supply Plan 2,192.15 MW (robustness).
- Information date for yearly forecasts: 31 December of the year before. Most official documents are dated later
  (March 2018, April 2019, March 2020, April 2021 to 2023, January 2024, December 2024, February 2026), which favours the official forecast.

## Question 1: how accurate and biased? (descriptive, 2017 to 2026, 115 months)
MAE, MAPE, bias, months too low, miss of the annual peak, and the split of squared error into yearly level and monthly shape.

## Question 2: would simple models have done better? (1 to 12 months ahead, 2019 to 2026, 8 years, 91 scored months)
At least 36 months of history before the first forecast.
- Primary: equal average of (a) last year's value x recent growth (last 3 months over the same 3 months a year earlier) and
  (b) Holt-Winters (additive trend, damped, additive season).
- Also reported: (a), (b), seasonal naive, and the average of the primary model and the official forecast.
- "More accurate" = MAE at least 5 % lower than the official forecast AND exact two-sided sign-flip test on the 8 yearly
  MAE differences p < 0.05. Anything else is reported as "not shown".
- The Energy Commission says it used Holt-Winters for 2026, so that year compares similar methods.

## Question 3: does correcting the forecast during the year help? (3 months ahead, 2019 to 2026, targets April to December)
No error of the current plan is known earlier than January, so January to March targets are excluded (67 scored months).
- Primary: official forecast x (1 + mean of the last 3 known errors of the current plan; 1 or 2 errors for April and May).
- Same decision rule as Question 2, against the uncorrected official forecast.
- Also reported: targets July to December only, when every plan had certainly been issued.
- Secondary and exploratory: ST-AFC on the official forecast, rule penalty 30, no half-life, k = 3, no tuning, terms fixed at the
  first test origin, learning from 2017 onwards, scored 2022 to 2026 (40 months) against both the official forecast and the primary
  correction. It is presented as useful only if it beats the primary correction by at least 5 %.

## Robustness
November 2017 value; 2019 high case in place of the base case; 2025 Supply Plan in place of the Outlook; leaving out each year in turn.

## Limits to state
Few forecast years; shortages hide true demand (load shedding reported in February 2017, September and November 2018); peaks for January
to July 2016 are labelled "peak load" only; publication delay of actual peaks ignored.
