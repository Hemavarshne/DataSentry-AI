
import numpy as np
import pandas as pd


def analyze_data(df):

    if df is None or df.empty:
        raise ValueError("A non-empty dataset is required.")

    numerical_summary = {}

    numeric_df = df.select_dtypes(include=np.number)

    for column in numeric_df.columns:

        series = numeric_df[column].replace(
            [np.inf, -np.inf], np.nan
        ).dropna()

        numerical_summary[str(column)] = {
            "mean": float(series.mean()) if not series.empty else None,
            "minimum": float(series.min()) if not series.empty else None,
            "maximum": float(series.max()) if not series.empty else None
        }

    missing = df.isna().sum()

    return {
        "total_rows": int(len(df)),
        "total_columns": int(len(df.columns)),
        "missing_values": {
            str(column): int(count)
            for column, count in missing.items()
            if count > 0
        },
        "total_missing_values": int(missing.sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "data_types": {
            str(column): str(dtype)
            for column, dtype in df.dtypes.items()
        },
        "numerical_summary": numerical_summary
    }
