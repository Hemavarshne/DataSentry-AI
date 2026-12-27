
import numpy as np
import pandas as pd


def profile_data(df):

    if df is None or df.empty:
        raise ValueError("Cannot profile an empty dataset.")

    columns = []

    for name in df.columns:

        series = df[name]

        profile = {
            "column": str(name),
            "data_type": str(series.dtype),
            "total_values": int(len(series)),
            "non_missing_values": int(series.notna().sum()),
            "missing_values": int(series.isna().sum()),
            "missing_percentage": round(
                float(series.isna().mean() * 100), 2
            ),
            "unique_values": int(series.nunique(dropna=True)),
            "sample_values": [
                str(value)
                for value in series.dropna().head(5).tolist()
            ]
        }

        if pd.api.types.is_numeric_dtype(series):

            values = pd.to_numeric(
                series, errors="coerce"
            ).replace(
                [np.inf, -np.inf], np.nan
            ).dropna()

            if not values.empty:

                q1, q3 = values.quantile([0.25, 0.75])

                iqr = q3 - q1

                profile["statistics"] = {
                    "mean": float(values.mean()),
                    "median": float(values.median()),
                    "std": (
                        float(values.std())
                        if len(values) > 1 else None
                    ),
                    "minimum": float(values.min()),
                    "maximum": float(values.max()),
                    "q1": float(q1),
                    "q3": float(q3),
                    "iqr_outlier_count": int(
                        (
                            (values < q1 - 1.5 * iqr)
                            | (values > q3 + 1.5 * iqr)
                        ).sum()
                    )
                }

            else:
                profile["statistics"] = None

        else:

            counts = (
                series.dropna()
                .astype(str)
                .value_counts()
                .head(5)
            )

            profile["top_values"] = [
                {
                    "value": str(value),
                    "count": int(count)
                }
                for value, count in counts.items()
            ]

        columns.append(profile)

    return {
        "total_rows": int(len(df)),
        "total_columns": int(len(df.columns)),
        "total_missing_values": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "memory_usage_bytes": int(
            df.memory_usage(deep=True).sum()
        ),
        "columns": columns
    }
