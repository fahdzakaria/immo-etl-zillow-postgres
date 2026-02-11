# -*- coding: utf-8 -*-
import logging
from pathlib import Path

import yaml

from .extract import read_raw_csv
from .load import get_engine, run_sql_file, upsert_prices, upsert_regions
from .transform import add_growth_metrics, reshape_long, split_dimensions

LOGGER = logging.getLogger(__name__)
PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _resolve_path(path_value: str) -> Path:
    path = Path(path_value)
    if path.is_absolute():
        return path
    return (PROJECT_ROOT / path).resolve()


def main(config_path: str = "config/db_config.yaml", schema_path: str = "sql/schema.sql") -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )

    resolved_config = _resolve_path(config_path)
    resolved_schema = _resolve_path(schema_path)

    with resolved_config.open("r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    input_csv = _resolve_path(cfg["etl"]["input_csv"])
    source_name = cfg["etl"]["source_name"]
    country = cfg["etl"]["country"]

    LOGGER.info("Lecture CSV: %s", input_csv)
    meta_df, values_df = read_raw_csv(str(input_csv))

    LOGGER.info("Transformation en cours")
    long_df = reshape_long(meta_df, values_df)
    long_df = add_growth_metrics(long_df)
    regions, prices = split_dimensions(long_df)
    invalid_rows = int(prices["zhvi"].isna().sum())
    prices = prices.dropna(subset=["region_id", "dt"])

    LOGGER.info("Connexion DB")
    engine = get_engine(str(resolved_config))

    LOGGER.info("Application du schema: %s", resolved_schema)
    run_sql_file(engine, str(resolved_schema))

    LOGGER.info("Upsert regions=%s", len(regions))
    upsert_regions(engine, regions)

    LOGGER.info("Upsert prices=%s invalid_zhvi=%s", len(prices), invalid_rows)
    upsert_prices(engine, prices, source_name, country)

    LOGGER.info("ETL termine: regions=%s prices=%s", len(regions), len(prices))

if __name__ == "__main__":
    main()
