import pandas as pd
from datetime import datetime

from src.preprocessing import clean_raw_telemetry


def test_clean_raw_telemetry_deduplicates():
    df = pd.DataFrame({
        "asset_id": [1, 1],
        "interval_start_dt": [
            datetime(2025, 1, 1, 0, 0),
            datetime(2025, 1, 1, 0, 0),
        ],
        "state_of_charge_percent": [50, 50],
        "is_plugged_in": [True, True],
    })

    cleaned = clean_raw_telemetry(df, low_data_threshold=1)

    assert len(cleaned) == 1


def test_clean_raw_telemetry_drops_invalid_soc():
    df = pd.DataFrame({
        "asset_id": [1, 1],
        "interval_start_dt": [
            datetime(2025, 1, 1, 0, 0),
            datetime(2025, 1, 1, 0, 15),
        ],
        "state_of_charge_percent": ["invalid", 60],
        "is_plugged_in": [True, True],
    })

    cleaned = clean_raw_telemetry(df, low_data_threshold=1)

    assert cleaned["state_of_charge_percent"].isna().sum() == 0
    assert len(cleaned) == 1
