#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sun Dec  6 16:25:40 2026

@author: francescopiscitelli
"""


from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pandas as pd


def load_sensor_csv(file_path: str, ts_col: str = "Timestamp") -> "pd.DataFrame":
    """Read a variable-column, variable-row sensor CSV into a cleaned pandas DataFrame."""
    import pandas as pd

    df = pd.read_csv(
        file_path,
        na_values=["N/A", "NA", "na", "null", ""],
        keep_default_na=True,
    )

    # Parse timestamp column if present and sort chronologically
    if ts_col in df.columns:
        df[ts_col] = pd.to_datetime(df[ts_col], errors="coerce")
        df = df.sort_values(ts_col).reset_index(drop=True)

    # Convert any numeric columns dynamically, leaving text columns untouched
    for col in df.columns:
        if col != ts_col:
            numeric_series = pd.to_numeric(df[col], errors="coerce")
            if numeric_series.notna().any():
                df[col] = numeric_series

    return df