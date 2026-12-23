# Added analyses (rules fixed 2026-12-20, before any of them was run)
DESIGN.md is unchanged. These analyses address the limitations of the paper. Each is run once and reported whatever the result.

A. **Annual record, 2011 to 2025 (15 years).** Forecast and actual annual system peak. 2011 to 2016: Energy Commission Outlooks (high side where the
   low side is the Ghana peak; midpoint where a range is given for the system peak; summary table value, as quoted by the next edition). 2017 to 2025: Supply Plans.
   2010 is left out because its forecasts are conditional on VALCO. Benchmark: last year's actual peak x compound growth of the five years before.
   Same rule: at least 5 % lower mean absolute percentage error AND exact sign-flip p < 0.05. Bias: sign-flip on yearly % errors.
   Change over time: 2011-2016 against 2017-2025, exact permutation test on absolute % errors.
B. **Equal information, 2019 to 2026.** Models refitted in the month M of each official document with actual peaks up to month M-2 (one month of publication delay);
   only months after M are scored. M: Apr 2019, Mar 2020, Apr 2021, Apr 2022, Apr 2023, Jan 2024, Dec 2024 (for 2025), Feb 2026. Same models and rule as Question 2.
C. **Shortage months removed.** All months named in official documents: Feb and Mar 2017; Feb, Sep and Nov 2018; Jan to Mar 2020; Jan to Jun 2024. Questions 1 and 2 repeated.
D. **2016 added to the monthly record.** The 2016 monthly forecasts are printed in the 2017 Supply Plan (p. 18). Question 1 repeated with 2016.

After the run two follow-up checks were made: B2 and B3 (why the result at the issue date differs) and A2 (other 2015 figures in the Outlook text).
