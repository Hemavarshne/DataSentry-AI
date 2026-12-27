
import pandas as pd


def apply_custom_rules(df, rules):

    issues = []

    for rule in rules:

        column = rule.get("column")
        rule_type = rule.get("type")
        severity = rule.get("severity", "Medium")

        if column not in df.columns:
            continue

        series = df[column]

        def add(index, value, message):

            issues.append({
                "row_index": str(index),
                "column": str(column),
                "value": None if pd.isna(value) else str(value),
                "issue": message,
                "severity": severity
            })

        if rule_type in ("minimum", "maximum"):

            numeric = pd.to_numeric(
                series, errors="coerce"
            )

            nonblank = (
                series.notna()
                & series.astype(str).str.strip().ne("")
            )

            invalid_numeric = nonblank & numeric.isna()

            for index in series.index[invalid_numeric]:
                add(index, series.loc[index], "Value is not numeric")

            if rule_type == "minimum":

                bad = numeric.notna() & (
                    numeric < float(rule["value"])
                )

                message = f"Value is below minimum {rule['value']}"

            else:

                bad = numeric.notna() & (
                    numeric > float(rule["value"])
                )

                message = f"Value exceeds maximum {rule['value']}"

            for index in series.index[bad]:
                add(index, series.loc[index], message)

        elif rule_type == "allowed_values":

            allowed = {
                str(value).strip().casefold()
                for value in rule.get("values", [])
            }

            bad = (
                series.notna()
                & ~series.astype(str).str.strip().str.casefold().isin(allowed)
            )

            for index in series.index[bad]:
                add(
                    index,
                    series.loc[index],
                    "Value is not in the allowed values list"
                )

        elif rule_type == "required":

            bad = (
                series.isna()
                | series.astype("string").str.strip().eq("").fillna(False)
            )

            for index in series.index[bad]:
                add(index, series.loc[index], "Required value is missing")

    return {
        "total_issues": len(issues),
        "issues": issues
    }
