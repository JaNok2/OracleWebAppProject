"""
PDF report generation for the restaurant reservation app.

Three report types:
1. Plain reservation list        (generate_pdf_report)
2. Reservations grouped by date  (generate_grouped_pdf_report)
3. Monthly chart report          (generate_chart_pdf_report)
"""
from datetime import datetime
from io import BytesIO

import matplotlib
import oracledb
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import (
    Image,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# Use a non-interactive backend so charts render without a display server
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def _build_styles():
    """Shared ReportLab styles used across reports."""
    styles = getSampleStyleSheet()
    styles["Title"].textColor = colors.HexColor("#303f9f")
    styles["Title"].fontSize = 24

    subtitle = ParagraphStyle(
        name="Subtitle",
        parent=styles["Normal"],
        fontSize=12,
        textColor=colors.gray,
        alignment=1,  # center
    )
    return styles, subtitle


def _base_table_style():
    """Default table styling used by every report."""
    return TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#455a64")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 12),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
        ("ALIGN", (0, 1), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 1), (-1, -1), 10),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.lightgrey]),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
    ])


def generate_pdf_report(output_path, db_config):
    """Generate a PDF report listing every reservation."""
    conn = cursor = None
    try:
        conn = oracledb.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT r.reservation_id, c.name, r.table_id, r.reservation_date, r.guest_count
              FROM Reservation r
              JOIN Customer c ON r.customer_id = c.customer_id
             ORDER BY r.reservation_date
        """)
        data = cursor.fetchall()

        table_data = [["Reservation ID", "Customer Name", "Table", "Date", "Guests"]]
        for row in data:
            table_data.append([
                row[0], row[1], row[2],
                row[3].strftime("%Y-%m-%d %H:%M") if row[3] else "",
                row[4],
            ])

        styles, subtitle_style = _build_styles()

        pdf = SimpleDocTemplate(output_path, pagesize=letter)
        elements = [
            Paragraph("Restaurant Reservation Report", styles["Title"]),
            Spacer(1, 10),
            Paragraph(f"Generated on {datetime.now():%Y-%m-%d %H:%M:%S}", subtitle_style),
            Spacer(1, 20),
        ]
        data_table = Table(table_data)
        data_table.setStyle(_base_table_style())
        elements.append(data_table)

        pdf.build(elements)
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def generate_grouped_pdf_report(output_path, db_config):
    """Generate a PDF with reservations grouped by date."""
    conn = cursor = None
    try:
        conn = oracledb.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT TO_CHAR(r.reservation_date, 'YYYY-MM-DD') AS reservation_date,
                   c.name, r.table_id, r.guest_count
              FROM Reservation r
              JOIN Customer c ON r.customer_id = c.customer_id
             ORDER BY reservation_date
        """)
        data = cursor.fetchall()

        grouped = {}
        for date, name, table_id, guest_count in data:
            grouped.setdefault(date, []).append([name, table_id, guest_count])

        styles, _ = _build_styles()
        styles["Title"].fontSize = 20

        pdf = SimpleDocTemplate(output_path, pagesize=letter)
        elements = [
            Paragraph("Grouped Reservation Report", styles["Title"]),
            Spacer(1, 20),
        ]

        for date, reservations in grouped.items():
            elements.append(Paragraph(f"Date: {date}", styles["Heading2"]))
            elements.append(Spacer(1, 10))

            table_data = [["Customer Name", "Table", "Guests"]] + reservations
            t = Table(table_data)
            t.setStyle(_base_table_style())
            elements.append(t)
            elements.append(Spacer(1, 20))

        pdf.build(elements)
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def generate_chart_pdf_report(output_path, db_config):
    """Generate a PDF with a bar chart of reservations per month."""
    conn = cursor = None
    buffer = None
    try:
        conn = oracledb.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT TO_CHAR(reservation_date, 'YYYY-MM') AS month, COUNT(*)
              FROM Reservation
             GROUP BY TO_CHAR(reservation_date, 'YYYY-MM')
             ORDER BY month
        """)
        data = cursor.fetchall()

        months = [row[0] for row in data]
        counts = [row[1] for row in data]

        plt.figure(figsize=(10, 6))
        plt.bar(months, counts, color="skyblue", edgecolor="black")
        plt.title("Reservations per Month", fontsize=16)
        plt.xlabel("Month", fontsize=12)
        plt.ylabel("Number of Reservations", fontsize=12)
        plt.xticks(rotation=45)
        plt.tight_layout()

        buffer = BytesIO()
        plt.savefig(buffer, format="png")
        buffer.seek(0)
        plt.close()

        styles, _ = _build_styles()
        pdf = SimpleDocTemplate(output_path, pagesize=letter)
        elements = [
            Paragraph("Reservation Chart Report", styles["Title"]),
            Spacer(1, 20),
            Image(buffer, 500, 300),
        ]
        pdf.build(elements)
    finally:
        if buffer:
            buffer.close()
        if cursor:
            cursor.close()
        if conn:
            conn.close()
