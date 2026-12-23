"""Data loading, forecasting models and tests shared by the analysis scripts."""
import itertools
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
DATA, RESULTS = ROOT / "data", ROOT / "results"
RESULTS.mkdir(exist_ok=True)
YEARS = range(2019, 2027)          # years of the model comparison
MODELS = ["Year-ahead statistical model", "Holt-Winters", "Year-ahead statistical model averaged with official"]
# Month in which each official document was issued (the 2025 Outlook was issued in December 2024).
ISSUE = {2019: "2019-04", 2020: "2020-03", 2021: "2021-04", 2022: "2022-04",
         2023: "2023-04", 2024: "2024-01", 2025: "2024-12", 2026: "2026-02"}


def month(text):
    return pd.Timestamp(text + "-01")


def back(t, months):
    return t - pd.DateOffset(months=months)


def load(nov_2017=None, high_2019=False, plan_2025=False, conflicts=False, lower_2024_inputs=0.0):
    """Return actual peaks (scored), model inputs and official forecasts as monthly series.

    The two unpublished peaks of 2024 are estimated for the model inputs only and are never scored.
    """
    a = pd.read_csv(DATA / "monthly_system_peak_2016_2026.csv").set_index("month")
    actual, inputs = a.system_peak_MW.copy(), a.model_input_MW.copy()
    inputs[["2024-09", "2024-11"]] -= lower_2024_inputs
    if nov_2017:
        actual["2017-11"] = inputs["2017-11"] = nov_2017
    d = pd.read_csv(DATA / "official_monthly_forecasts_2017_2026.csv")
    use = d.main_series.copy()
    if high_2019:
        use = (use & (d.year != 2019)) | ((d.year == 2019) & (d.case == "high"))
    if plan_2025:
        use = (use & (d.year != 2025)) | ((d.year == 2025) & (d.issuer == "Supply Plan"))
    official = d[use].set_index("month").forecast_MW.sort_index().copy()
    if conflicts:
        for r in pd.read_csv(DATA / "conflicting_official_values.csv").itertuples():
            for s in ([official] if r.quantity == "forecast" else [actual, inputs]):
                s[r.month] = r.value_MW
    for s in (actual, inputs, official):
        s.index = pd.to_datetime(s.index + "-01")
    return actual, inputs, official


def growth(h):
    """Mean of the last three months over the mean of the same months one year earlier."""
    return h.iloc[-3:].mean() / h.iloc[-15:-12].mean()


def holt_winters(h, n):
    """Exponential smoothing with an additive damped trend and an additive seasonal pattern."""
    return ExponentialSmoothing(np.asarray(h, float), trend="add", damped_trend=True, seasonal="add", seasonal_periods=12,
                                initialization_method="estimated").fit().forecast(n)


def add_averages(P):
    P["Year-ahead statistical model"] = (P["Naive with growth"] + P["Holt-Winters"]) / 2
    P["Year-ahead statistical model averaged with official"] = (P["Year-ahead statistical model"] + P["Official"]) / 2
    return P


def year_ahead(inputs, official):
    """Forecasts made once a year with data up to 31 December of the preceding year."""
    out = []
    for y in YEARS:
        h = inputs[: month(f"{y-1}-12")]
        m = pd.date_range(f"{y}-01-01", periods=12, freq="MS")
        naive = h.iloc[-12:].to_numpy()
        out.append(pd.DataFrame({"Official": official[m], "Seasonal naive": naive, "Naive with growth": naive * growth(h),
                                 "Holt-Winters": holt_winters(h, 12)}, index=m))
    return add_averages(pd.concat(out))


def in_year(inputs, official):
    """Official forecast times one plus the mean of its last (up to) three known relative errors of the same year."""
    f = official[(official.index.year >= 2019) & (official.index.month >= 4)]
    error = inputs.reindex(official.index) / official - 1
    factor = [1 + error[month(f"{t.year}-01"): back(t, 3)].iloc[-3:].mean() for t in f.index]
    return pd.DataFrame({"Official": f, "In-year correction": f * factor})


def statistical(inputs, t, h=3):
    """Naive with growth and Holt-Winters for month t, with peaks known h months before."""
    x = inputs[: back(t, h)]
    return x[back(t, 12)] * growth(x), holt_winters(x, h)[-1]


def hybrid(inputs, official, h=3):
    """Proposed hybrid: average of the official forecast and the statistical forecast refitted every month."""
    t = [m for m in official.index if m.year >= 2019 and back(m, h) <= inputs.index[-1]]
    s = pd.DataFrame([statistical(inputs, m, h) for m in t], index=t).mean(axis=1)
    return pd.DataFrame({"Official": official[t], "Proposed hybrid": (official[t] + s) / 2, "Updated statistical part": s})


def sign_flip_p(d):
    """Exact two-sided sign-flip test of a zero mean."""
    d = np.asarray(d, float)
    return float(np.mean([abs((d * s).mean()) >= abs(d.mean()) - 1e-12 for s in itertools.product((1, -1), repeat=len(d))]))


def holm(p):
    out, m = {}, 0.0
    for i, k in enumerate(sorted(p, key=p.get)):
        m = max(m, min(1.0, p[k] * (len(p) - i)))
        out[k] = m
    return out


def score(P, actual, ref="Official"):
    """Accuracy of each column of P and the sign-flip test on its yearly differences in MAE from ref."""
    a = actual.reindex(P.index)
    P, a = P[a.notna()], a[a.notna()]
    E = P.sub(a, axis=0)
    by_year = E.abs().groupby(E.index.year).mean()
    rows = {}
    for c in P:
        d = by_year[c] - by_year[ref]
        rows[c] = {"months": len(P), "MAE_MW": E[c].abs().mean(), "MAPE_%": (E[c].abs() / a).mean() * 100, "bias_MW": E[c].mean(),
                   "change_%": (E[c].abs().mean() / E[ref].abs().mean() - 1) * 100,
                   "years_better": f"{(d < 0).sum()} of {len(d)}", "p": np.nan if c == ref else sign_flip_p(d)}
    return pd.DataFrame(rows).T, by_year


def level_share(e):
    """Share of the squared error caused by the mean error of each year."""
    g = e.groupby(e.index.year)
    return (g.size() * g.mean() ** 2).sum() / (e ** 2).sum()


def without(actual, months):
    """Copy of the actual peaks in which the given months are not scored."""
    a = actual.copy()
    a[a.index.isin(months)] = np.nan
    return a


def shedding():
    return [month(m) for m in pd.read_csv(DATA / "load_shedding_months.csv").month]


def save(table, name, title, decimals=3):
    t = table.copy()
    for c in t:
        if c not in ("years_better", "p"):
            t[c] = pd.to_numeric(t[c], errors="coerce").round(decimals) if pd.to_numeric(t[c], errors="coerce").notna().any() else t[c]
            if c.startswith("months"):
                t[c] = t[c].astype(int)
        elif c == "p":
            t[c] = pd.to_numeric(t[c]).round(3)
    t.to_csv(RESULTS / name)
    print(f"\n{title}\n{t.to_string()}")
