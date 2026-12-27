
import pandas as pd
import pytest

from src.analyzer import analyze_csv
from src.quality_scorer import calculate_quality_score


def test_clean_dataset():

    df = pd.DataFrame({
        "Name": ["A", "B", "C", "D", "E"],
        "Age": [21, 22, 23, 24, 25],
        "Salary": [20000, 25000, 30000, 35000, 40000]
    })

    report = analyze_csv(df)

    assert report["quality_score"] == 100.0


def test_missing_value_reduces_score():

    df = pd.DataFrame({
        "Name": ["A", None, "C"],
        "Age": [20, 30, 40]
    })

    report = analyze_csv(df)

    assert report["quality_score"] < 100


def test_quality_score_range():

    df = pd.DataFrame({
        "Age": [20, 25, 30, 35, 40]
    })

    result = calculate_quality_score(df)

    assert 0 <= result["overall_score"] <= 100


def test_empty_dataset_rejected():

    with pytest.raises(ValueError):
        analyze_csv(pd.DataFrame())
