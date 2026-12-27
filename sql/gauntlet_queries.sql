-- gauntlet_queries.sql
-- Written in PostgreSQL syntax (CTEs + window functions only, no vendor extras),
-- so it also runs as-is in SQLite for a quick local check.
-- Tables (loaded by src/05_run_sql.py):
--   nights(night TEXT, yr INT, weekday TEXT, steps_24h REAL, steps_00_06 REAL,
--          hours_moving_00_06 INT, hours_moving_24h INT, is_gauntlet INT, anomaly_rank INT)
--   hourly(hour TEXT, night TEXT, hour_from_noon INT, steps REAL)

-- Q1. Each Gauntlet night vs. that same year's other Saturdays.
WITH saturdays AS (
    SELECT yr, night, steps_00_06, hours_moving_00_06, is_gauntlet,
           RANK() OVER (PARTITION BY yr ORDER BY steps_00_06 DESC) AS late_steps_rank_in_year,
           COUNT(*) OVER (PARTITION BY yr)                          AS saturdays_in_year,
           AVG(CASE WHEN is_gauntlet = 0 THEN steps_00_06 END)
               OVER (PARTITION BY yr)                               AS avg_other_sat_late_steps
    FROM nights
    WHERE weekday = 'Saturday'
)
SELECT yr, night, steps_00_06,
       ROUND(avg_other_sat_late_steps, 0) AS avg_other_saturdays,
       late_steps_rank_in_year || ' of ' || saturdays_in_year AS rank_among_saturdays
FROM saturdays
WHERE is_gauntlet = 1
ORDER BY yr;

-- Q2. 2026 Gauntlet hour by hour: running total and change from the hour before.
SELECT hour_from_noon,
       SUBSTR(hour, 12, 5)                                        AS clock,
       steps,
       SUM(steps) OVER (ORDER BY hour_from_noon)                  AS running_steps,
       steps - LAG(steps) OVER (ORDER BY hour_from_noon)          AS change_vs_prev_hour,
       ROUND(AVG(steps) OVER (ORDER BY hour_from_noon
                              ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 0) AS rolling_3h_avg
FROM hourly
WHERE night = '2026-11-14'
ORDER BY hour_from_noon;

-- Q3. Six years in one table: did I keep showing up harder?
SELECT yr, night, steps_24h, steps_00_06, hours_moving_24h, anomaly_rank,
       steps_24h - LAG(steps_24h) OVER (ORDER BY yr)              AS steps_vs_last_year
FROM nights
WHERE is_gauntlet = 1
ORDER BY yr;

-- Q4. How rare is "moving every hour from midnight to 6am"?
SELECT is_gauntlet,
       COUNT(*)                                                   AS nights,
       SUM(CASE WHEN hours_moving_00_06 = 6 THEN 1 ELSE 0 END)    AS all_six_hours_moving,
       ROUND(100.0 * SUM(CASE WHEN hours_moving_00_06 = 6 THEN 1 ELSE 0 END) / COUNT(*), 2) AS pct
FROM nights
GROUP BY is_gauntlet;
