
import numpy as np
import pandas as pd

from sklearn.ensemble import IsolationForest


def detect_anomalies(df):

    numeric = df.select_dtypes(include=np.number).copy()

    if numeric.empty:
        return {
            "message": "No numerical columns available.",
            "anomaly_count": 0,
            "anomaly_indices": [],
            "anomaly_positions": [],
            "anomalies": []
        }

    numeric = numeric.replace(
        [np.inf, -np.inf], np.nan
    ).dropna(axis=1, how="all")

    if numeric.empty:
        return {
            "message": "No usable numerical data.",
            "anomaly_count": 0,
            "anomaly_indices": [],
            "anomaly_positions": [],
            "anomalies": []
        }

    numeric = numeric.fillna(numeric.median())

    numeric = numeric.loc[
        :, numeric.nunique(dropna=True) > 1
    ]

    if numeric.empty or len(numeric) < 5:
        return {
            "message": "At least five records with varying numerical data are required.",
            "anomaly_count": 0,
            "anomaly_indices": [],
            "anomaly_positions": [],
            "anomalies": []
        }

    model = IsolationForest(
        n_estimators=150,
        contamination="auto",
        random_state=42
    )

    predictions = model.fit_predict(numeric)

    indices = numeric.index[predictions == -1].tolist()

    details = []

    for index in indices:

        signals = []

        row = numeric.loc[index]

        for column in numeric.columns:

            std = numeric[column].std()

            if pd.notna(std) and std > 0:

                z_score = (
                    row[column] - numeric[column].mean()
                ) / std

                if abs(z_score) >= 2:

                    signals.append({
                        "column": str(column),
                        "value": float(row[column]),
                        "z_score": round(float(z_score), 2),
                        "reason": (
                            "Unusually high"
                            if z_score > 0
                            else "Unusually low"
                        )
                    })

        details.append({
            "row_index": str(index),
            "signals": signals
        })

    return {
        "message": "Anomaly detection completed.",
        "anomaly_count": len(indices),
        "anomaly_indices": [str(i) for i in indices],
        "anomaly_positions": indices,
        "anomalies": details
    }
