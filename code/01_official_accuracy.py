"""Accuracy and bias of the official forecasts (Sections 5.1 and 5.2, Tables 1 and 2)."""
import itertools

import numpy as np
import pandas as pd

from common import DATA, level_share, load, save, shedding, sign_flip_p, without


def describe(e, a):
    return {"months": len(e), "MAE_MW": e.abs().mean(), "MAPE_%": (e.abs() / a).mean() * 100, "bias_MW": e.mean(),
            "months_too_low": int((e < 0).sum()), "level_share_%": level_share(e) * 100}


def monthly():
    actual, inputs, official = load()
    plan = load(plan_2025=True)[2]
    e, ep = (official - actual).dropna(), (plan - actual).dropna()
    rows = {str(y): describe(v, actual[v.index]) for y, v in e.groupby(e.index.year)}
    rows["All"] = describe(e, actual[e.index])
    rows["2025 Supply Plan"] = describe(ep["2025"], actual[ep["2025"].index])
    rows["All with 2025 Supply Plan"] = describe(ep, actual[ep.index])
    save(pd.DataFrame(rows).T, "table_1_monthly_accuracy.csv", "TABLE 1")

    share = (e.abs() / actual[e.index]) * 100
    print(f"\nwithin 5 %: {(share <= 5).sum()}; above 10 %: {(share > 10).sum()}; too high: {(e > 0).sum()}; too low: {(e < 0).sum()}")
    for name, o in (("Energy Outlook for 2025", e), ("Supply Plan for 2025", ep)):
        b = o.groupby(o.index.year).mean()
        print(f"yearly bias with the {name}: too high in {(b > 0).sum()} of {len(b)} years, p = {sign_flip_p(b):.3f}")
    rng = np.random.default_rng(1)
    mixed = [level_share(pd.Series(rng.permutation(e.values), index=e.index)) for _ in range(5000)]
    print(f"level share if the months were unrelated: {np.mean(mixed) * 100:.0f} %")
    for y in (2020, 2025):
        i = e.index[e.index.year == y]
        last = inputs[i - pd.DateOffset(years=1)].mean()
        print(f"{y}: growth of the mean peak, forecast {100 * (official[i].mean() / last - 1):.1f} %, actual {100 * (actual[i].mean() / last - 1):.1f} %")

    y2 = without(actual, shedding())
    for name, o in (("main series", official), ("2025 Supply Plan", plan)):
        s = (o - y2).dropna()
        d, b = describe(s, y2[s.index]), s.groupby(s.index.year).mean()
        print(f"load shedding months removed, {name}: {d['months']} months, MAPE {d['MAPE_%']:.2f} %, bias {d['bias_MW']:+.1f} MW, p = {sign_flip_p(b):.3f}")


def permutation_p(a):
    """Exact permutation test of the mean of 2011 to 2016 against that of 2017 to 2025."""
    diff = a[:6].mean() - a[6:].mean()
    sets = itertools.combinations(range(len(a)), 6)
    return np.mean([abs(a[list(k)].mean() - np.delete(a, list(k)).mean()) >= abs(diff) - 1e-12 for k in sets])


def annual():
    d = pd.read_csv(DATA / "official_annual_forecasts_2011_2025.csv").set_index("year")
    history = pd.read_csv(DATA / "annual_peak_2000_2024.csv").set_index("year").system_peak_MW
    peak = pd.concat([history.loc[:2010], d.actual_MW]).astype(float)
    # Benchmark: the peak of the previous year increased by the average growth of the five years before.
    bench = pd.Series({y: peak[y - 1] * (peak[y - 1] / peak[y - 6]) ** 0.2 for y in d.index})
    err = pd.DataFrame({"official_error_%": (d.forecast_MW / d.actual_MW - 1) * 100, "benchmark_error_%": (bench / d.actual_MW - 1) * 100})
    save(d[["forecast_MW", "actual_MW"]].join(err), "table_2_annual_accuracy.csv", "TABLE 2", 1)
    a = err.abs()
    o, b = a["official_error_%"], a["benchmark_error_%"]
    print(f"\nofficial: {o[:6].mean():.1f} % in 2011 to 2016, {o[6:].mean():.1f} % in 2017 to 2025, p = {permutation_p(o.to_numpy()):.3f}")
    print(f"all years: official {o.mean():.1f} %, benchmark {b.mean():.1f} %, p = {sign_flip_p(b - o):.3f}")
    print(f"2017 to 2025: official {o[6:].mean():.1f} %, benchmark {b[6:].mean():.1f} %, p = {sign_flip_p((b - o)[6:]):.3f}")
    low = o.copy()
    low[2015] = abs(2300 / d.actual_MW[2015] - 1) * 100
    print(f"lowest 2015 figure of the Outlook text: {low[:6].mean():.1f} % in 2011 to 2016, p = {permutation_p(low.to_numpy()):.3f}")


if __name__ == "__main__":
    monthly()
    annual()
