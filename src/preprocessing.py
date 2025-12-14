"""
Preprocessing utilities for cleaning raw EV telemetry data.
"""

import pandas as pd
from typing import List


DEFAULT_DROP_COLS: List[str] = [
    "resolution",
    "message_id",
    "interval_start_utc",
    "interval_end_utc",
    "produced_at_utc",
    "publish_time",
]


def clean_raw_telemetry(
    df: pd.DataFrame,
    low_data_threshold: int = 5,
) -> pd.DataFrame:
    """
    Clean raw EV telemetry data.

    Steps:
    - Drop metadata-only columns
    - Coerce SOC to numeric and drop invalid rows
    - Drop assets with very few observations
    - Deduplicate (asset_id, interval_start_dt)
    - Sort by asset and time

    Parameters
    ----------
    df : pd.DataFrame
        Raw telemetry dataframe.
    low_data_threshold : int
        Minimum number of rows required per asset.

    Returns
    -------
    pd.DataFrame
        Cleaned telemetry dataframe.
    """

    df = df.copy()

    # ---- Drop metadata columns if present ----
    drop_cols = [c for c in DEFAULT_DROP_COLS if c in df.columns]
    df = df.drop(columns=drop_cols)

    # ---- Ensure SOC is numeric ----
    df["state_of_charge_percent"] = pd.to_numeric(
        df["state_of_charge_percent"],
        errors="coerce",
    )

    df = df[df["state_of_charge_percent"].notna()].copy()

    # ---- Drop assets with insufficient data ----
    asset_counts = df.groupby("asset_id").size()
    valid_assets = asset_counts[asset_counts >= low_data_threshold].index

    df = df[df["asset_id"].isin(valid_assets)].copy()

    # ---- Deduplicate asset + timestamp ----
    df = (
        df.sort_values(["asset_id", "interval_start_dt"])
          .drop_duplicates(
              subset=["asset_id", "interval_start_dt"],
              keep="first",
          )
          .reset_index(drop=True)
    )

    # ---- Final ordering ----
    df = df.sort_values(
        ["asset_id", "interval_start_dt"]
    ).reset_index(drop=True)

    return df
