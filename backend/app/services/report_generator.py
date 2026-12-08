"""Generates a one-page PDF report for a saved analysis."""
from __future__ import annotations

from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image as PdfImage
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.models.schemas import AnalysisResult

PREDICTION_LABELS = {
    "ai_generated": "AI Generated",
    "human_created": "Human Artwork",
    "ai_edited": "AI Edited",
    "undetermined": "Unable to Determine",
}


def build_pdf_report(result: AnalysisResult, thumbnail_path: str | None) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=LETTER, topMargin=0.6 * inch, bottomMargin=0.6 * inch)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("AI Art Detector — Analysis Report", styles["Title"]))
    story.append(Spacer(1, 12))

    if thumbnail_path:
        try:
            story.append(PdfImage(thumbnail_path, width=2.0 * inch, height=2.0 * inch))
            story.append(Spacer(1, 12))
        except Exception:
            pass

    prediction_label = PREDICTION_LABELS.get(result.prediction.value, result.prediction.value)
    summary_data = [
        ["File name", result.file_name],
        ["Prediction", prediction_label],
        ["Confidence", f"{result.confidence:.1f}%"],
        ["AI probability", f"{result.ai_probability * 100:.1f}%"],
        ["Human probability", f"{result.human_probability * 100:.1f}%"],
        ["Analyzed at", result.analyzed_at],
    ]
    table = Table(summary_data, colWidths=[1.8 * inch, 4.0 * inch])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f1f1f6")),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#dddddd")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(table)
    story.append(Spacer(1, 16))

    story.append(Paragraph("Explanation", styles["Heading2"]))
    story.append(Paragraph(result.explanation, styles["BodyText"]))
    story.append(Spacer(1, 16))

    story.append(Paragraph("Detector Breakdown", styles["Heading2"]))
    detector_rows = [["Detector", "Weight", "AI probability", "Available"]]
    for detector in result.detectors:
        detector_rows.append(
            [
                detector.name,
                f"{detector.weight * 100:.1f}%",
                f"{detector.ai_probability * 100:.1f}%" if detector.ai_probability is not None else "n/a",
                "Yes" if detector.available else "No",
            ]
        )
    detector_table = Table(detector_rows, colWidths=[1.6 * inch, 1.2 * inch, 1.6 * inch, 1.2 * inch])
    detector_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#6366F1")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#dddddd")),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(detector_table)
    story.append(Spacer(1, 16))

    if result.metadata.generator_detected or result.metadata.software_tag:
        story.append(Paragraph("Metadata", styles["Heading2"]))
        meta_lines = []
        if result.metadata.generator_detected:
            meta_lines.append(f"Generator detected: {result.metadata.generator_detected}")
        if result.metadata.editing_software_detected:
            meta_lines.append(f"Editing software: {result.metadata.editing_software_detected}")
        if result.metadata.software_tag:
            meta_lines.append(f"Software tag: {result.metadata.software_tag}")
        story.append(Paragraph("<br/>".join(meta_lines), styles["BodyText"]))

    doc.build(story)
    return buffer.getvalue()
