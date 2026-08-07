"""
utils/report_generator.py
--------------------------
Generates a PDF interview report for a session using ReportLab.
Used by the "Export Interview Report as PDF" feature.
"""

from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle


def build_session_report_pdf(user, session, qa_rows):
    """
    qa_rows: list of dicts: {question, answer, feedback, score}
    Returns BytesIO containing the PDF.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=20 * mm, bottomMargin=20 * mm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleStyle", parent=styles["Title"], textColor=colors.HexColor("#4f46e5"))
    heading_style = styles["Heading3"]
    body_style = styles["BodyText"]

    elements = []
    elements.append(Paragraph("AI Interview Preparation Platform", title_style))
    elements.append(Paragraph("Interview Performance Report", styles["Heading2"]))
    elements.append(Spacer(1, 8))

    meta = [
        ["Candidate", user.name],
        ["Email", user.email],
        ["Category", session.category],
        ["Difficulty", session.difficulty],
        ["Date", session.date.strftime("%d %b %Y, %H:%M")],
        ["Overall Score", f"{session.score} / 100"],
        ["Duration", f"{session.duration} sec"],
    ]
    meta_table = Table(meta, colWidths=[120, 300])
    meta_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#eef2ff")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#c7d2fe")),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    elements.append(meta_table)
    elements.append(Spacer(1, 16))

    elements.append(Paragraph("Question-wise Breakdown", styles["Heading2"]))
    elements.append(Spacer(1, 6))

    for i, row in enumerate(qa_rows, start=1):
        elements.append(Paragraph(f"Q{i}. {row['question']}", heading_style))
        elements.append(Paragraph(f"<b>Your Answer:</b> {row['answer'] or '(no answer submitted)'}", body_style))
        elements.append(Paragraph(f"<b>AI Feedback:</b> {row['feedback']}", body_style))
        elements.append(Paragraph(f"<b>Score:</b> {row['score']} / 100", body_style))
        elements.append(Spacer(1, 10))

    doc.build(elements)
    buffer.seek(0)
    return buffer
