"""Proposed hybrid forecast, updated every month (Sections 5.5 and 5.6, Table 4, Supplementary Section S6)."""
import numpy as np
import pandas as pd
from statsmodels.tsa.forecasting.theta import ThetaModel

from common import ISSUE, RESULTS, YEARS, holm, hybrid, load, month, save, score, shedding, without, year_ahead


def theta(inputs):
    """Theta forecasts made once a year with data up to 31 December."""
    out = []
    for y in YEARS:
        f = ThetaModel(inputs[: month(f"{y-1}-12")].asfreq("MS"), period=12).fit().forecast(12)
        out.append(pd.Series(np.asarray(f), index=pd.date_range(f"{y}-01-01", periods=12, freq="MS")))
    return pd.concat(out)


def main_results(actual, P, H):
    T, Y = score(H, actual)
    save(T, "table_4_hybrid.csv", "TABLE 4")
    once = P.loc[H.index, "Year-ahead statistical model averaged with official"]
    save(Y.assign(**{"Hybrid set once a year": score(H.assign(once=once), actual)[1].once}), "figure_3_error_by_year.csv", "ERROR BY YEAR", 1)
    print("\nHolm-corrected p:", {k: round(v, 3) for k, v in holm(T.p.dropna().to_dict()).items()})
    for ref, name in ((once, "the hybrid set once a year"), (H["Updated statistical part"], "its statistical part alone")):
        r = score(pd.DataFrame({"ref": ref, "hybrid": H["Proposed hybrid"]}), actual, "ref")[0].loc["hybrid"]
        print(f"hybrid against {name}: {r['change_%']:+.1f} %, {r.years_better}, p = {r.p:.3f}")
    E = H[["Official", "Proposed hybrid"]].sub(actual, axis=0).dropna()
    level = E.groupby(E.index.year).transform("mean")
    a, b = (level ** 2).sum(), ((E - level) ** 2).sum()
    print(f"squared error: yearly level {100 * (a.iloc[1] / a.iloc[0] - 1):+.0f} %, within the year {100 * (b.iloc[1] / b.iloc[0] - 1):+.0f} %")
    within = (E.abs().div(actual[E.index], axis=0) <= 0.05).sum()
    print(f"closer than the official forecast in {(E.iloc[:, 1].abs() < E.iloc[:, 0].abs()).sum()} of {len(E)} months; within 5 %: hybrid {within.iloc[1]}, official {within.iloc[0]}")
    t = month("2025-12")
    print(f"December 2025: {H.loc[t].round(0).astype(int).to_dict()}, actual {actual[t]:.0f}")


def checks(actual, inputs, official, H):
    rows = {}

    def add(name, F, a):
        T = score(F[["Official", "Proposed hybrid", "Updated statistical part"]], a)[0]
        r = T.loc["Proposed hybrid"]
        rows[name] = {"months": r.months, "official_MAE_MW": T.MAE_MW["Official"], "hybrid_MAE_MW": r.MAE_MW, "change_%": r["change_%"],
                      "years_better": r.years_better, "p": r.p, "statistical_part_change_%": T["change_%"]["Updated statistical part"]}

    add("Main analysis, three months ahead", H, actual)
    add("Publication delay of one month", hybrid(inputs, official, 4), actual)
    plan = load(plan_2025=True)[2][H.index]
    add("2025 Supply Plan", H.assign(**{"Official": plan, "Proposed hybrid": (plan + H["Updated statistical part"]) / 2}), actual)
    add("Load shedding months removed", H, without(actual, shedding()))
    add("Only months after issue", H, without(actual, [t for t in actual.index if t.year in ISSUE and t <= month(ISSUE[t.year])]))
    add("April to December only", H, without(actual, actual.index[actual.index.month <= 3]))
    for y in YEARS:
        add(f"Without {y}", H, without(actual, actual.index[actual.index.year == y]))
    for h in (1, 2, 5, 6):
        add(f"{h} month{'s' if h > 1 else ''} ahead", hybrid(inputs, official, h), actual)
    save(pd.DataFrame(rows).T, "table_S6_hybrid_checks.csv", "TABLE S6", 1)


if __name__ == "__main__":
    actual, inputs, official = load()
    P, H = year_ahead(inputs, official), hybrid(inputs, official)
    four = (P["Official"] + P["Naive with growth"] + P["Holt-Winters"] + theta(inputs)) / 4
    H["Year-ahead average of four forecasts"] = four[H.index]
    H.assign(Actual=actual).round(3).to_csv(RESULTS / "forecasts_hybrid.csv", index_label="month")
    main_results(actual, P, H)
    checks(actual, inputs, official, H)
