
from src.data_quality import analyze_data
from src.anomaly_detector import detect_anomalies
from src.validation import validate_data
from src.profiler import profile_data
from src.quality_scorer import calculate_quality_score


def analyze_csv(df):

    if df is None or df.empty:
        raise ValueError("The uploaded dataset is empty.")

    if len(df.columns) == 0:
        raise ValueError("The dataset has no columns.")

    if df.columns.duplicated().any():
        raise ValueError("Duplicate column names are not supported.")

    quality = analyze_data(df)

    validation = validate_data(df)

    scoring = calculate_quality_score(
        df,
        validation
    )

    return {
        "quality_score": scoring["overall_score"],
        "quality_dimensions": scoring,
        "dataset_information": {
            "rows": int(len(df)),
            "columns": int(len(df.columns))
        },
        "data_quality": quality,
        "anomaly_detection": detect_anomalies(df),
        "validation": validation,
        "profiling": profile_data(df)
    }
