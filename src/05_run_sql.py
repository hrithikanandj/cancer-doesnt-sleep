"""
05_run_sql.py
Load the nightly + hourly tables into a local database and run sql/gauntlet_queries.sql.
The queries are PostgreSQL-compatible; this uses SQLite (built into Python) so anyone
can rerun it without a database server.

Usage:
    python3 05_run_sql.py ../data ../sql/gauntlet_queries.sql
"""
import sqlite3
import sys
from pathlib import Path

import pandas as pd


def main(data_dir: str, sql_path: str) -> None:
    d = Path(data_dir)
    nights = pd.read_csv(d / "nights_scored.csv", parse_dates=["night"])
    nights["yr"] = nights.night.dt.year
    nights["night"] = nights.night.dt.strftime("%Y-%m-%d")
    nights["is_gauntlet"] = nights.is_gauntlet.astype(int)
    hourly = pd.read_csv(d / "hourly_steps.csv")
    hourly = hourly[hourly.night.isin(nights.night)]

    con = sqlite3.connect(d / "gauntlet.db")
    nights[["night", "yr", "weekday", "steps_24h", "steps_00_06", "hours_moving_00_06",
            "hours_moving_24h", "is_gauntlet", "anomaly_rank"]].to_sql("nights", con, if_exists="replace", index=False)
    hourly.to_sql("hourly", con, if_exists="replace", index=False)

    sql = Path(sql_path).read_text()
    blocks = [b.strip() for b in sql.split(";") if b.strip() and not all(
        line.strip().startswith("--") or not line.strip() for line in b.splitlines())]
    pd.set_option("display.width", 160)
    for i, q in enumerate(blocks, 1):
        title = next((l for l in q.splitlines() if l.startswith("-- Q")), f"-- Query {i}")
        print("\n" + title)
        print(pd.read_sql_query(q, con).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
