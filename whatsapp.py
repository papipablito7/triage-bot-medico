import os
import requests
from dotenv import load_dotenv

# Cargamos las credenciales
load_dotenv()
ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN")
PHONE_ID = os.getenv("WHATSAPP_PHONE_ID")

# Usamos la versión estable de la API de Meta
API_VERSION = "v21.0" 

def send_text_message(to_number: str, text: str):
    """
    Envía un mensaje de texto puro a través de la API oficial de WhatsApp Cloud.
    """
    url = f"https://graph.facebook.com/{API_VERSION}/{PHONE_ID}/messages"
    
    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # El JSON exacto que Meta exige para enviar un mensaje
    payload = {
        "messaging_product": "whatsapp",
        "to": to_number,
        "type": "text",
        "text": {
            "preview_url": True,
            "body": text
        }
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status() # Si Meta devuelve un error (ej. 400), esto hace saltar la excepción
        print(f"✅ WhatsApp enviado con éxito a {to_number}")
        return response.json()
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error enviando WhatsApp a {to_number}: {e}")
        # Si Meta nos da un motivo específico del error, lo imprimimos
        if e.response is not None:
            print(f"Detalle de Meta: {e.response.text}")
        return None