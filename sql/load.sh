#!/bin/bash
# Rebuild the Postgres database from the cleaned CSVs. Usage: ./sql/load.sh   (from the project folder)
set -euo pipefail
PSQL="${PSQL:-/Applications/Postgres.app/Contents/Versions/latest/bin/psql}"
"$PSQL" -q -d postgres -tc "SELECT 1 FROM pg_database WHERE datname='asfl_gauntlet'" | grep -q 1 || "$PSQL" -q -d postgres -c "CREATE DATABASE asfl_gauntlet"
run(){ "$PSQL" -q -v ON_ERROR_STOP=1 -d asfl_gauntlet "$@"; }
cols(){ python3 -I - "$1" "$2" <<'PY'
import csv,sys
src,keep=sys.argv[1],sys.argv[2].split(',')
w=csv.writer(sys.stdout)
for r in csv.DictReader(open(src)): w.writerow([r[k].replace('True','t').replace('False','f') if k=='is_gauntlet' else (str(int(float(r[k]))) if k in('hours_moving_00_06','hours_moving_24h','anomaly_rank','hour_from_noon') else r[k]) for k in keep])
PY
}
run -f sql/01_schema.sql
N=night,steps_24h,steps_00_06,hours_moving_00_06,hours_moving_24h,weekday,is_gauntlet,anomaly_score,anomaly_rank,late_steps_pctile
cols data/nights_scored.csv $N | run -c "\copy gauntlet.nights($N) FROM STDIN CSV"
cols data/hourly_steps.csv hour,steps,night,hour_from_noon | run -c "\copy gauntlet.hourly_steps FROM STDIN CSV"
cols data/gauntlet_gait_2026.csv metric,t,hours_in,block,value | run -c "\copy gauntlet.gait FROM STDIN CSV"
run <<'SQL'
INSERT INTO gauntlet.gauntlet_dates
SELECT extract(year FROM night)::int, night, 'main',
  CASE extract(year FROM night)::int WHEN 2021 THEN 'WBZ NewsRadio / CBS Boston 2021-11-14'
   WHEN 2023 THEN 'Watertown News 2023-08-28' WHEN 2024 THEN 'participant: closest weekend (news conflicts)' WHEN 2025 THEN 'Hingham Anchor 2025-11-04'
   WHEN 2026 THEN 'event site' ELSE 'closest-weekend rule' END
FROM gauntlet.nights WHERE is_gauntlet;
-- alternative: what one news report implies for 2024
INSERT INTO gauntlet.gauntlet_dates
SELECT yr, CASE WHEN yr=2024 THEN date '2024-11-16' ELSE night END, 'news_2024', 'Watertown News 2024-11-18 implies Nov 16 for 2024'
FROM gauntlet.gauntlet_dates WHERE scenario='main';
SQL
run -f sql/02_procedures.sql
run -c "CALL gauntlet.refresh_gauntlet_summary('main')" -c "CALL gauntlet.refresh_gauntlet_summary('news_2024')" 2>/dev/null || { run -c "SET search_path=gauntlet; CALL refresh_gauntlet_summary('main'); CALL refresh_gauntlet_summary('news_2024');"; }
run -f sql/03_analysis.sql
