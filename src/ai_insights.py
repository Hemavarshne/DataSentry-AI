
import json
import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()


def generate_ai_insights(report):

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "Groq API key not found. Add GROQ_API_KEY to your .env file."
        )

    summary = {
        "quality_score": report.get("quality_score"),
        "quality_dimensions": report.get(
            "quality_dimensions", {}
        ).get("dimension_scores", {}),
        "dataset_information": report.get(
            "dataset_information", {}
        ),
        "missing_values": report.get(
            "data_quality", {}
        ).get("missing_values", {}),
        "duplicate_rows": report.get(
            "data_quality", {}
        ).get("duplicate_rows", 0),
        "validation": {
            "total_issues": report.get(
                "validation", {}
            ).get("total_issues", 0),
            "high_severity": report.get(
                "validation", {}
            ).get("high_severity", 0),
            "medium_severity": report.get(
                "validation", {}
            ).get("medium_severity", 0),
            "low_severity": report.get(
                "validation", {}
            ).get("low_severity", 0)
        },
        "anomaly_count": report.get(
            "anomaly_detection", {}
        ).get("anomaly_count", 0),
        "profile": [
            {
                "column": col.get("column"),
                "type": col.get("data_type"),
                "missing": col.get("missing_values"),
                "statistics": col.get("statistics")
            }
            for col in report.get(
                "profiling", {}
            ).get("columns", [])
        ]
    }

    client = Groq(api_key=api_key)

    response = client.chat.completions.create(
        model=os.getenv(
            "GROQ_MODEL",
            "openai/gpt-oss-20b"
        ),
        messages=[{
            "role": "user",
            "content": (
                "Act as a careful data quality analyst. "
                "Explain the following findings using these headings: "
                "Dataset Health, Major Problems, Anomaly Interpretation, "
                "Risks, Recommended Actions, Final Assessment. "
                "Use simple professional English. Do not invent findings. "
                "Anomalies are not necessarily errors. "
                "Distinguish facts from possible risks.\n\n"
                + json.dumps(summary, indent=2, default=str)
            )
        }],
        temperature=0.2,
        max_tokens=1200
    )

    return response.choices[0].message.content or "No AI response returned."
