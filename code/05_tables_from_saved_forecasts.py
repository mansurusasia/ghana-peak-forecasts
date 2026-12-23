"""Tables 3 and 4 calculated from the forecasts used in the paper, without fitting any model (a few seconds)."""
import pandas as pd

from common import ROOT, save, score


def read(name):
    d = pd.read_csv(ROOT / "paper_forecasts" / f"{name}.csv", index_col="month")
    d.index = pd.to_datetime(d.index + "-01")
    return d.drop(columns="Actual"), d.Actual


if __name__ == "__main__":
    for name, number in (("year_ahead", 3), ("hybrid", 4)):
        save(score(*read(name))[0], f"paper_table_{number}.csv", f"TABLE {number} of the paper")
