import os

import pandas as pd
import pytest
from sqlalchemy import create_engine, text

from app_etl.load import run_sql_file, upsert_prices, upsert_regions


@pytest.mark.integration
def test_upsert_prices_is_idempotent():
    db_url = os.getenv("IMMO_TEST_DATABASE_URL")
    if not db_url:
        pytest.skip("Set IMMO_TEST_DATABASE_URL to run integration tests.")

    engine = create_engine(db_url, future=True)
    run_sql_file(engine, "sql/schema.sql")

    regions = pd.DataFrame(
        [
            {
                "region_id": 123,
                "region_name": "TestRegion",
                "state_name": "California",
                "state_abbr": "CA",
                "metro": None,
                "county_name": None,
                "city": "TestCity",
                "zip": "90001",
                "type": "Zip",
                "size_rank": 1,
            }
        ]
    )
    prices = pd.DataFrame(
        [
            {"region_id": 123, "dt": "2024-01-01", "zhvi": 100000},
            {"region_id": 123, "dt": "2024-02-01", "zhvi": 101000},
        ]
    )
    upsert_regions(engine, regions)
    upsert_prices(engine, prices, "Zillow ZHVI", "US")
    upsert_prices(engine, prices, "Zillow ZHVI", "US")

    with engine.begin() as conn:
        total = conn.execute(text("SELECT COUNT(*) FROM prices_monthly WHERE region_id = 123")).scalar_one()

    assert total == 2
