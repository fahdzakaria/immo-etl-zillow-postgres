-- Ne PAS créer d'utilisateur / base ici. Docker l'a déjà fait.

-- Schéma (idempotent)
CREATE SCHEMA IF NOT EXISTS public;

-- Tables
CREATE TABLE IF NOT EXISTS regions (
  region_id      BIGINT PRIMARY KEY,
  region_name    TEXT NOT NULL,
  state_name     TEXT,
  state_abbr     TEXT,
  metro          TEXT,
  county_name    TEXT,
  city           TEXT,
  zip            TEXT,
  type           TEXT,         -- e.g. Zip, City, County, Metro, State
  size_rank      INT
);

CREATE TABLE IF NOT EXISTS prices_monthly (
  region_id      BIGINT REFERENCES regions(region_id),
  dt             DATE NOT NULL,
  zhvi           NUMERIC,
  source_name    TEXT,
  country        TEXT,
  created_at     TIMESTAMP DEFAULT NOW(),
  PRIMARY KEY(region_id, dt)
);

-- Vue
CREATE OR REPLACE VIEW v_prices_with_region AS
SELECT p.dt, p.zhvi, r.*
FROM prices_monthly p
JOIN regions r USING(region_id);

-- Index
CREATE INDEX IF NOT EXISTS idx_prices_dt ON prices_monthly(dt);
CREATE INDEX IF NOT EXISTS idx_prices_region ON prices_monthly(region_id);