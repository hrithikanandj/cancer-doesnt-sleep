-- PostgreSQL schema for the Gauntlet project.
DROP SCHEMA IF EXISTS gauntlet CASCADE;
CREATE SCHEMA gauntlet;
SET search_path = gauntlet;

CREATE TABLE nights (               -- one row per noon-to-noon window
  steps_24h numeric NOT NULL CHECK (steps_24h >= 0),
  night date PRIMARY KEY,
  steps_00_06 numeric NOT NULL CHECK (steps_00_06 >= 0),
  hours_moving_00_06 smallint NOT NULL CHECK (hours_moving_00_06 BETWEEN 0 AND 6),
  hours_moving_24h smallint NOT NULL CHECK (hours_moving_24h BETWEEN 0 AND 24),
  weekday text NOT NULL,
  is_gauntlet boolean NOT NULL,     -- label under the project's date rule
  anomaly_score numeric, anomaly_rank int, late_steps_pctile numeric
);
CREATE TABLE hourly_steps (
  hour timestamp PRIMARY KEY, steps numeric NOT NULL,
  night date NOT NULL, hour_from_noon smallint NOT NULL CHECK (hour_from_noon BETWEEN 0 AND 23)
);
CREATE TABLE gait (
  metric text NOT NULL, t timestamp NOT NULL, hours_in numeric NOT NULL,
  block text, value numeric NOT NULL
);
-- Where each date came from, so no assumption is hidden.
CREATE TABLE gauntlet_dates (
  yr int, night date REFERENCES nights(night), scenario text, evidence text,
  PRIMARY KEY (yr, scenario)
);
