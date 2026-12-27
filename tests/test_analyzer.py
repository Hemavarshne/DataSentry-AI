
import pandas as pd
import pytest

from src.analyzer import analyze_csv


def test_analyzer_returns_all_sections():

    df = pd.DataFrame({
        "Name": ["John", "Mary", "David", "Sam", "Alex"],
        "Age": [21, 25, 30, 28, 35],
        "Salary": [20000, 30000, 40000, 35000, 45000]
    })

    result = analyze_csv(df)

    assert "quality_score" in result
    assert "data_quality" in result
    assert "validation" in result
    assert "anomaly_detection" in result
    assert "profiling" in result


def test_analyzer_rejects_empty_dataset():

    df = pd.DataFrame()

    with pytest.raises(ValueError):
        analyze_csv(df)


def test_analyzer_detects_missing_values():

    df = pd.DataFrame({
        "Name": ["John", None, "David"],
        "Age": [21, 25, 30]
    })

    result = analyze_csv(df)

    assert result["data_quality"]["total_missing_values"] == 1
