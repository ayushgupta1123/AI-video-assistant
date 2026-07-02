"""Generate a downloadable PDF report from a completed analysis result."""

import io
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.colors import HexColor


def _clean(text: str) -> str:
    """Escape text minimally for ReportLab's Paragraph (basic HTML-like markup)."""
    if not text:
        return ""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("\n", "<br/>")
    )


def build_pdf_report(result: dict) -> bytes:
    """Build a PDF report (bytes) from a pipeline result dict."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "TitleStyle", parent=styles["Title"], textColor=HexColor("#7c3aed"), alignment=TA_LEFT
    )
    heading_style = ParagraphStyle(
        "HeadingStyle", parent=styles["Heading2"], textColor=HexColor("#1a1a25"), spaceBefore=14
    )
    body_style = ParagraphStyle("BodyStyle", parent=styles["BodyText"], leading=16)

    story = [
        Paragraph("EchoScribe AI — Meeting Report", title_style),
        Spacer(1, 4),
        Paragraph(_clean(result.get("title", "Untitled Session")), styles["Heading3"]),
        HRFlowable(width="100%", color=HexColor("#e0e0e0"), spaceAfter=10, spaceBefore=6),
        Paragraph("Summary", heading_style),
        Paragraph(_clean(result.get("summary", "")), body_style),
        Paragraph("Action Items", heading_style),
        Paragraph(_clean(result.get("action_items", "")), body_style),
        Paragraph("Key Decisions", heading_style),
        Paragraph(_clean(result.get("key_decisions", "")), body_style),
        Paragraph("Open Questions", heading_style),
        Paragraph(_clean(result.get("open_questions", "")), body_style),
        Paragraph("Full Transcript", heading_style),
        Paragraph(_clean(result.get("transcript", "")), body_style),
    ]

    doc.build(story)
    return buffer.getvalue()
