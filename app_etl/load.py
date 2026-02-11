# -*- coding: utf-8 -*-
from sqlalchemy import create_engine, text
import pandas as pd
import yaml


def get_engine(cfg_path: str):
    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    d = cfg["db"]
    url = f'{d["driver"]}://{d["user"]}:{d["password"]}@{d["host"]}:{d["port"]}/{d["database"]}'
    return create_engine(url, future=True)

def run_sql_file(engine, sql_path: str):
    with open(sql_path, "r", encoding="utf-8") as f:
        sql = f.read()
    with engine.begin() as conn:
        for stmt in sql.split(";"):
            s = stmt.strip()
            if s:
                conn.execute(text(s))


def upsert_regions(engine, regions: pd.DataFrame, chunksize: int = 5000):
    # Upsert naïf: on insère en temp puis merge (compatible PG >=9.5)
    with engine.begin() as conn:
        conn.exec_driver_sql("""
            CREATE TEMP TABLE tmp_regions AS SELECT * FROM regions LIMIT 0;
        """)
    regions.to_sql("tmp_regions", engine, if_exists="append", index=False)
    with engine.begin() as conn:
        conn.exec_driver_sql("""
            INSERT INTO regions (region_id, region_name, state_name, state_abbr, metro, county_name, city, zip, type, size_rank)
            SELECT region_id, region_name, state_name, state_abbr, metro, county_name, city, zip, type, size_rank
            FROM tmp_regions
            ON CONFLICT (region_id) DO UPDATE SET
              region_name = EXCLUDED.region_name,
              state_name  = EXCLUDED.state_name,
              state_abbr  = EXCLUDED.state_abbr,
              metro       = EXCLUDED.metro,
              county_name = EXCLUDED.county_name,
              city        = EXCLUDED.city,
              zip         = EXCLUDED.zip,
              type        = EXCLUDED.type,
              size_rank   = EXCLUDED.size_rank;
        """)


def upsert_prices(engine, prices: pd.DataFrame, source_name: str, country: str, chunksize: int = 100000):
    prices = prices.copy()
    prices["source_name"] = source_name
    prices["country"] = country
    prices["region_id"] = pd.to_numeric(prices["region_id"], errors="coerce").astype("Int64")
    prices = prices.dropna(subset=["region_id", "dt"])

    for i in range(0, len(prices), chunksize):
        chunk = prices.iloc[i:i + chunksize]
        with engine.begin() as conn:
            conn.exec_driver_sql(
                """
                CREATE TEMP TABLE tmp_prices_monthly (
                  region_id BIGINT,
                  dt DATE,
                  zhvi NUMERIC,
                  source_name TEXT,
                  country TEXT
                ) ON COMMIT DROP;
                """
            )
            chunk.to_sql("tmp_prices_monthly", conn, if_exists="append", index=False, method="multi")
            conn.exec_driver_sql(
                """
                INSERT INTO prices_monthly (region_id, dt, zhvi, source_name, country)
                SELECT region_id, dt, zhvi, source_name, country
                FROM tmp_prices_monthly
                ON CONFLICT (region_id, dt) DO UPDATE SET
                  zhvi = EXCLUDED.zhvi,
                  source_name = EXCLUDED.source_name,
                  country = EXCLUDED.country;
                """
            )
