from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from django.conf import settings
import os

def generate_invoice(invoice, tenant, payment):
    file_path = os.path.join(settings.MEDIA_ROOT, f"invoices/{invoice.invoice_number}.pdf")
    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    c = canvas.Canvas(file_path, pagesize=A4)
    width, height = A4

    # PG Name & Logo
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, invoice.pg_name)

    logo = None

    # Invoice Details
    c.setFont("Helvetica", 12)
    c.drawString(50, height - 100, f"Invoice No: {invoice.invoice_number}")
    c.drawString(50, height - 120, f"Date: {invoice.created_at.strftime('%d-%m-%Y')}")

    # Tenant Details
    c.drawString(50, height - 160, f"Tenant: {tenant.full_name}")
    c.drawString(50, height - 180, f"Room: {tenant.room_number}")
    c.drawString(50, height - 200, f"Email: {tenant.email}")
    c.drawString(50, height - 220, f"Phone: {tenant.phone_number}")

    # Payment Details
    c.drawString(50, height - 260, "Payment Details:")
    c.drawString(70, height - 280, f"Rent: {payment.rent}")
    c.drawString(70, height - 300, f"Previous Due: {payment.previous_due}")
    c.drawString(70, height - 320, f"Extra Charges: {payment.extra_charges}")
    c.drawString(70, height - 340, f"Discount: {payment.discount}")
    c.drawString(70, height - 360, f"Total: {payment.total_amount}")

    c.showPage()
    c.save()

    return file_path
