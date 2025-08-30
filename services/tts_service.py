# services/tts_service.py
import os
import wave
import numpy as np
from pathlib import Path
import subprocess
import tempfile
import json

# Diretório base dos modelos Piper
PIPER_MODELS_DIR = "models/piper"

def get_available_voices():
    """
    Retorna lista de vozes disponíveis em português brasileiro
    """
    voices = {}
    
    try:
        # Procurar por modelos .onnx no diretório
        piper_path = Path(PIPER_MODELS_DIR)
        
        if piper_path.exists():
            # Procurar recursivamente por arquivos .onnx
            for onnx_file in piper_path.rglob("*.onnx"):
                # Verificar se é uma voz em português brasileiro
                if "pt_BR" in str(onnx_file) or "pt-br" in str(onnx_file).lower():
                    # Extrair nome da voz
                    voice_name = onnx_file.stem
                    
                    # Verificar se existe o arquivo .json correspondente
                    json_file = onnx_file.with_suffix('.onnx.json')
                    if json_file.exists():
                        try:
                            # Ler informações da voz
                            with open(json_file, 'r', encoding='utf-8') as f:
                                voice_info = json.load(f)
                            
                            # Extrair informações úteis
                            display_name = voice_name.replace('pt_BR-', '').replace('-', ' ').title()
                            
                            voices[voice_name] = {
                                'path': str(onnx_file),
                                'config': str(json_file),
                                'display_name': display_name,
                                'sample_rate': voice_info.get('audio', {}).get('sample_rate', 22050),
                                'language': 'pt-BR'
                            }
                        except:
                            # Se não conseguir ler o JSON, adicionar mesmo assim
                            display_name = voice_name.replace('pt_BR-', '').replace('-', ' ').title()
                            voices[voice_name] = {
                                'path': str(onnx_file),
                                'config': str(json_file),
                                'display_name': display_name,
                                'sample_rate': 22050,
                                'language': 'pt-BR'
                            }
    
    except Exception as e:
        print(f"Erro ao buscar vozes: {e}")
    
    # Se não encontrar nenhuma voz, retornar voz padrão
    if not voices:
        default_path = "models/piper/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx"
        if os.path.exists(default_path):
            voices['pt_BR-faber-medium'] = {
                'path': default_path,
                'config': default_path + '.json',
                'display_name': 'Faber Medium (Padrão)',
                'sample_rate': 22050,
                'language': 'pt-BR'
            }
    
    return voices

def generate_audio_with_piper(text: str, output_path: str, voice_model: str = None):
    """
    Gera áudio usando Piper TTS via linha de comando
    """
    voices = get_available_voices()
    
    # Usar voz padrão se não especificada
    if not voice_model or voice_model not in voices:
        if voices:
            voice_model = list(voices.keys())[0]
        else:
            return False
    
    voice_info = voices[voice_model]
    model_path = voice_info['path']
    
    try:
        # Tentar usar piper via linha de comando
        cmd = [
            "python", "-m", "piper",
            "--model", model_path,
            "--output_file", output_path
        ]
        
        # Executar comando
        process = subprocess.run(
            cmd,
            input=text,
            text=True,
            capture_output=True,
            timeout=30
        )
        
        # Verificar se o arquivo foi criado
        if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            return True
            
    except Exception as e:
        print(f"Erro no Piper CLI: {e}")
    
    # Tentar método alternativo com piper-tts
    try:
        cmd = [
            "piper",
            "--model", model_path,
            "--output_file", output_path
        ]
        
        process = subprocess.run(
            cmd,
            input=text,
            text=True,
            capture_output=True,
            timeout=30
        )
        
        if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            return True
            
    except Exception as e:
        print(f"Erro no Piper direto: {e}")
    
    return False

def generate_fallback_audio(text: str, output_path: str):
    """
    Gera um áudio de fallback com síntese simples
    """
    try:
        # Parâmetros do áudio
        sample_rate = 22050
        duration = min(len(text) * 0.1, 5.0)  # Duração baseada no texto, máx 5s
        
        # Gerar múltiplas frequências para simular fala
        t = np.linspace(0, duration, int(sample_rate * duration))
        
        # Frequências que simulam vogais
        frequencies = [440, 523, 659, 784, 880]  # Notas musicais
        samples = np.zeros_like(t)
        
        # Adicionar múltiplas frequências
        for i, freq in enumerate(frequencies):
            phase = i * np.pi / len(frequencies)
            samples += np.sin(2 * np.pi * freq * t + phase) * (0.2 / len(frequencies))
        
        # Aplicar envelope para evitar cliques
        envelope = np.exp(-t * 1.5) * np.sin(np.pi * t / duration)
        samples = samples * envelope
        
        # Converter para 16-bit PCM
        samples = (samples * 32767 * 0.5).astype(np.int16)
        
        # Salvar como WAV
        with wave.open(output_path, 'wb') as wav_file:
            wav_file.setnchannels(1)  # Mono
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(samples.tobytes())
        
        return True
        
    except Exception as e:
        print(f"Erro no fallback: {e}")
        return False

def generate_audio(text: str, output_path: str, voice_model: str = None):
    """
    Função principal para gerar áudio
    """
    if not text or not text.strip():
        return False
    
    # Tentar gerar com Piper primeiro
    if generate_audio_with_piper(text, output_path, voice_model):
        return True
    
    # Se falhar, usar fallback
    print("Piper TTS não disponível, usando síntese de fallback...")
    return generate_fallback_audio(text, output_path)

# Exemplo de uso:
# voices = get_available_voices()
# print("Vozes disponíveis:", list(voices.keys()))
# generate_audio("Olá, mundo! Este é um teste de geração de voz.", "test.wav")