# Updated hybrid forecast (rules fixed 2026-12-20, before it was run)
Why: the year-ahead models and the official forecast are set once a year, and 59 % of the squared official error is the level of the year.
This analysis was designed after the results of DESIGN.md were known, so it is a new proposal tested on the same years, not a locked test.

## Models (3 months ahead, 2019 to 2026, all 91 scored months, refitted every month with actual peaks up to the origin)
- S (statistical part): equal average of naive with growth and Holt-Winters, as in DESIGN.md. Nothing retuned.
- **H1, PROPOSED: equal average of the official forecast and S.**
- H2: S alone.
- H3 (year-ahead, set once a year): equal average of the official forecast, naive with growth, Holt-Winters and the Theta method.
Only these three are run. Equal weights only, no weight is estimated.

## Rule
Same as DESIGN.md: MAE at least 5 % lower than the official forecast AND exact sign-flip p < 0.05 on the 8 yearly differences. Holm over H1 to H3.
H1 is also compared with the year-ahead average of S and official (is updating useful?) and with H2 (is the official part useful?).

## Checks on H1 (reported whatever the result)
One extra month of publication delay; 2025 Supply Plan; each year left out; shortage months removed; only months after the official document was issued;
horizons of 1, 2, 4, 5 and 6 months; future values altered to prove that no later data are used.
