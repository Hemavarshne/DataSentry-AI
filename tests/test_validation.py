
import pandas as pd

from src.validation import validate_data
from src.validation_rules import apply_custom_rules


def test_missing_value_detection():

    df = pd.DataFrame({
        "Name": ["John", None],
        "Age": [25, 30]
    })

    result = validate_data(df)

    assert result["total_issues"] >= 1


def test_invalid_email_detection():

    df = pd.DataFrame({
        "Email": ["john@gmail.com", "invalid-email"]
    })

    result = validate_data(df)

    assert any(
        issue["issue"] == "Invalid email format"
        for issue in result["issues"]
    )


def test_duplicate_detection():

    df = pd.DataFrame({
        "Name": ["John", "John"],
        "Age": [25, 25]
    })

    result = validate_data(df)

    assert any(
        issue["issue"] == "Duplicate row"
        for issue in result["issues"]
    )


def test_custom_minimum_rule():

    df = pd.DataFrame({
        "Age": [15, 20, 25]
    })

    result = apply_custom_rules(
        df,
        [{
            "column": "Age",
            "type": "minimum",
            "value": 18,
            "severity": "High"
        }]
    )

    assert result["total_issues"] == 1
