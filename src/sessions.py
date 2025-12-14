"""
Charging session construction utilities.
"""

import pandas as pd


def build_charging_sessions(
    df: pd.DataFrame,
    battery_capacity_kwh: float = 50.0,
) -> pd.DataFrame:
    """
    Construct charging sessions from cleaned telemetry data.

    A charging session is defined as a continuous period where
    `is_plugged_in` is True for a given asset.

    Parameters
    ----------
    df : pd.DataFrame
        Cleaned telemetry data with columns:
        - asset_id
        - interval_start_dt
        - is_plugged_in
        - state_of_charge_percent
    battery_capacity_kwh : float
        Nominal battery capacity used to convert SOC delta to kWh.

    Returns
    -------
    pd.DataFrame
        Session-level dataframe with one row per charging session.
    """

    df = df.copy()

    # ---- Ensure proper ordering ----
    df = df.sort_values(
        ["asset_id", "interval_start_dt"]
    ).reset_index(drop=True)

    # ---- Previous plug state per asset ----
    df["prev_is_plugged_in"] = (
        df.groupby("asset_id")["is_plugged_in"].shift(1)
    )

    # ---- Detect charging session start ----
    df["charging_session_start"] = (
        (df["is_plugged_in"] == True)
        & (df["prev_is_plugged_in"] != True)
    )

    # ---- Assign session IDs per asset ----
    df["charging_session_id"] = (
        df.groupby("asset_id")["charging_session_start"].cumsum()
    )

    # ---- Remove non-charging rows from having a session ID ----
    df.loc[
        df["is_plugged_in"] == False,
        "charging_session_id",
    ] = pd.NA

    # ---- Keep only charging rows ----
    df_charging = df[df["is_plugged_in"] == True].copy()

    if df_charging.empty:
        return pd.DataFrame()

    # ---- Aggregate to session-level ----
    df_sessions = (
        df_charging
        .groupby(["asset_id", "charging_session_id"])
        .agg(
            session_start_time=("interval_start_dt", "min"),
            session_end_time=("interval_start_dt", "max"),
            arrival_soc_percent=("state_of_charge_percent", "first"),
            departure_soc_percent=("state_of_charge_percent", "last"),
            n_measurements=("state_of_charge_percent", "size"),
        )
        .reset_index()
    )

    # ---- Session duration (minutes) ----
    df_sessions["session_duration_min"] = (
        df_sessions["session_end_time"]
        - df_sessions["session_start_time"]
    ).dt.total_seconds() / 60.0

    # ---- SOC delta ----
    df_sessions["soc_delta_percent"] = (
        df_sessions["departure_soc_percent"]
        - df_sessions["arrival_soc_percent"]
    )

    # ---- Energy delivered (kWh) ----
    df_sessions["energy_delivered_kwh"] = (
        df_sessions["soc_delta_percent"] / 100.0 * battery_capacity_kwh
    ).clip(lower=0)

    # ---- Trickle / idle flag ----
    df_sessions["is_trickle_or_idle"] = (
        df_sessions["soc_delta_percent"] < 1.0
    )

    return df_sessions
