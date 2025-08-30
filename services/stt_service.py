# services/stt_service.py
import vosk
import json
import wave
import os
from pydub import AudioSegment
import tempfile

MODEL_PATH = "models/vosk/vosk-model-small-pt-0.3"

# Inicializar modelo apenas uma vez
try:
    model = vosk.Model(MODEL_PATH)
    print(f"✅ Modelo Vosk carregado: {MODEL_PATH}")
except Exception as e:
    print(f"❌ Erro ao carregar modelo Vosk: {e}")
    model = None

def convert_to_wav(input_path: str) -> str:
    """
    Converte qualquer formato de áudio para WAV mono 16kHz 16-bit
    """
    try:
        # Carregar áudio com pydub
        audio = AudioSegment.from_file(input_path)
        
        # Converter para mono, 16kHz, 16-bit
        audio = audio.set_channels(1)  # Mono
        audio = audio.set_frame_rate(16000)  # 16kHz
        audio = audio.set_sample_width(2)  # 16-bit
        
        # Salvar como WAV temporário
        temp_wav = tempfile.mktemp(suffix=".wav")
        audio.export(temp_wav, format="wav")
        
        return temp_wav
        
    except Exception as e:
        print(f"Erro na conversão de áudio: {e}")
        return None

def transcribe_audio(audio_path: str) -> str:
    """
    Transcreve um arquivo de áudio usando o modelo Vosk.
    Suporta múltiplos formatos (MP3, OGG, WAV, etc.)
    """
    if not model:
        return "Modelo Vosk não carregado"
    
    if not os.path.exists(audio_path):
        return "Arquivo de áudio não encontrado"
    
    wav_path = None
    try:
        # Tentar abrir diretamente como WAV
        try:
            wf = wave.open(audio_path, "rb")
            # Verificar se está no formato correto
            if wf.getnchannels() == 1 and wf.getsampwidth() == 2 and wf.getframerate() == 16000:
                wav_path = audio_path
            else:
                wf.close()
                raise Exception("Formato WAV incorreto")
        except:
            # Converter para WAV se necessário
            print(f"Convertendo áudio para formato WAV: {audio_path}")
            wav_path = convert_to_wav(audio_path)
            if not wav_path:
                return "Erro na conversão do áudio"
            wf = wave.open(wav_path, "rb")
        
        # Verificar formato final
        if wf.getnchannels() != 1 or wf.getsampwidth() != 2:
            wf.close()
            return "Formato de áudio não suportado após conversão"
        
        # Transcrever
        rec = vosk.KaldiRecognizer(model, wf.getframerate())
        rec.SetWords(True)
        
        transcription = ""
        while True:
            data = wf.readframes(4000)
            if len(data) == 0:
                break
            if rec.AcceptWaveform(data):
                result = json.loads(rec.Result())
                transcription += result.get("text", "") + " "
        
        # Resultado final
        final_result = json.loads(rec.FinalResult())
        transcription += final_result.get("text", "")
        
        wf.close()
        
        # Limpar arquivo temporário se foi criado
        if wav_path != audio_path and wav_path and os.path.exists(wav_path):
            os.remove(wav_path)
        
        return transcription.strip() if transcription.strip() else "Não foi possível transcrever o áudio"
        
    except Exception as e:
        # Limpar arquivo temporário em caso de erro
        if wav_path and wav_path != audio_path and os.path.exists(wav_path):
            os.remove(wav_path)
        return f"Erro na transcrição: {str(e)}"

# Exemplo de uso:
# text = transcribe_audio("received_audios/audio.wav")
# print(f"Texto transcrito: {text}")