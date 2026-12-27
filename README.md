# Cancer doesn't sleep. Neither did I.
A personal data project from my 6th A Shot For Life Gauntlet (Nov 14–15, 2026), a noon-to-noon basketball marathon raising money for glioblastoma research at Mass General.

## Questions
1. What does a 24-hour all-nighter look like in my own wearable data?
2. Do my Gauntlet nights stand out from ~3,100 other nights, without me labeling them?
3. Does fatigue show up in how I walk?
4. How fast does my body recover?

## Data
| Source | What I used | Size |
|---|---|---|
| WHOOP export (CSV) | Workouts, sleeps, recovery, HRV, REM | 161 days (Apr–Nov 2026) |
| Apple Health export (XML) | iPhone/Watch step counts, gait metrics | ~800 MB XML, 2017–2026 |
| Public sources | ASFL site, Mass General Brigham, The Cancer Letter, Watertown News | — |

## Pipeline
| Step | File | Skill |
|---|---|---|
| 1 | `src/01_parse_health.py` | Python: streaming XML parse (`iterparse`) of an 800 MB file |
| 2 | `src/02_build_nights.py` | pandas: cleaning, dedupe, hourly → nightly feature table |
| 3 | `src/03_find_the_gauntlet.py` | scikit-learn: Isolation Forest (unsupervised anomaly detection) |
| 4 | `src/04_fatigue_regression.py` | statsmodels: OLS regression on gait vs. hours awake |
| 5 | `sql/gauntlet_queries.sql` + `src/05_run_sql.py` | SQL: CTEs, `RANK`, `LAG`, running totals, rolling averages |
| 6 | `src/06_make_carousel.py` | matplotlib: 8-slide LinkedIn carousel (PNG + PDF) |
| 7 | `sql/load.sh`, `sql/01`-`03` | PostgreSQL: schema, stored procedure, date-scenario analysis |
| 8 | `r/01`-`04` | R: stress tests and ggplot2 figures |

Run order: `01 → 02 → 03 → 04 → 05 → 06`, each with `../data` as the data folder.

## Data-quality catches
1. **Double counting.** My iPhone and Apple Watch both log steps. 16.9% of the summed steps were duplicates. Fix: per hour, keep the larger source.
2. **WHOOP's daily step totals.** WHOOP writes one step record per day spanning ~24 hours (e.g., 18,473 steps from 1:58am to 12:39am). Bucketing by start time put a full day of steps into one overnight hour and created fake "all-nighters." Fix: drop records longer than 60 minutes (234 records). Before this fix the model's #1 "most unusual night" was an artifact.
3. **WHOOP stopped syncing to Apple Health in Oct 2026**, and the band wasn't worn Oct 14–Nov 14. So there's no minute-level heart rate for the event; the WHOOP CSV only has the summary.

**Raw data is not included.** WHOOP and Apple Health exports are private, so the scripts run only with your own exports.

## Findings
- **2026 Gauntlet:** 0 minutes of sleep logged noon to noon; 30+ hours awake before my first nap; phone logged steps in all 24 hours; 4,829 steps from midnight to 6am (my other 2026 Saturdays average 734, median 158). Max HR 181, the highest in 7 months of WHOOP data.
- **Anomaly detection (no labels):** of 3,122 nights, the model ranked the 2026 Gauntlet #2 and 2023 #3. 2021 (#172) and 2022 (#434) do not stand out. 2024 is #14 on Nov 9, but #338 on Nov 16, which one news report implies. Features were hand-picked for overnight movement; sorting by steps alone ranks 2026 #5. It finds "nights I didn't sleep," not Gauntlets specifically, so a few other late nights also rank high.
- **SQL:** the Gauntlet was my #1 or #2 Saturday in 5 of 6 years (4 of 6 if 2024 was Nov 16). 2026 ranks 2nd of 45 (rank p = 0.044). Only 0.71% of non-Gauntlet nights had steps in all six hours from midnight to 6am.
- **Fatigue (inconclusive):** stride fell 0.26 in/hour over the event (walk-clustered 95% CI 0.00 to 0.50). My first result (0.62 in/hour, p = 0.0003) came from a 6pm start chosen after seeing the data and treated repeat readings as independent. 20% of my ordinary days drift at least as much as the whole-event trend (17 of 84).
- **Recovery:** the next night I got 183 min of REM, 2.3× my usual and my 2nd-highest in 7 months, plus a 77% recovery score (my average is 53%).

## Limits (read before quoting)
- Steps are a *proxy* for being awake and active; when my phone was in a bag, steps read zero. 2021 and 2022 barely stand out; the reason is unknown.
- **Dates.** Weekend closest to Veterans Day. Sourced: 2021 Nov 13 (WBZ, CBS Boston), 2023 Nov 11 (Watertown News), 2025 Nov 8 (Hingham Anchor), 2026 Nov 14 (event site). 2022 Nov 12 follows the rule. 2024 Nov 9 follows the rule and my recollection, but Watertown News (Nov 18, 2024) implies Nov 16, so 2024 results are reported both ways.
- Gait results come from 52–59 passive samples, so R² is low: suggestive only; see `r/results.txt`.
- One person, one event: this describes me, not people in general.
- The SQL runs on PostgreSQL (`./sql/load.sh` rebuilds it). The older `sql/gauntlet_queries.sql` is a SQLite-friendly version.

## Tools
Python (pandas, NumPy, scikit-learn, statsmodels, matplotlib), PostgreSQL, R (base, ggplot2), Tableau (dashboard not included here). AI assistants (Claude) drafted much of the code; outputs were stress-tested in R; see `r/results.txt`.
