"""
I/O utilities for loading raw telemetry data and parsing timestamps.
"""

import json
from pathlib import Path
import pandas as pd


def load_jsonl_or_json(path: Path) -> pd.DataFrame:
    """
    Load a JSON or JSONL file where each line is a JSON record.

    Parameters
    ----------
    path : Path
        Path to JSON or JSONL file.

    Returns
    -------
    pd.DataFrame
        DataFrame containing all records.
    """
    records = []
    with open(path, "r") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return pd.DataFrame.from_records(records)


def parse_mixed_datetime(value: str) -> pd.Timestamp:
    """
    Parse timestamps that may or may not include fractional seconds
    and may include a trailing ' UTC'.

    Examples of supported formats:
    - 2025-06-02 13:10:12
    - 2025-06-02 13:10:12.092
    - 2025-06-02 13:10:12 UTC
    - 2025-06-02 13:10:12.092 UTC
    """
    if pd.isna(value):
        return pd.NaT

    value = value.replace(" UTC", "")
    try:
        return pd.to_datetime(value, format="%Y-%m-%d %H:%M:%S.%f")
    except ValueError:
        return pd.to_datetime(value, format="%Y-%m-%d %H:%M:%S")
