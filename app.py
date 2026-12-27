
import hashlib
import json
import io

import pandas as pd
import plotly.express as px
import streamlit as st

from src.analyzer import analyze_csv
from src.ai_insights import generate_ai_insights
from src.pdf_report import generate_pdf_report
from src.validation_rules import apply_custom_rules


st.set_page_config(
    page_title="DataSentry AI",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ DataSentry AI")

st.caption(
    "Intelligent Data Quality Analysis and Anomaly Detection Platform"
)

for key, default in {
    "dataset_hash": None,
    "custom_validation_rules": [],
    "custom_validation_report": None,
    "ai_insights": None
}.items():

    if key not in st.session_state:
        st.session_state[key] = default


with st.sidebar:

    st.title("DataSentry AI")

    st.markdown("""
    **Platform Features**

    - CSV Dataset Upload
    - Data Quality Analysis
    - Automatic Validation
    - Anomaly Detection
    - Statistical Profiling
    - Custom Validation
    - AI-Powered Insights
    - Downloadable Reports
    """)

    st.caption("Python | Pandas | Scikit-learn | Streamlit")


# ==================================================
# UPLOAD
# ==================================================

st.header("📂 Upload Dataset")

uploaded = st.file_uploader(
    "Upload CSV file",
    type=["csv"]
)

if uploaded is None:

    st.info("Upload a CSV file to begin.")

    st.stop()


raw = uploaded.getvalue()

dataset_hash = hashlib.sha256(raw).hexdigest()

try:

    df = pd.read_csv(io.BytesIO(raw))

except Exception as error:

    st.error(f"Unable to read CSV: {error}")

    st.stop()


if df.empty:

    st.error("The uploaded dataset is empty.")

    st.stop()


if df.columns.duplicated().any():

    st.error("Duplicate column names detected.")

    st.stop()


if st.session_state.dataset_hash != dataset_hash:

    st.session_state.dataset_hash = dataset_hash

    st.session_state.custom_validation_rules = []

    st.session_state.custom_validation_report = None

    st.session_state.ai_insights = None


# ==================================================
# ANALYSIS
# ==================================================

try:

    report = analyze_csv(df)

except Exception as error:

    st.error(f"Analysis failed: {error}")

    st.exception(error)

    st.stop()


# ==================================================
# DATASET PREVIEW
# ==================================================

st.divider()

st.header("📋 Dataset Preview")

c1, c2, c3 = st.columns(3)

c1.metric("Total Rows", len(df))

c2.metric("Total Columns", len(df.columns))

c3.metric(
    "Memory Usage",
    f"{df.memory_usage(deep=True).sum()/1024:.2f} KB"
)

st.dataframe(
    df.head(100),
    use_container_width=True,
    hide_index=True
)


# ==================================================
# QUALITY OVERVIEW
# ==================================================

st.divider()

st.header("📊 Data Quality Overview")

score = report["quality_score"]

a, b, c, d = st.columns(4)

a.metric("Quality Score", f"{score}/100")

b.metric(
    "Missing Values",
    report["data_quality"]["total_missing_values"]
)

c.metric(
    "Duplicate Rows",
    report["data_quality"]["duplicate_rows"]
)

d.metric(
    "Anomalies",
    report["anomaly_detection"]["anomaly_count"]
)

st.progress(max(0.0, min(1.0, score / 100)))

st.caption(
    "This score is a weighted heuristic, not a universal certification."
)

dimensions = report["quality_dimensions"]["dimension_scores"]

dimension_df = pd.DataFrame({
    "Dimension": [name.title() for name in dimensions],
    "Score": list(dimensions.values())
})

st.subheader("Quality Dimension Scores")

fig = px.bar(
    dimension_df,
    x="Dimension",
    y="Score",
    range_y=[0, 100],
    text_auto=".1f"
)

st.plotly_chart(fig, use_container_width=True)


# ==================================================
# MISSING VALUES
# ==================================================

st.divider()

st.header("🔍 Missing Value Analysis")

missing = df.isna().sum()

missing = missing[missing > 0]

if missing.empty:

    st.success("No missing values detected.")

else:

    missing_df = pd.DataFrame({
        "Column": missing.index.astype(str),
        "Missing Values": missing.values,
        "Missing Percentage": (
            missing.values / len(df) * 100
        ).round(2)
    })

    st.dataframe(
        missing_df,
        use_container_width=True,
        hide_index=True
    )

    fig = px.bar(
        missing_df,
        x="Column",
        y="Missing Values"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==================================================
# AUTOMATIC VALIDATION
# ==================================================

st.divider()

st.header("🔎 Automatic Data Validation")

validation = report["validation"]

a, b, c, d = st.columns(4)

a.metric("Total Issues", validation["total_issues"])

b.metric("High", validation["high_severity"])

c.metric("Medium", validation["medium_severity"])

d.metric("Low", validation["low_severity"])

if validation["issues"]:

    validation_df = pd.DataFrame(
        validation["issues"]
    )

    st.dataframe(
        validation_df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Validation CSV",
        validation_df.to_csv(index=False).encode("utf-8"),
        "datasentry_validation.csv",
        "text/csv"
    )

else:

    st.success("No automatic validation issues detected.")


# ==================================================
# CUSTOM VALIDATION
# ==================================================

st.divider()

st.header("⚙️ Custom Validation Rules")

with st.form("rule_form"):

    column = st.selectbox(
        "Select Column",
        list(df.columns)
    )

    rule_type = st.selectbox(
        "Rule Type",
        [
            "minimum",
            "maximum",
            "allowed_values",
            "required"
        ],
        format_func=lambda value: {
            "minimum": "Minimum Value",
            "maximum": "Maximum Value",
            "allowed_values": "Allowed Values",
            "required": "Required Field"
        }[value]
    )

    rule_value = st.text_input(
        "Rule Value",
        placeholder="Example: 18 or HR, IT, Finance"
    )

    severity = st.selectbox(
        "Severity",
        ["High", "Medium", "Low"]
    )

    add_rule = st.form_submit_button("Add Rule")

if add_rule:

    try:

        rule = {
            "column": column,
            "type": rule_type,
            "severity": severity
        }

        if rule_type in ("minimum", "maximum"):

            if not rule_value.strip():
                raise ValueError("Enter a numerical limit.")

            rule["value"] = float(rule_value)

        elif rule_type == "allowed_values":

            values = [
                value.strip()
                for value in rule_value.split(",")
                if value.strip()
            ]

            if not values:
                raise ValueError("Enter allowed values.")

            rule["values"] = values

        st.session_state.custom_validation_rules.append(rule)

        st.session_state.custom_validation_report = None

        st.success("Rule added successfully.")

    except ValueError as error:

        st.error(str(error))


rules = st.session_state.custom_validation_rules

if rules:

    st.subheader("Configured Rules")

    st.dataframe(
        pd.DataFrame(rules),
        use_container_width=True,
        hide_index=True
    )

    col1, col2 = st.columns(2)

    if col1.button("Run Custom Validation", type="primary"):

        st.session_state.custom_validation_report = (
            apply_custom_rules(df, rules)
        )

    if col2.button("Clear All Rules"):

        st.session_state.custom_validation_rules = []

        st.session_state.custom_validation_report = None

        st.rerun()


custom_report = st.session_state.custom_validation_report

if custom_report is not None:

    st.metric(
        "Custom Validation Issues",
        custom_report["total_issues"]
    )

    if custom_report["issues"]:

        custom_df = pd.DataFrame(
            custom_report["issues"]
        )

        st.dataframe(
            custom_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Custom Validation CSV",
            custom_df.to_csv(index=False).encode("utf-8"),
            "datasentry_custom_validation.csv",
            "text/csv"
        )

    else:

        st.success("All records passed your custom rules.")

elif not rules:

    st.info("Create your first custom rule above.")


# ==================================================
# ANOMALY DETECTION
# ==================================================

st.divider()

st.header("🚨 Anomaly Detection")

anomaly = report["anomaly_detection"]

st.metric(
    "Unusual Records Detected",
    anomaly["anomaly_count"]
)

st.caption(
    "Anomalies are statistically unusual records, "
    "not necessarily incorrect records."
)

if anomaly["anomaly_positions"]:

    st.dataframe(
        df.iloc[anomaly["anomaly_positions"]],
        use_container_width=True
    )

else:

    st.info(anomaly["message"])


# ==================================================
# PROFILING
# ==================================================

st.divider()

st.header("📈 Statistical Profiling")

for profile in report["profiling"]["columns"]:

    with st.expander(
        f"{profile['column']} ({profile['data_type']})"
    ):

        c1, c2, c3 = st.columns(3)

        c1.metric("Missing", profile["missing_values"])

        c2.metric("Unique", profile["unique_values"])

        c3.metric(
            "Missing %",
            f"{profile['missing_percentage']}%"
        )

        if profile.get("statistics"):

            st.json(profile["statistics"])

        elif profile.get("top_values"):

            st.dataframe(
                pd.DataFrame(profile["top_values"]),
                hide_index=True
            )


# ==================================================
# VISUALIZATION
# ==================================================

st.divider()

st.header("📉 Numerical Visualization")

numeric_columns = list(
    df.select_dtypes(include="number").columns
)

if numeric_columns:

    selected = st.selectbox(
        "Select Numerical Column",
        numeric_columns
    )

    values = pd.to_numeric(
        df[selected],
        errors="coerce"
    ).dropna()

    if not values.empty:

        chart_df = pd.DataFrame({
            selected: values
        })

        fig = px.histogram(
            chart_df,
            x=selected,
            nbins=30
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    if len(numeric_columns) > 1:

        st.subheader("Correlation Matrix")

        correlation = df[numeric_columns].corr()

        fig = px.imshow(
            correlation,
            text_auto=True,
            aspect="auto"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

else:

    st.info("No numerical columns available.")


# ==================================================
# AI INSIGHTS
# ==================================================

st.divider()

st.header("🤖 AI-Powered Insights")

st.write(
    "Generate explanations and recommendations based on the "
    "dataset analysis."
)

st.caption(
    "AI sends aggregated metrics and column-level summaries to Groq, "
    "not the original CSV records. Column names and summaries may "
    "still contain sensitive information."
)

if st.button("Generate AI Insights"):

    with st.spinner("Generating AI insights..."):

        try:

            st.session_state.ai_insights = (
                generate_ai_insights(report)
            )

        except Exception as error:

            st.error(f"AI insights failed: {error}")


if st.session_state.ai_insights:

    st.markdown(
        st.session_state.ai_insights
    )


# ==================================================
# DOWNLOAD REPORTS
# ==================================================

st.divider()

st.header("📥 Download Reports")

json_data = json.dumps(
    report,
    indent=4,
    default=str
)

st.download_button(
    "Download JSON Report",
    json_data,
    "datasentry_report.json",
    "application/json",
    use_container_width=True
)

pdf_data = generate_pdf_report(
    report,
    st.session_state.ai_insights
)

st.download_button(
    "Download PDF Report",
    pdf_data,
    "datasentry_report.pdf",
    "application/pdf",
    use_container_width=True
)


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.markdown(
    """
    <div style="text-align:center;">
        <b>DataSentry AI</b><br>
        Intelligent Data Quality and Anomaly Detection Platform
    </div>
    """,
    unsafe_allow_html=True
)
