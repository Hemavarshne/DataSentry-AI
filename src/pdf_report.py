
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


def generate_pdf_report(report, ai_insights=None):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=16 * mm,
        leftMargin=16 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm
    )

    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="SmallCell",
            parent=styles["BodyText"],
            fontSize=8,
            leading=10
        )
    )

    story = [
        Paragraph("DataSentry AI", styles["Title"]),
        Paragraph(
            "Data Quality and Anomaly Analysis Report",
            styles["Heading2"]
        ),
        Spacer(1, 8)
    ]

    info = report.get("dataset_information", {})

    story.append(
        Paragraph(
            f"<b>Overall Data Quality Score:</b> "
            f"{report.get('quality_score', 0)}/100",
            styles["Heading2"]
        )
    )

    story.append(
        Paragraph(
            f"Rows: {info.get('rows', 0)} | "
            f"Columns: {info.get('columns', 0)}",
            styles["BodyText"]
        )
    )

    dimensions = report.get(
        "quality_dimensions", {}
    ).get("dimension_scores", {})

    if dimensions:

        story.append(
            Paragraph("Quality Dimensions", styles["Heading2"])
        )

        data = [["Dimension", "Score"]]

        for key, value in dimensions.items():
            data.append([key.title(), f"{value}%"])

        table = Table(
            data,
            colWidths=[85 * mm, 55 * mm]
        )

        table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 6)
            ])
        )

        story.append(table)

    quality = report.get("data_quality", {})

    story.append(
        Paragraph("Data Quality Summary", styles["Heading2"])
    )

    story.append(
        Paragraph(
            f"Missing values: {quality.get('total_missing_values', 0)}<br/>"
            f"Duplicate rows: {quality.get('duplicate_rows', 0)}",
            styles["BodyText"]
        )
    )

    validation = report.get("validation", {})

    story.append(
        Paragraph("Validation Findings", styles["Heading2"])
    )

    story.append(
        Paragraph(
            f"Total issues: {validation.get('total_issues', 0)} | "
            f"High: {validation.get('high_severity', 0)} | "
            f"Medium: {validation.get('medium_severity', 0)} | "
            f"Low: {validation.get('low_severity', 0)}",
            styles["BodyText"]
        )
    )

    issues = validation.get("issues", [])[:80]

    if issues:

        data = [["Row", "Column", "Issue", "Severity"]]

        for item in issues:

            data.append([
                escape(str(item.get("row_index", ""))),
                escape(str(item.get("column", ""))),
                Paragraph(
                    escape(str(item.get("issue", ""))),
                    styles["SmallCell"]
                ),
                escape(str(item.get("severity", "")))
            ])

        table = Table(
            data,
            repeatRows=1,
            colWidths=[
                18 * mm,
                35 * mm,
                90 * mm,
                22 * mm
            ]
        )

        table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 4)
            ])
        )

        story.append(table)

    anomaly = report.get("anomaly_detection", {})

    story.append(
        Paragraph("Anomaly Detection", styles["Heading2"])
    )

    story.append(
        Paragraph(
            f"Detected unusual records: "
            f"{anomaly.get('anomaly_count', 0)}. "
            "Anomalies are statistically unusual observations "
            "and are not necessarily errors.",
            styles["BodyText"]
        )
    )

    if ai_insights:

        story.append(
            Paragraph("AI-Powered Insights", styles["Heading2"])
        )

        for paragraph in str(ai_insights).splitlines():

            if paragraph.strip():

                story.append(
                    Paragraph(
                        escape(paragraph),
                        styles["BodyText"]
                    )
                )

                story.append(Spacer(1, 4))

    doc.build(story)

    return buffer.getvalue()
