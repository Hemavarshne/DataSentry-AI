
# DataSentry AI

Intelligent Data Quality Analysis and Anomaly Detection Platform.

## Features

- CSV dataset upload
- Data quality analysis
- Missing-value detection
- Duplicate record detection
- Automatic data validation
- Custom business validation rules
- Isolation Forest anomaly detection
- Statistical profiling
- Weighted quality scoring
- AI-powered explanations
- Interactive charts
- PDF and JSON reports

## Technology Stack

- Python
- Pandas
- NumPy
- Scikit-learn
- Streamlit
- Plotly
- FastAPI (planned extension, not currently integrated)
- Groq API
- ReportLab
- Pytest

## Installation

```bash
python -m venv venv
```

Activate on Windows Git Bash:

```bash
source venv/Scripts/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run

```bash
streamlit run app.py
```

## Test

```bash
python -m pytest tests -v
```

## Quality Scoring

- Completeness: 30%
- Uniqueness: 25%
- Validity: 25%
- Consistency: 20%

The score is a heuristic indicator, not a universal certification.

## AI Configuration

Copy `.env.example` to `.env` and add your own Groq API key.

Never upload `.env` or confidential datasets to GitHub.

## Privacy

The original CSV rows are processed locally. When AI insights are requested, aggregated analysis metrics and column-level summaries are sent to Groq.

## Limitations

Automatic validation uses general heuristics. Review findings against the business meaning of your dataset.

Anomaly detection identifies unusual observations, not necessarily errors.
