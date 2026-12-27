
import pandas as pd
import pytest

from src.profiler import profile_data


def test_profiler_returns_column_information():

    df = pd.DataFrame({
        "Name": ["John", "Mary", "David"],
        "Age": [20, 25, 30]
    })

    result = profile_data(df)

    assert result["total_rows"] == 3
    assert result["total_columns"] == 2
    assert len(result["columns"]) == 2


def test_profiler_detects_missing_values():

    df = pd.DataFrame({
        "Age": [20, None, 30]
    })

    result = profile_data(df)

    assert result["columns"][0]["missing_values"] == 1


def test_profiler_numeric_statistics():

    df = pd.DataFrame({
        "Salary": [10000, 20000, 30000]
    })

    result = profile_data(df)

    statistics = result["columns"][0]["statistics"]

    assert statistics["mean"] == 20000
    assert statistics["minimum"] == 10000
    assert statistics["maximum"] == 30000


def test_profiler_rejects_empty_dataset():

    with pytest.raises(ValueError):
        profile_data(pd.DataFrame())
