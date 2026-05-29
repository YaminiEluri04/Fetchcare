"""
AI Health Report Generator
Generates comprehensive PDF health reports using ReportLab.
"""
import io
from datetime import datetime

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import inch, mm
    from reportlab.lib.colors import HexColor
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False


# Theme colors
CREAM = HexColor('#FFF8E7') if REPORTLAB_AVAILABLE else None
BROWN = HexColor('#C19A6B') if REPORTLAB_AVAILABLE else None
ORANGE = HexColor('#FF9F45') if REPORTLAB_AVAILABLE else None
DARK = HexColor('#2D2D2D') if REPORTLAB_AVAILABLE else None
WHITE = HexColor('#FFFFFF') if REPORTLAB_AVAILABLE else None
LIGHT_GRAY = HexColor('#F5F5F5') if REPORTLAB_AVAILABLE else None


def generate_health_report_pdf(dog, vaccinations, health_data):
    """Generate a PDF health report for a dog."""
    if not REPORTLAB_AVAILABLE:
        return None

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                           topMargin=30*mm, bottomMargin=20*mm,
                           leftMargin=20*mm, rightMargin=20*mm)

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle('CustomTitle', parent=styles['Title'],
                                 fontSize=24, textColor=BROWN, spaceAfter=10,
                                 alignment=TA_CENTER)
    subtitle_style = ParagraphStyle('SubTitle', parent=styles['Normal'],
                                    fontSize=12, textColor=ORANGE, spaceAfter=20,
                                    alignment=TA_CENTER)
    heading_style = ParagraphStyle('CustomHeading', parent=styles['Heading2'],
                                   fontSize=16, textColor=BROWN, spaceBefore=15,
                                   spaceAfter=8)
    body_style = ParagraphStyle('CustomBody', parent=styles['Normal'],
                                fontSize=11, textColor=DARK, spaceAfter=6,
                                leading=16)
    small_style = ParagraphStyle('Small', parent=styles['Normal'],
                                 fontSize=9, textColor=HexColor('#888888'))

    elements = []

    # Header
    elements.append(Paragraph("🐾 FetchCare AI Health Report", title_style))
    elements.append(Paragraph(f"Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", subtitle_style))
    elements.append(HRFlowable(width="100%", thickness=2, color=ORANGE, spaceAfter=15))

    # Dog Profile Section
    elements.append(Paragraph("📋 Dog Profile", heading_style))
    profile_data = [
        ['Name', str(dog.name)],
        ['Breed', str(dog.get_breed_display())],
        ['Age', f"{dog.age} years"],
        ['Weight', f"{dog.weight} kg"],
        ['Gender', str(dog.get_gender_display())],
        ['Activity Level', str(dog.get_activity_level_display())],
    ]
    profile_table = Table(profile_data, colWidths=[120, 350])
    profile_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), CREAM),
        ('TEXTCOLOR', (0, 0), (0, -1), BROWN),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('PADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, HexColor('#E0E0E0')),
        ('ROWBACKGROUNDS', (1, 0), (1, -1), [WHITE, LIGHT_GRAY]),
    ]))
    elements.append(profile_table)
    elements.append(Spacer(1, 15))

    # Health Score Section
    if health_data:
        elements.append(Paragraph("🧠 AI Health Assessment", heading_style))
        score = health_data.get('health_score', 'N/A')
        risk_level = health_data.get('risk_level', 'N/A')
        elements.append(Paragraph(f"<b>Overall Health Score:</b> {score}/100", body_style))
        elements.append(Paragraph(f"<b>Risk Level:</b> {risk_level}", body_style))
        elements.append(Spacer(1, 8))

        # Risk predictions
        risks = health_data.get('risks', [])
        if risks:
            elements.append(Paragraph("Health Risk Predictions:", body_style))
            risk_data = [['Condition', 'Probability', 'Severity']]
            for r in risks:
                risk_data.append([r['condition'], f"{r['probability']}%", r['severity']])
            risk_table = Table(risk_data, colWidths=[200, 120, 120])
            risk_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), BROWN),
                ('TEXTCOLOR', (0, 0), (-1, 0), WHITE),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('PADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, HexColor('#E0E0E0')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, LIGHT_GRAY]),
            ]))
            elements.append(risk_table)
            elements.append(Spacer(1, 10))

        # Recommendations
        recommendations = health_data.get('recommendations', [])
        if recommendations:
            elements.append(Paragraph("📌 AI Recommendations:", body_style))
            for i, rec in enumerate(recommendations, 1):
                elements.append(Paragraph(f"  {i}. {rec}", body_style))
            elements.append(Spacer(1, 10))

    # Vaccination History
    elements.append(Paragraph("💉 Vaccination History", heading_style))
    if vaccinations:
        vacc_data = [['Vaccine', 'Date Given', 'Next Due', 'Status']]
        for v in vaccinations:
            vacc_data.append([
                v.vaccine_name,
                v.date_given.strftime('%Y-%m-%d'),
                v.next_due_date.strftime('%Y-%m-%d') if v.next_due_date else 'N/A',
                v.status.title()
            ])
        vacc_table = Table(vacc_data, colWidths=[140, 100, 100, 100])
        vacc_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), ORANGE),
            ('TEXTCOLOR', (0, 0), (-1, 0), WHITE),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, HexColor('#E0E0E0')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, LIGHT_GRAY]),
        ]))
        elements.append(vacc_table)
    else:
        elements.append(Paragraph("No vaccination records found.", body_style))

    elements.append(Spacer(1, 20))

    # Medical History
    if dog.medical_history:
        elements.append(Paragraph("🏥 Medical History", heading_style))
        elements.append(Paragraph(dog.medical_history, body_style))
        elements.append(Spacer(1, 10))

    # Footer
    elements.append(HRFlowable(width="100%", thickness=1, color=BROWN, spaceBefore=20))
    elements.append(Paragraph("Generated by FetchCare AI Health Report System v2.0", small_style))
    elements.append(Paragraph("This report is AI-generated and should be used as a reference. Always consult your veterinarian for medical decisions.", small_style))

    doc.build(elements)
    buffer.seek(0)
    return buffer
