SET search_path = gauntlet;
CREATE TABLE gauntlet_summary (
  scenario text, yr int, night date, steps_00_06 numeric, same_year_sat_mean numeric,
  same_year_sat_median numeric, rank_in_year int, saturdays_in_year int, anomaly_rank int,
  PRIMARY KEY (scenario, yr)
);
-- Rebuild the summary for one date scenario (excludes that scenario's own nights from the baseline).
CREATE OR REPLACE PROCEDURE refresh_gauntlet_summary(p_scenario text)
LANGUAGE plpgsql AS $$
BEGIN
  DELETE FROM gauntlet_summary WHERE scenario = p_scenario;
  INSERT INTO gauntlet_summary
  WITH g AS (SELECT * FROM gauntlet_dates WHERE scenario = p_scenario),
  sat AS (
    SELECT n.*, extract(year FROM n.night)::int AS yr,
           EXISTS (SELECT 1 FROM g WHERE g.night = n.night) AS is_g
    FROM nights n WHERE n.weekday = 'Saturday'),
  ranked AS (
    SELECT *, rank() OVER (PARTITION BY yr ORDER BY steps_00_06 DESC) AS rnk,
              count(*) OVER (PARTITION BY yr) AS n_sat FROM sat),
  base AS (
    SELECT yr, avg(steps_00_06) AS m,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY steps_00_06) AS med
    FROM sat WHERE NOT is_g GROUP BY yr)
  SELECT p_scenario, r.yr, r.night, r.steps_00_06, round(b.m,0), round(b.med::numeric,0),
         r.rnk, r.n_sat, r.anomaly_rank
  FROM ranked r JOIN base b USING (yr) WHERE r.is_g;
END $$;
