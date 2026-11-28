
import os
import re
from datetime import datetime

from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable
)


def generate_weather_pdf(
    city: str,
    analysis: str,
    output_dir: str = "reports"
) -> str:
    """
    Generate a professional PDF weather analysis report.
    Returns the generated PDF file path.
    """

    os.makedirs(output_dir, exist_ok=True)

    # Create a safe filename
    safe_city = re.sub(r"[^a-zA-Z0-9_-]", "_", city)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    filename = f"{safe_city}_weather_report_{timestamp}.pdf"
    file_path = os.path.join(output_dir, filename)

    # Create PDF document
    document = SimpleDocTemplate(
        file_path,
        pagesize=A4,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=20,
        leading=26,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#123B5D"),
        spaceAfter=8
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=10,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#666666"),
        spaceAfter=18
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#176B87"),
        spaceBefore=10,
        spaceAfter=5
    )

    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["BodyText"],
        fontSize=9.5,
        leading=14,
        spaceAfter=6
    )

    story = []

    # Report title
    story.append(
        Paragraph("WEATHER ANALYSIS &amp; STORM REPORT", title_style)
    )

    story.append(
        Paragraph(
            f"Location: {escape(city)}",
            subtitle_style
        )
    )

    # Report generation date and time
    generated_at = datetime.now().strftime("%d %B %Y | %I:%M %p")

    story.append(
        Paragraph(
            f"<b>Report Generated:</b> {escape(generated_at)}",
            body_style
        )
    )

    story.append(Spacer(1, 10))

    story.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=colors.HexColor("#176B87")
        )
    )

    story.append(Spacer(1, 12))

    # Add AI weather analysis
    story.append(
        Paragraph("WEATHER ANALYSIS", heading_style)
    )

    for line in analysis.splitlines():

        clean_line = line.strip()

        if not clean_line:
            story.append(Spacer(1, 5))
            continue

        # Convert section headings into styled headings
        if clean_line.endswith(":") and len(clean_line) < 45:
            heading = escape(clean_line.rstrip(":"))
            story.append(
                Paragraph(heading, heading_style)
            )
        else:
            safe_text = escape(clean_line)
            safe_text = safe_text.replace("\n", "<br/>")

            story.append(
                Paragraph(safe_text, body_style)
            )

    story.append(Spacer(1, 18))

    story.append(
        HRFlowable(
            width="100%",
            thickness=0.7,
            color=colors.lightgrey
        )
    )

    story.append(Spacer(1, 8))

    # Disclaimer
    disclaimer = (
        "<b>Disclaimer:</b> This report is generated using available "
        "weather forecast information and AI-based analysis. "
        "Storm and rainfall risk assessments are estimates, not "
        "guaranteed predictions. Always follow official weather alerts."
    )

    story.append(
        Paragraph(disclaimer, body_style)
    )

    # Build PDF
    document.build(story)

    return file_path
