SET search_path = gauntlet;
\echo '--- A. Gauntlet vs same-year Saturdays, by date scenario'
SELECT * FROM gauntlet_summary ORDER BY scenario, yr;
\echo '--- B. 2026 Gauntlet vs trailing 8 Saturdays (window frame)'
WITH s AS (SELECT night, steps_00_06,
  avg(steps_00_06) OVER w AS prior8_mean, count(*) OVER w AS n_prior
  FROM nights WHERE weekday='Saturday' WINDOW w AS (ORDER BY night ROWS BETWEEN 8 PRECEDING AND 1 PRECEDING))
SELECT night, steps_00_06, round(prior8_mean) AS prior8_mean, n_prior FROM s WHERE night='2026-11-14';
\echo '--- C. How rare is movement in all six hours midnight-6am?'
SELECT is_gauntlet, count(*) nights, count(*) FILTER (WHERE hours_moving_00_06=6) all_six,
       round(100.0*count(*) FILTER (WHERE hours_moving_00_06=6)/count(*),2) pct FROM nights GROUP BY 1;
\echo '--- D. Hours in the 2026 window with fewer than 10 steps'
SELECT hour, steps, lag(steps) OVER (ORDER BY hour) prev FROM hourly_steps
WHERE night='2026-11-14' ORDER BY steps LIMIT 4;
\echo '--- E. Other nights the model ranks at least as unusual as the 4th-ranked Gauntlet'
SELECT count(*) FROM nights WHERE NOT is_gauntlet AND anomaly_rank <=
 (SELECT anomaly_rank FROM nights WHERE is_gauntlet ORDER BY anomaly_rank OFFSET 3 LIMIT 1);
