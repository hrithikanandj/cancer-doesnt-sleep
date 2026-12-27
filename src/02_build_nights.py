"""
02_build_nights.py
Turn raw step records into (1) an hourly table and (2) one row per "night",
where a night = noon on day D to noon on day D+1 (the Gauntlet's own window).

Data-quality step: my iPhone AND my Apple Watch both write steps to Apple
Health. Adding them double-counts. For each hour I keep the larger of the two
sources instead of the sum.

Usage:
    python3 02_build_nights.py ../data
"""
import sys
from datetime import date
from pathlib import Path

import pandas as pd

# Saturday (noon) start dates: the weekend closest to Veterans Day, with sources where found.
GAUNTLET_DATES = {
    2021: date(2021, 11, 13),  # WBZ NewsRadio and CBS Boston, Nov 14 2021 (noon Sat to noon Sun)
    2022: date(2022, 11, 12),  # rule only: closest weekend
    2023: date(2023, 11, 11),  # Watertown News, Aug 28 2023
    2024: date(2024, 11, 9),   # participant: closest weekend. CONFLICT: Watertown News Nov 18 2024 implies Nov 16
    2025: date(2025, 11, 8),   # Hingham Anchor, Nov 4 2025
    2026: date(2026, 11, 14),  # event site
}


def main(data_dir: str) -> None:
    d = Path(data_dir)
    raw = pd.read_csv(d / "health_records.csv", usecols=["metric", "source", "start", "end", "value"])
    steps = raw[raw.metric == "steps"].copy()
    steps["value"] = pd.to_numeric(steps["value"], errors="coerce")
    # local wall-clock time as recorded (drop the UTC offset text)
    start = pd.to_datetime(steps["start"].str[:19])
    dur_min = (pd.to_datetime(steps["end"].str[:19]) - start).dt.total_seconds() / 60

    # Data-quality fix #1: WHOOP writes ONE step record per day that spans ~24h
    # (e.g. 18,473 steps from 1:58am to 12:39am the next day). Bucketing by start
    # time dumps the whole day into one overnight hour. Records longer than
    # 60 minutes can't be placed in an hour, so they're dropped.
    too_long = dur_min > 60
    print(f"dropped {too_long.sum():,} step records longer than 60 min "
          f"({steps.loc[too_long, 'value'].sum():,.0f} steps), by source:")
    print(steps.loc[too_long, "source"].value_counts().to_string())
    steps = steps[~too_long].copy()
    steps["hour"] = start[~too_long].dt.floor("h")

    # Data-quality fix #2: phone + watch double counting (see docstring)
    by_src = steps.groupby(["hour", "source"], as_index=False)["value"].sum()
    naive_sum = by_src.groupby("hour")["value"].sum()
    hourly = by_src.groupby("hour")["value"].max().rename("steps").reset_index()
    print(f"double-count check: summing sources = {naive_sum.sum():,.0f} steps, "
          f"deduped = {hourly.steps.sum():,.0f} ({1 - hourly.steps.sum() / naive_sum.sum():.1%} removed)")

    # fill every hour from first to last record with 0 so 'no steps' is explicit
    full = pd.DataFrame({"hour": pd.date_range(hourly.hour.min(), hourly.hour.max(), freq="h")})
    hourly = full.merge(hourly, on="hour", how="left").fillna({"steps": 0})

    # assign each hour to a noon-to-noon night
    hourly["night"] = (hourly.hour - pd.Timedelta(hours=12)).dt.date
    hourly["hour_from_noon"] = ((hourly.hour.dt.hour - 12) % 24)
    hourly.to_csv(d / "hourly_steps.csv", index=False)

    late = hourly.hour_from_noon.between(12, 17)  # midnight to 6am
    hourly["steps_late"] = hourly.steps.where(late, 0)
    hourly["moving"] = (hourly.steps > 0).astype(int)
    hourly["moving_late"] = (hourly.moving == 1) & late
    g = hourly.groupby("night")
    nights = pd.DataFrame({
        "steps_24h": g.steps.sum(),
        "steps_00_06": g.steps_late.sum(),
        "hours_moving_00_06": g.moving_late.sum(),
        "hours_moving_24h": g.moving.sum(),
        "n_hours": g.size(),
    }).reset_index()
    hourly = hourly.drop(columns=["steps_late", "moving", "moving_late"])
    nights = nights[(nights.n_hours == 24)]
    # keep nights where the phone was actually in use that day (avoid dead-phone/no-data days)
    nights = nights[nights.steps_24h >= 500].drop(columns="n_hours")
    nights["night"] = pd.to_datetime(nights.night)
    nights["weekday"] = nights.night.dt.day_name()
    gdates = {pd.Timestamp(d): y for y, d in GAUNTLET_DATES.items()}
    nights["is_gauntlet"] = nights.night.isin(gdates.keys())
    nights.to_csv(d / "nights.csv", index=False)
    print(f"{len(nights):,} usable nights from {nights.night.min():%Y-%m-%d} to {nights.night.max():%Y-%m-%d}")
    print(nights[nights.is_gauntlet].to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1])
