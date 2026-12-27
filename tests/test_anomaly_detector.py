
import pandas as pd

from src.anomaly_detector import detect_anomalies


def test_anomaly_detector_returns_result():

    df = pd.DataFrame({
        "Age": [
            20, 21, 22, 23, 24, 25, 26, 27,
            28, 29, 30, 31, 32, 33, 34, 200
        ],
        "Salary": [
            20000, 21000, 22000, 23000,
            24000, 25000, 26000, 27000,
            28000, 29000, 30000, 31000,
            32000, 33000, 34000, 500000
        ]
    })

    result = detect_anomalies(df)

    assert "anomaly_count" in result
    assert "anomalies" in result
    assert result["anomaly_count"] >= 0


def test_no_numeric_columns():

    df = pd.DataFrame({
        "Name": ["John", "Mary", "David"]
    })

    result = detect_anomalies(df)

    assert result["anomaly_count"] == 0


def test_small_dataset():

    df = pd.DataFrame({
        "Age": [20, 25, 30]
    })

    result = detect_anomalies(df)

    assert result["anomaly_count"] == 0
