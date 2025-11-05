import requests
import base64
from . import whatsapp_config as config

def send_pdf_via_whatsapp(recipient_number, pdf_path, message):
    """Send PDF via WhatsApp Business API"""
    url = f"https://graph.facebook.com/v18.0/{config.WHATSAPP_PHONE_NUMBER_ID}/messages"
    
    headers = {
        "Authorization": f"Bearer {config.ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # Read PDF file and encode it
    with open(pdf_path, 'rb') as pdf_file:
        pdf_data = base64.b64encode(pdf_file.read()).decode('utf-8')
    
    # Prepare the message payload
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": recipient_number,
        "type": "document",
        "document": {
            "filename": "bill.pdf",
            "caption": message,
            "document": pdf_data
        }
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        return True, "Message sent successfully"
    except requests.exceptions.RequestException as e:
        return False, str(e)