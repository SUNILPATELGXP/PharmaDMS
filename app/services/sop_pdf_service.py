
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from sqlalchemy.orm import Session

from app.models import Document, DocumentWorkflow, User


STORAGE_DIR = Path("storage/sop_documents")
STORAGE_DIR.mkdir(parents=True, exist_ok=True)


def generate_sop_pdf(
    db: Session,
    document: Document
) -> str:

    file_name = f"{document.document_number}.pdf"
    file_path = STORAGE_DIR / file_name

    # Fetch workflow history
    workflows = (
        db.query(DocumentWorkflow)
        .filter(
            DocumentWorkflow.document_id == document.id
        )
        .order_by(DocumentWorkflow.id.asc())
        .all()
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "SOPTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=18,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=15,
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#17365D"),
        spaceBefore=12,
        spaceAfter=8,
    )

    normal_style = styles["BodyText"]

    pdf = SimpleDocTemplate(
        str(file_path),
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
    )

    elements = []

    elements.append(
        Paragraph("STANDARD OPERATING PROCEDURE", title_style)
    )

    elements.append(Spacer(1, 10))

    # Document information
    document_data = [
        ["Document Number", document.document_number],
        ["Document Title", document.title],
        ["Document Type", document.document_type],
        ["Current Version", str(document.current_version)],
        ["Document Status", document.status],
        ["Description", document.description or "N/A"],
    ]

    table = Table(
        document_data,
        colWidths=[45 * mm, 115 * mm]
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#DCE6F1")),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.black),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))

    elements.append(table)

    # Approval history
    elements.append(Spacer(1, 20))
    elements.append(
        Paragraph("Approval History", heading_style)
    )

    approval_data = [
        ["Stage", "Action", "User", "Remarks"]
    ]

    for workflow in workflows:
        user = db.query(User).filter(
            User.id == workflow.assigned_to
        ).first()

        approval_data.append([
            workflow.stage or "-",
            workflow.action or "-",
            user.name if user else "Unknown User",
            workflow.remarks or "-",
        ])

    if len(approval_data) == 1:
        approval_data.append([
            "-", "No workflow history", "-", "-"
        ])

    approval_table = Table(
        approval_data,
        colWidths=[30 * mm, 30 * mm, 45 * mm, 55 * mm],
        repeatRows=1,
    )

    approval_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))

    elements.append(approval_table)

    elements.append(Spacer(1, 25))

    elements.append(
        Paragraph(
            "This document was generated electronically "
            "by PharmaDMS.",
            normal_style
        )
    )

    pdf.build(elements)

    return str(file_path)
