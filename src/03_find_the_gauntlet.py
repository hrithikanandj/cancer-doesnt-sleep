"""
03_find_the_gauntlet.py
Question: if I never told a model which nights were Gauntlet nights, would it
find them anyway?

Method: Isolation Forest (unsupervised anomaly detection, scikit-learn) on
nightly features from ~3,100 nights of phone data (2017-2026). The model never
sees the is_gauntlet label; I only use it afterward to check where those six
nights landed in the ranking.

Usage:
    python3 03_find_the_gauntlet.py ../data
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

FEATURES = ["steps_00_06", "hours_moving_00_06", "hours_moving_24h", "steps_24h"]


def main(data_dir: str) -> None:
    d = Path(data_dir)
    n = pd.read_csv(d / "nights.csv", parse_dates=["night"])
    X = n[FEATURES].copy()
    X["steps_00_06"] = np.log1p(X.steps_00_06)  # step counts are heavily skewed
    X["steps_24h"] = np.log1p(X.steps_24h)

    model = IsolationForest(n_estimators=500, contamination="auto", random_state=42)
    model.fit(X)
    n["anomaly_score"] = -model.score_samples(X)  # higher = more unusual
    n["anomaly_rank"] = n.anomaly_score.rank(ascending=False, method="min").astype(int)
    n["late_steps_pctile"] = n.steps_00_06.rank(pct=True)
    n.to_csv(d / "nights_scored.csv", index=False)

    total = len(n)
    print(f"{total:,} nights scored\n")
    print("Where the six Gauntlet nights landed (model never saw the label):")
    cols = ["night", "steps_00_06", "hours_moving_00_06", "hours_moving_24h",
            "anomaly_rank", "late_steps_pctile"]
    gt = n[n.is_gauntlet][cols].copy()
    gt["top_pct"] = (gt.anomaly_rank / total * 100).round(1)
    print(gt.to_string(index=False))

    print("\nTop 15 most unusual nights overall:")
    print(n.nsmallest(15, "anomaly_rank")[["night", "weekday", "steps_00_06",
          "hours_moving_00_06", "hours_moving_24h", "steps_24h", "is_gauntlet"]].to_string(index=False))

    # plain baseline: what does a normal night look like?
    normal = n[~n.is_gauntlet]
    print("\nTypical night (median, non-Gauntlet):",
          normal[["steps_00_06", "hours_moving_00_06", "hours_moving_24h"]].median().to_dict())
    print("Share of non-Gauntlet nights with steps in all 6 hours from midnight to 6am:",
          f"{(normal.hours_moving_00_06 == 6).mean():.2%} ({(normal.hours_moving_00_06 == 6).sum()} nights)")


if __name__ == "__main__":
    main(sys.argv[1])
