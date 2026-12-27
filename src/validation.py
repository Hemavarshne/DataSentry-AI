
import re
import numpy as np
import pandas as pd


def validate_data(df):

    if df is None or df.empty:
        raise ValueError("A non-empty dataset is required.")

    issues = []

    def add_issue(index, column, value, message, severity="Medium"):

        issues.append({
            "row_index": str(index),
            "column": str(column),
            "value": None if pd.isna(value) else str(value),
            "issue": message,
            "severity": severity
        })

    for column in df.columns:

        series = df[column]

        for index, value in series.items():

            if pd.isna(value):
                add_issue(index, column, value, "Missing value", "High")
                continue

            if isinstance(value, str) and not value.strip():
                add_issue(index, column, value, "Blank text value", "Medium")

            if isinstance(value, (int, float, np.number)) and not isinstance(value, bool):

                if not np.isfinite(value):
                    add_issue(index, column, value, "Infinite numeric value", "High")

                name = str(column).lower()

                if any(word in name for word in (
                    "age", "salary", "income", "price",
                    "amount", "quantity", "cost"
                )):
                    if np.isfinite(value) and value < 0:
                        add_issue(
                            index, column, value,
                            "Negative value in a normally non-negative field",
                            "High"
                        )

                if "age" in name and np.isfinite(value) and value > 120:
                    add_issue(index, column, value, "Age exceeds 120", "High")

                if (
                    ("percent" in name or "percentage" in name)
                    and np.isfinite(value)
                    and not 0 <= value <= 100
                ):
                    add_issue(index, column, value, "Percentage outside 0 to 100", "Medium")

            if "email" in str(column).lower():

                if not re.fullmatch(
                    r"[^@\s]+@[^@\s]+\.[^@\s]+",
                    str(value).strip()
                ):
                    add_issue(index, column, value, "Invalid email format", "High")

    duplicate_mask = df.duplicated(keep=False)

    for index in df.index[duplicate_mask]:
        add_issue(index, "ALL_COLUMNS", None, "Duplicate row", "Low")

    counts = {
        level: sum(
            issue["severity"] == level for issue in issues
        )
        for level in ("High", "Medium", "Low")
    }

    return {
        "total_issues": len(issues),
        "high_severity": counts["High"],
        "medium_severity": counts["Medium"],
        "low_severity": counts["Low"],
        "issues": issues
    }
