# core/services/messaging.py

from django.core.mail import EmailMessage
from twilio.rest import Client

def send_invoice_email(to_email, subject, body, pdf_path):
    email = EmailMessage(subject, body, 'yourgmail@gmail.com', [to_email])
    email.attach_file(pdf_path)
    email.send()

def send_invoice_whatsapp(to_number, pdf_path):
    account_sid = 'your_twilio_sid'
    auth_token = 'your_twilio_auth_token'
    client = Client(account_sid, auth_token)

    message = client.messages.create(
        from_='whatsapp:+14155238886',   # Twilio sandbox number
        body='Your PG invoice is attached.',
        to=f'whatsapp:{6305760305}'
    )
    return message.sid

