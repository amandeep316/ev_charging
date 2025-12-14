import pandas as pd
from datetime import datetime, timedelta

from src.sessions import build_charging_sessions


def test_build_charging_sessions_basic():
    df = pd.DataFrame({
        "asset_id": [1, 1, 1, 1],
        "interval_start_dt": [
            datetime(2025, 1, 1, 0, 0),
            datetime(2025, 1, 1, 0, 15),
            datetime(2025, 1, 1, 0, 30),
            datetime(2025, 1, 1, 0, 45),
        ],
        "is_plugged_in": [False, True, True, False],
        "state_of_charge_percent": [40, 40, 50, 50],
    })

    sessions = build_charging_sessions(df, battery_capacity_kwh=50.0)

    assert len(sessions) == 1
    assert sessions.iloc[0]["arrival_soc_percent"] == 40
    assert sessions.iloc[0]["departure_soc_percent"] == 50
    assert sessions.iloc[0]["energy_delivered_kwh"] == 5.0
