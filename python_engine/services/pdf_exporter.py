import os
import re
import html
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def generate_pdf_report(report_data: dict, output_path: str) -> str:
    """
    Generates a branded executive PDF report using ReportLab with robust XML escaping.
    """
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    
    # Custom Palette
    teal = colors.HexColor("#00C9A7")
    navy = colors.HexColor("#0D1B2A")
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,
        textColor=navy,
        spaceAfter=6
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#556677"),
        spaceAfter=12
    )

    h2_style = ParagraphStyle(
        'H2Style',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=teal,
        spaceBefore=12,
        spaceAfter=6
    )

    body_style = ParagraphStyle(
        'BodyStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#222222"),
        spaceAfter=6
    )

    story = []

    # Header Title
    raw_title = f"Nexus Dataset Reports — {report_data.get('report_type', 'Dataset').title()} Analysis"
    story.append(Paragraph(html.escape(raw_title), title_style))
    
    filename_escaped = html.escape(str(report_data.get('filename', '')))
    meta_text = f"Dataset File: <b>{filename_escaped}</b> | Rows: <b>{report_data.get('row_count', 0):,}</b> | Columns: <b>{report_data.get('col_count', 0)}</b>"
    story.append(Paragraph(meta_text, subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2, color=teal, spaceBefore=0, spaceAfter=15))

    # Executive Summary Narrative
    story.append(Paragraph("Executive Summary & AI Insights", h2_style))
    raw_narrative = report_data.get("ai_narrative", "")
    
    # Format markdown lines into ReportLab paragraphs
    for line in raw_narrative.split("\n"):
        line = line.strip()
        if not line:
            continue
        if line.startswith("### ") or line.startswith("## ") or line.startswith("# "):
            clean_h = html.escape(line.lstrip("#").strip())
            story.append(Paragraph(clean_h, h2_style))
        else:
            line_escaped = html.escape(line)
            line_formatted = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', line_escaped)
            story.append(Paragraph(line_formatted, body_style))

    story.append(Spacer(1, 15))

    # Detected Anomalies Section
    anomalies = report_data.get("anomalies", [])
    if anomalies:
        story.append(Paragraph(f"Detected Statistical Anomalies ({len(anomalies)})", h2_style))
        
        table_data = [["Column Name", "Outlier Value", "Z-Score Metric"]]
        for a in anomalies[:15]:
            col_name = html.escape(str(a.get("column", "")))
            out_val = html.escape(str(a.get("value", "")))
            z_metric = f"Z = {a.get('z_score')}" if a.get('z_score') else "Outlier"
            table_data.append([col_name, out_val, z_metric])
            
        anom_table = Table(table_data, colWidths=[200, 180, 140])
        anom_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), navy),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor("#F8FAFC")),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
        ]))
        story.append(anom_table)

    doc.build(story)
    return output_path
