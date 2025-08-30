# api/endpoints.py
import logging
from fastapi import Request, APIRouter
import requests
import os
import time
from pathlib import Path

from services.stt_service import transcribe_audio
from services.tts_service import generate_audio
from services.whatsapp_service import send_audio_message
from services.database_service import query_sales_report

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/webhook")
async def receive_webhook(request: Request):
    """
    Endpoint para receber eventos da Evolution API.
    """
    data = await request.json()
    logger.info("Webhook recebido: %s", data)

    # Identificar se é uma mensagem de áudio
    if data.get('event') == 'messages.upsert':
        message_data = data.get('data', {})
        message = message_data.get('message', {})
        if message.get('type') == 'audioMessage':
            audio_url = message['url']
            phone_number = message_data['key']['remoteJid']
            instance_name = os.getenv("INSTANCE_NAME", "default_instance")

            try:
                # 1. Baixar o áudio
                logger.info("Iniciando download do áudio: %s", audio_url)
                response = requests.get(audio_url, headers={"Authorization": f"Bearer {os.getenv('EVOLUTION_API_KEY')}"})
                if response.status_code != 200:
                    logger.error("Falha ao baixar áudio: HTTP %s", response.status_code)
                    return {"status": "error", "message": "Falha ao baixar áudio"}

                # Salvar o áudio em received_audios
                received_dir = Path("received_audios")
                received_dir.mkdir(exist_ok=True)
                audio_path = received_dir / f"{int(time.time())}_{phone_number}.ogg"  # Assumindo OGG, evoluir para converter se necessário
                with open(audio_path, 'wb') as f:
                    f.write(response.content)
                logger.info("Áudio salvo em: %s", audio_path)

                # 2. Transcrever o áudio com Vosk
                logger.info("Iniciando transcrição do áudio")
                text = transcribe_audio(str(audio_path))
                if not text:
                    text = "Não consegui transcrever o áudio."
                logger.info("Texto transcrito: '%s'", text)

                # 3. Processar o texto com IA e database_service
                logger.info("Processando consulta: '%s'", text)
                response_text = query_sales_report(text)
                if not response_text or response_text.startswith("Ocorreu um erro"):
                    response_text = "Não consegui processar sua consulta."
                logger.info("Resposta gerada: '%s'", response_text)

                # 4. Gerar áudio com Piper TTS
                logger.info("Gerando áudio de resposta")
                generated_dir = Path("generated_audios")
                generated_dir.mkdir(exist_ok=True)
                output_audio_path = generated_dir / f"{int(time.time())}_{phone_number}.wav"
                generate_audio(response_text, str(output_audio_path))
                logger.info("Áudio gerado em: %s", output_audio_path)

                # 5. Enviar resposta em áudio via Evolution API
                logger.info("Enviando resposta de áudio")
                send_audio_message(phone_number, str(output_audio_path), instance_name)
                logger.info("Resposta enviada com sucesso")

                return {"status": "success", "transcription": text, "response": response_text}

            except Exception as e:
                logger.error("Erro no processamento: %s", e)
                return {"status": "error", "message": str(e)}

    return {"status": "ignored"}