"""Simple models set once a year, the in-year correction and their checks
(Sections 5.3, 5.4 and 5.6, Table 3, Supplementary Sections S3 to S5)."""
import numpy as np
import pandas as pd

from common import DATA, ISSUE, MODELS, RESULTS, YEARS, add_averages, back, growth, holm, holt_winters, in_year, load, month, save, score, shedding, sign_flip_p, without, year_ahead


def at_issue_date(inputs, official):
    """Models refitted at the issue date with peaks up to two months before. Only later months are forecast."""
    out = []
    for y, m in ISSUE.items():
        m = month(m)
        h = inputs[: back(m, 2)]
        t = pd.date_range(max(m + pd.DateOffset(months=1), month(f"{y}-01")), f"{y}-12-01", freq="MS")
        naive = []
        for i in t:
            k = 1
            while i - pd.DateOffset(years=k) not in h.index:
                k += 1
            naive.append(h[i - pd.DateOffset(years=k)] * growth(h) ** k)
        n = (t[-1].to_period("M") - h.index[-1].to_period("M")).n
        out.append(pd.DataFrame({"Official": official[t], "Naive with growth": naive, "Holt-Winters": holt_winters(h, n)[-len(t):]}, index=t))
    return add_averages(pd.concat(out))


def november_only(inputs, official):
    """Year-ahead models with data up to November only."""
    out = []
    for y in YEARS:
        h = inputs[: month(f"{y-1}-11")]
        g = growth(h)
        t = pd.date_range(f"{y}-01-01", periods=12, freq="MS")
        base = np.r_[h.iloc[-11:].to_numpy(), h.iloc[-12] * g]
        out.append(pd.DataFrame({"Official": official[t], "Naive with growth": base * g, "Holt-Winters": holt_winters(h, 13)[1:]}, index=t))
    return add_averages(pd.concat(out))


def decomposition(h, n=12, m=12):
    """Classical multiplicative decomposition with a linear trend, after Abubakar et al. (2024)."""
    s = pd.Series(np.asarray(h, float))
    centred = s.rolling(m).mean().rolling(2).mean().shift(-m // 2)
    k = np.arange(len(s)) % m
    index = (s / centred).groupby(k).mean()
    index = index * m / index.sum()
    slope, level = np.polyfit(np.arange(len(s)), s / index.reindex(k).to_numpy(), 1)
    t = np.arange(len(s), len(s) + n)
    return (level + slope * t) * index.reindex(t % m).to_numpy()


def main_results(actual, P, C):
    T, Y = score(P, actual)
    save(T, "table_3_year_ahead_models.csv", "TABLE 3")
    save(Y, "table_S1_error_by_year.csv", "TABLE S1 (without the hybrid)", 1)
    print("\nHolm-corrected p:", {k: round(v, 3) for k, v in holm(T.p.dropna().to_dict()).items()})
    E = P.sub(actual, axis=0).dropna().abs()
    s, years, rng = E.groupby(E.index.year).sum(), list(YEARS), np.random.default_rng(1)
    draws = [rng.choice(years, 8) for _ in range(5000)]
    b = [100 * (s.loc[k, "Year-ahead statistical model"].sum() / s.loc[k, "Official"].sum() - 1) for k in draws]
    print(f"95 % interval for the change of the year-ahead statistical model: {np.percentile(b, 2.5):.0f} % to {np.percentile(b, 97.5):+.0f} %")
    d = Y["Year-ahead statistical model"] - Y["Official"]
    for cut in (20, 30):
        hit = np.mean([sign_flip_p(rng.normal(-cut / 100 * Y["Official"].mean(), d.std(), 8)) < 0.05 for _ in range(1000)])
        print(f"chance of detecting a true reduction of {cut} %: {hit * 100:.0f} %")
    for name, X in (("April to December", C), ("July to December", C[C.index.month >= 7]), ("without 2025", C[C.index.year != 2025])):
        r = score(X, actual)[0]
        print(f"in-year correction, {name}: {r.months.iloc[0]} months, MAE {r.MAE_MW.iloc[0]:.1f} to {r.MAE_MW.iloc[1]:.1f} MW, "
              f"{r['change_%'].iloc[1]:+.1f} %, {r.years_better.iloc[1]}, p = {r.p.iloc[1]:.3f}")
    loo = {c: [score(P[P.index.year != y], actual)[0].p[c] for y in YEARS] for c in MODELS[1:]}
    print("range of p when one year is left out:", {c: (round(min(v), 3), round(max(v), 3)) for c, v in loo.items()})


def issue_date(actual, P, inputs, official):
    Q = at_issue_date(inputs, official)
    now, before = score(Q, actual)[0], score(P.loc[Q.index, Q.columns], actual)[0]
    save(now.assign(MAE_with_data_to_31_December=before.MAE_MW), "table_S3_issue_date.csv", "TABLE S3")
    print("change of the year-ahead statistical model on the same months with data to 31 December: %.1f %%" % before["change_%"]["Year-ahead statistical model"])
    r = score(Q[Q.index.year != 2025], actual)[0].loc["Year-ahead statistical model"]
    print(f"without 2025: {r['change_%']:+.1f} %, p = {r.p:.3f}")


def alternative_data():
    c = pd.read_csv(DATA / "peak_components_2024_2026.csv")
    gap = (c.domestic_peak_MW + c.exports_at_peak_MW - c.system_peak_MW).mean()
    print(f"\ndomestic peak plus exports exceeds the system peak by {gap:.0f} MW on average")
    versions = {"Main analysis": {}, "November 2017 peak of 2,192 MW": {"nov_2017": 2192.15}, "2019 high case": {"high_2019": True},
                "2025 Supply Plan": {"plan_2025": True}, "Conflicting official values": {"conflicts": True},
                "2024 inputs lowered": {"lower_2024_inputs": gap}, "Data up to November only": {}, "Load shedding months removed": {}}
    rows = {}
    for name, kw in versions.items():
        actual, inputs, official = load(**kw)
        if name.startswith("Load"):
            actual = without(actual, shedding())
        P = november_only(inputs, official) if name.startswith("Data") else year_ahead(inputs, official)
        T = score(P, actual)[0].loc[MODELS]
        if not name.startswith("Data"):
            T = pd.concat([T, score(in_year(inputs, official), actual)[0].loc[["In-year correction"]]])
        rows[name] = {f"{c} {k}": v for c, r in T.iterrows() for k, v in (("change_%", r["change_%"]), ("p_value", r.p))}
    save(pd.DataFrame(rows).T, "table_S4_alternative_data.csv", "TABLE S4")


def other_method(actual, P, inputs):
    name = "Method of Abubakar et al. (2024)"
    Q = P.copy()
    Q[name] = np.concatenate([decomposition(inputs[: month(f"{y-1}-12")]) for y in YEARS])
    save(score(Q, actual, name)[0].loc[[name, "Official", *MODELS]], "table_S5_other_method.csv", "TABLE S5")
    quarters = [np.asarray(inputs[: month(f"{y-1}-12")]).reshape(-1, 3).mean(1) for y in YEARS]
    Q[name] = np.concatenate([np.repeat(decomposition(q, 4, 4), 3) for q in quarters])
    print(f"version with quarterly averages: MAE {score(Q, actual)[0].MAE_MW[name]:.1f} MW")


def neuro_fuzzy(actual, C):
    """Scores the saved forecasts of the exploratory neuro-fuzzy correction (Supplementary Section S3)."""
    f = pd.read_csv(DATA / "neuro_fuzzy_forecasts_2022_2026.csv").set_index("month").neuro_fuzzy_forecast_MW
    f.index = pd.to_datetime(f.index + "-01")
    X = C.loc[f.index].assign(**{"Neuro-fuzzy correction": f})
    save(score(X, actual, "In-year correction")[0], "section_S3_neuro_fuzzy.csv", "SECTION S3, main analysis")


if __name__ == "__main__":
    actual, inputs, official = load()
    P, C = year_ahead(inputs, official), in_year(inputs, official)
    P.assign(Actual=actual).round(3).to_csv(RESULTS / "forecasts_year_ahead.csv", index_label="month")
    C.assign(Actual=actual).round(3).to_csv(RESULTS / "forecasts_in_year.csv", index_label="month")
    main_results(actual, P, C)
    issue_date(actual, P, inputs, official)
    alternative_data()
    other_method(actual, P, inputs)
    neuro_fuzzy(actual, C)
