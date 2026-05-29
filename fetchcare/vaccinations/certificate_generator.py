"""
Vaccination Certificate PDF Generator
Generates professional vaccination certificates using ReportLab.
"""
import os
from io import BytesIO
from django.conf import settings
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch, cm
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle


def generate_certificate_pdf(vaccination):
    """
    Generate a professional vaccination certificate PDF.
    Returns the file path relative to MEDIA_ROOT.
    """
    # Ensure certificates directory exists
    cert_dir = os.path.join(settings.MEDIA_ROOT, 'certificates')
    os.makedirs(cert_dir, exist_ok=True)

    cert_id = vaccination.certificate_id or f"VC-{vaccination.date_given.year}-000000"
    filename = f"vaccine_cert_{cert_id}.pdf"
    filepath = os.path.join(cert_dir, filename)

    # Create PDF
    c = canvas.Canvas(filepath, pagesize=A4)
    width, height = A4

    # Colors
    primary = HexColor('#FF9F45')
    primary_dark = HexColor('#E8872A')
    dark = HexColor('#1a1a2e')
    gray = HexColor('#6b7280')
    light_bg = HexColor('#FFF8F0')
    green = HexColor('#4CAF50')
    white = HexColor('#FFFFFF')

    # Background
    c.setFillColor(white)
    c.rect(0, 0, width, height, fill=True)

    # Decorative border
    c.setStrokeColor(primary)
    c.setLineWidth(3)
    c.rect(30, 30, width - 60, height - 60)
    c.setLineWidth(1)
    c.rect(35, 35, width - 70, height - 70)

    # Top banner
    c.setFillColor(primary)
    c.rect(35, height - 140, width - 70, 105, fill=True)

    # Paw watermark (repeated subtle pattern)
    c.saveState()
    c.setFillColor(HexColor('#FFF3E8'))
    c.setFont('Helvetica', 60)
    for y_pos in range(100, int(height) - 150, 150):
        for x_pos in range(50, int(width) - 50, 120):
            c.saveState()
            c.setFillAlpha(0.06)
            c.drawString(x_pos, y_pos, '🐾')
            c.restoreState()
    c.restoreState()

    # Title in banner
    c.setFillColor(white)
    c.setFont('Helvetica-Bold', 28)
    c.drawCentredString(width / 2, height - 80, 'DOG VACCINATION')
    c.setFont('Helvetica-Bold', 24)
    c.drawCentredString(width / 2, height - 110, 'CERTIFICATE')

    # Paw icon
    c.setFont('Helvetica', 18)
    c.drawCentredString(width / 2, height - 55, '🐾  🐾  🐾')

    # Certificate ID
    c.setFillColor(dark)
    c.setFont('Helvetica-Bold', 12)
    c.drawCentredString(width / 2, height - 165, f'Certificate ID: {cert_id}')

    # Separator line
    c.setStrokeColor(primary)
    c.setLineWidth(2)
    c.line(80, height - 185, width - 80, height - 185)

    # Dog Information Section
    y_pos = height - 220

    c.setFillColor(primary)
    c.setFont('Helvetica-Bold', 14)
    c.drawString(80, y_pos, '🐶  Dog Information')
    y_pos -= 5
    c.setStrokeColor(HexColor('#FFE0B2'))
    c.setLineWidth(1)
    c.line(80, y_pos, width - 80, y_pos)
    y_pos -= 25

    dog = vaccination.dog
    dog_info = [
        ('Dog Name', dog.name),
        ('Breed', dog.get_breed_display()),
        ('Age', f'{dog.age} years'),
        ('Gender', dog.get_gender_display()),
        ('Owner', dog.owner.get_full_name() or dog.owner.username),
    ]

    for label, value in dog_info:
        c.setFillColor(gray)
        c.setFont('Helvetica', 11)
        c.drawString(100, y_pos, f'{label}:')
        c.setFillColor(dark)
        c.setFont('Helvetica-Bold', 11)
        c.drawString(220, y_pos, str(value))
        y_pos -= 22

    # Separator
    y_pos -= 10
    c.setStrokeColor(HexColor('#FFE0B2'))
    c.line(80, y_pos, width - 80, y_pos)
    y_pos -= 25

    # Vaccination Information Section
    c.setFillColor(green)
    c.setFont('Helvetica-Bold', 14)
    c.drawString(80, y_pos, '💉  Vaccination Details')
    y_pos -= 5
    c.setStrokeColor(HexColor('#C8E6C9'))
    c.line(80, y_pos, width - 80, y_pos)
    y_pos -= 25

    vacc_info = [
        ('Vaccine Name', vaccination.vaccine_name),
        ('Date Administered', vaccination.date_given.strftime('%d %B %Y')),
        ('Status', vaccination.get_status_display()),
    ]

    if vaccination.next_due_date:
        vacc_info.append(('Next Due Date', vaccination.next_due_date.strftime('%d %B %Y')))

    for label, value in vacc_info:
        c.setFillColor(gray)
        c.setFont('Helvetica', 11)
        c.drawString(100, y_pos, f'{label}:')
        c.setFillColor(dark)
        c.setFont('Helvetica-Bold', 11)
        c.drawString(220, y_pos, str(value))
        y_pos -= 22

    # Separator
    y_pos -= 10
    c.setStrokeColor(HexColor('#FFE0B2'))
    c.line(80, y_pos, width - 80, y_pos)
    y_pos -= 25

    # Veterinary Information Section
    c.setFillColor(HexColor('#2196F3'))
    c.setFont('Helvetica-Bold', 14)
    c.drawString(80, y_pos, '🏥  Veterinary Information')
    y_pos -= 5
    c.setStrokeColor(HexColor('#BBDEFB'))
    c.line(80, y_pos, width - 80, y_pos)
    y_pos -= 25

    vet_info = []
    if vaccination.vet_clinic:
        vet_info.append(('Veterinary Clinic', vaccination.vet_clinic))
    if vaccination.vet_name:
        vet_info.append(('Veterinarian', vaccination.vet_name))

    if not vet_info:
        vet_info.append(('Veterinary Clinic', 'Not specified'))

    for label, value in vet_info:
        c.setFillColor(gray)
        c.setFont('Helvetica', 11)
        c.drawString(100, y_pos, f'{label}:')
        c.setFillColor(dark)
        c.setFont('Helvetica-Bold', 11)
        c.drawString(220, y_pos, str(value))
        y_pos -= 22

    # Signature area
    y_pos -= 30
    c.setStrokeColor(HexColor('#FFE0B2'))
    c.line(80, y_pos, width - 80, y_pos)
    y_pos -= 40

    # Vet Signature Placeholder
    c.setFillColor(gray)
    c.setFont('Helvetica-Oblique', 10)
    c.drawString(100, y_pos, 'Veterinarian Signature:')
    c.setStrokeColor(gray)
    c.setDash(3, 3)
    c.line(250, y_pos - 2, 400, y_pos - 2)
    c.setDash()

    # Official Stamp placeholder
    c.drawString(width - 220, y_pos, 'Official Stamp:')
    # Draw circular stamp placeholder
    stamp_x = width - 120
    stamp_y = y_pos - 20
    c.setStrokeColor(primary)
    c.setLineWidth(2)
    c.circle(stamp_x, stamp_y, 35)
    c.setFont('Helvetica-Bold', 8)
    c.setFillColor(primary)
    c.drawCentredString(stamp_x, stamp_y + 8, 'CERTIFIED')
    c.setFont('Helvetica', 7)
    c.drawCentredString(stamp_x, stamp_y - 5, 'FetchCare')
    c.drawCentredString(stamp_x, stamp_y - 15, 'Veterinary')

    # Footer
    c.setFillColor(primary)
    c.rect(35, 35, width - 70, 50, fill=True)
    c.setFillColor(white)
    c.setFont('Helvetica', 9)
    c.drawCentredString(width / 2, 62, 'This certificate is digitally generated by FetchCare - AI Smart Dog Care System')
    c.drawCentredString(width / 2, 48, f'Generated on {vaccination.created_at.strftime("%d %B %Y") if vaccination.created_at else "N/A"} | www.fetchcare.ai')

    c.save()

    # Return relative path for FileField
    return f'certificates/{filename}'
