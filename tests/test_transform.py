import pandas as pd

from app_etl.transform import add_growth_metrics, reshape_long


def test_reshape_long_keeps_region_and_dates():
    meta_df = pd.DataFrame(
        [
            {"RegionID": 1, "RegionName": "A", "State": "CA"},
            {"RegionID": 2, "RegionName": "B", "State": "TX"},
        ]
    )
    values_df = pd.DataFrame(
        [
            {"2024-01": 100.0, "2024-02": 110.0},
            {"2024-01": 200.0, "2024-02": 220.0},
        ]
    )

    out = reshape_long(meta_df, values_df)

    assert {"region_id", "dt", "zhvi", "region_name", "state_abbr"}.issubset(out.columns)
    assert len(out) == 4
    assert out["dt"].min() == pd.Timestamp("2024-01-01")


def test_add_growth_metrics_mom_and_yoy():
    df = pd.DataFrame(
        {
            "region_id": [1] * 13,
            "dt": pd.date_range("2024-01-01", periods=13, freq="MS"),
            "zhvi": [100.0 + i for i in range(13)],
        }
    )

    out = add_growth_metrics(df)

    assert pd.isna(out.iloc[0]["zhvi_mom"])
    assert out.iloc[1]["zhvi_mom"] > 0
    assert pd.isna(out.iloc[11]["zhvi_yoy"])
    assert out.iloc[12]["zhvi_yoy"] > 0
