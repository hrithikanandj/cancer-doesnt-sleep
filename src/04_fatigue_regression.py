"""
04_fatigue_regression.py
Does fatigue show up in how I walked during the 2026 Gauntlet?

iPhone gait metrics (walking speed, step length, double-support %) are logged
passively whenever I walk with my phone. I regress each on hours since tip-off
for the hours AFTER my evening peak (6pm Sat -> noon Sun), with OLS (statsmodels).

Usage:
    python3 04_fatigue_regression.py ../data
"""
import sys
from pathlib import Path

import pandas as pd
import statsmodels.formula.api as smf

TIPOFF = pd.Timestamp("2026-11-14 12:00")
END = pd.Timestamp("2026-11-15 12:00")
GAIT = ["walking_speed_mph", "step_length_in", "double_support_pct"]


def main(data_dir: str) -> None:
    d = Path(data_dir)
    r = pd.read_csv(d / "health_records.csv")
    r = r[r.metric.isin(GAIT)].copy()
    r["t"] = pd.to_datetime(r.start.str[:19])
    r["value"] = pd.to_numeric(r.value, errors="coerce")
    r.loc[r.metric == "double_support_pct", "value"] *= 100  # stored as 0-1

    base = r[(r.t >= "2026-08-01") & (r.t < "2026-11-14")].groupby("metric").value.median()
    ev = r[(r.t >= TIPOFF) & (r.t < END)].copy()
    ev["hours_in"] = (ev.t - TIPOFF).dt.total_seconds() / 3600
    ev["block"] = pd.cut(ev.hours_in, [0, 6, 12, 18, 24],
                         labels=["12-6pm", "6pm-12am", "12-6am", "6am-12pm"], right=False)
    ev.to_csv(d / "gauntlet_gait_2026.csv", index=False)

    summary = ev.groupby(["metric", "block"], observed=True).value.agg(["median", "count"]).unstack(0)
    print("Median by 6-hour block:\n", summary.round(2), "\n")
    print("Baseline (Aug 1 - Nov 13, 2026 median):\n", base.round(2), "\n")

    late = ev[ev.hours_in >= 6]  # after the evening peak
    rows = []
    for m in GAIT:
        fit = smf.ols("value ~ hours_in", data=late[late.metric == m]).fit()
        rows.append({"metric": m, "n": int(fit.nobs), "slope_per_hour": fit.params.hours_in,
                     "p_value": fit.pvalues.hours_in, "r2": fit.rsquared})
    out = pd.DataFrame(rows)
    out.to_csv(d / "fatigue_regression.csv", index=False)
    print("OLS, 6pm Sat -> noon Sun:\n", out.round(4).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1])
