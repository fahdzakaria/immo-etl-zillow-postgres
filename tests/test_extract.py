import pandas as pd
import pytest

from app_etl.extract import validate_input_columns


def test_validate_input_columns_accepts_valid_schema():
    df = pd.DataFrame(
        [
            {"RegionID": 1, "RegionName": "A", "2024-01": 10.0},
            {"RegionID": 2, "RegionName": "B", "2024-02-01": 12.0},
        ]
    )
    validate_input_columns(df)


def test_validate_input_columns_rejects_missing_region_id():
    df = pd.DataFrame([{"RegionName": "A", "2024-01": 10.0}])
    with pytest.raises(ValueError):
        validate_input_columns(df)


def test_validate_input_columns_rejects_missing_date_columns():
    df = pd.DataFrame([{"RegionID": 1, "RegionName": "A", "foo": 10.0}])
    with pytest.raises(ValueError):
        validate_input_columns(df)
