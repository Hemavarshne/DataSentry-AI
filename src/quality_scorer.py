
import pandas as pd


def calculate_quality_score(df, validation_report=None):

    if df is None or df.empty:
        raise ValueError("A non-empty dataset is required.")

    rows, cols = df.shape
    cells = rows * cols

    missing = int(df.isna().sum().sum())

    completeness = 100 * (1 - missing / cells)

    duplicates = int(df.duplicated().sum())

    uniqueness = 100 * (1 - duplicates / rows)

    issues = (validation_report or {}).get("issues", [])

    invalid_cells = set()

    for issue in issues:

        if issue.get("issue") in (
            "Duplicate row",
            "Missing value"
        ):
            continue

        column = issue.get("column")

        if column in df.columns:
            invalid_cells.add((
                str(issue.get("row_index")),
                str(column)
            ))

    validity = 100 * (
        1 - min(len(invalid_cells), cells) / cells
    )

    text_columns = df.select_dtypes(
        include=["object", "string"]
    ).columns

    checked = 0
    inconsistent = 0

    for column in text_columns:

        values = df[column].dropna().astype(str)

        checked += len(values)

        inconsistent += int(
            (values != values.str.strip()).sum()
        )

    consistency = (
        100 if checked == 0
        else 100 * (1 - inconsistent / checked)
    )

    weights = {
        "completeness": 30,
        "uniqueness": 25,
        "validity": 25,
        "consistency": 20
    }

    dimensions = {
        "completeness": round(completeness, 2),
        "uniqueness": round(uniqueness, 2),
        "validity": round(validity, 2),
        "consistency": round(consistency, 2)
    }

    overall = sum(
        dimensions[key] * weights[key] / 100
        for key in weights
    )

    return {
        "overall_score": round(
            max(0.0, min(100.0, overall)), 2
        ),
        "dimension_scores": dimensions,
        "weights": weights,
        "measurements": {
            "total_cells": cells,
            "missing_cells": missing,
            "duplicate_rows": duplicates,
            "invalid_cells": len(invalid_cells),
            "text_cells_checked": checked,
            "text_cells_with_whitespace": inconsistent
        }
    }
