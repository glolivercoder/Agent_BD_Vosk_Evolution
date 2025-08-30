# services/whatsapp_service.py
import requests
import os

EVOLUTION_API_URL = os.getenv("EVOLUTION_API_URL") # Ex: http://localhost:8080
EVOLUTION_API_KEY = os.getenv("EVOLUTION_API_KEY")

def send_audio_message(recipient_phone: str, audio_path: str, instance_name: str):
    """
    Envia uma mensagem de áudio via Evolution API.
    """
    url = f"{EVOLUTION_API_URL}/message/sendMedia/{instance_name}"
    headers = {"apikey": EVOLUTION_API_KEY}
    
    files = {
        'media': (audio_path, open(audio_path, 'rb'), 'audio/wav')
    }
    data = {
        "number": recipient_phone,
        "mediaMessage": {
            "mediaType": "audio",
            "caption": "Sua resposta em áudio"
        }
    }

    response = requests.post(url, headers=headers, data=data, files=files)
    return response.json()