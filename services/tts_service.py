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

def load_voices_manifest():
    """
    Carrega o manifest de vozes instaladas
    """
    manifest_path = os.path.join(PIPER_MODELS_DIR, "voices_manifest.json")
    
    if os.path.exists(manifest_path):
        try:
            with open(manifest_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Erro ao carregar manifest: {e}")
    
    return {}

def get_available_voices():
    """
    Retorna lista de vozes disponíveis em português brasileiro
    """
    voices = {}
    
    # Primeiro, tentar carregar do manifest
    manifest_voices = load_voices_manifest()
    
    if manifest_voices:
        # Usar vozes do manifest
        for voice_id, voice_info in manifest_voices.items():
            if os.path.exists(voice_info['model_path']) and os.path.exists(voice_info['config_path']):
                # Criar nome de exibição mais amigável
                display_name = create_display_name(voice_id, voice_info)
                
                voices[voice_id] = {
                    'path': voice_info['model_path'],
                    'config': voice_info['config_path'],
                    'display_name': display_name,
                    'description': voice_info.get('description', ''),
                    'gender': voice_info.get('gender', 'unknown'),
                    'quality': voice_info.get('quality', 'medium'),
                    'sample_rate': voice_info.get('sample_rate', 22050),
                    'language': 'pt-BR'
                }
    
    # Se não encontrou vozes no manifest, fazer busca manual
    if not voices:
        voices = scan_voices_directory()
    
    # Se ainda não encontrou, tentar voz padrão legacy
    if not voices:
        voices = get_legacy_voices()
    
    return voices

def create_display_name(voice_id: str, voice_info: dict) -> str:
    """
    Cria um nome de exibição amigável para a voz
    """
    # Extrair nome base
    name_parts = voice_id.replace('pt_BR-', '').split('-')
    
    # Nome da pessoa/voz
    voice_name = name_parts[0].title() if name_parts else "Voz"
    
    # Qualidade
    quality = voice_info.get('quality', 'medium').title()
    
    # Gênero
    gender_map = {
        'male': '♂️ Masculina',
        'female': '♀️ Feminina',
        'unknown': ''
    }
    gender = gender_map.get(voice_info.get('gender', 'unknown'), '')
    
    # Montar nome final
    if gender:
        return f"{voice_name} {quality} {gender}"
    else:
        return f"{voice_name} {quality}"

def scan_voices_directory():
    """
    Escaneia o diretório de vozes manualmente
    """
    voices = {}
    
    try:
        # Procurar por modelos .onnx no diretório
        piper_path = Path(PIPER_MODELS_DIR)
        
        if piper_path.exists():
            print(f"Escaneando diretório: {piper_path}")
            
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
                                voice_config = json.load(f)
                            
                            # Extrair informações do arquivo de configuração
                            audio_info = voice_config.get('audio', {})
                            language_info = voice_config.get('language', {})
                            dataset = voice_config.get('dataset', '')
                            
                            # Determinar gênero e qualidade baseado no nome e dataset
                            gender = determine_voice_gender(voice_name, dataset)
                            quality = audio_info.get('quality', 'medium')
                            
                            # Criar nome de exibição
                            display_name = create_voice_display_name(voice_name, gender, quality)
                            
                            # Criar descrição
                            description = create_voice_description(voice_name, gender, quality, dataset)
                            
                            voices[voice_name] = {
                                'path': str(onnx_file),
                                'config': str(json_file),
                                'display_name': display_name,
                                'description': description,
                                'sample_rate': audio_info.get('sample_rate', 22050),
                                'language': language_info.get('code', 'pt-BR'),
                                'gender': gender,
                                'quality': quality,
                                'dataset': dataset
                            }
                            
                            print(f"Voz encontrada: {voice_name} -> {display_name}")
                            
                        except Exception as e:
                            print(f"Erro ao ler configuração de {voice_name}: {e}")
                            # Se não conseguir ler o JSON, adicionar com informações básicas
                            display_name = voice_name.replace('pt_BR-', '').replace('-', ' ').title()
                            voices[voice_name] = {
                                'path': str(onnx_file),
                                'config': str(json_file),
                                'display_name': display_name,
                                'description': f"Voz {display_name}",
                                'sample_rate': 22050,
                                'language': 'pt-BR',
                                'gender': 'unknown',
                                'quality': 'medium',
                                'dataset': 'unknown'
                            }
                    else:
                        print(f"Arquivo de configuração não encontrado para: {voice_name}")
    
    except Exception as e:
        print(f"Erro ao escanear vozes: {e}")
    
    return voices

def determine_voice_gender(voice_name: str, dataset: str) -> str:
    """
    Determina o gênero da voz baseado no nome e dataset
    """
    voice_lower = voice_name.lower()
    dataset_lower = dataset.lower()
    
    # Mapeamento conhecido de vozes
    male_voices = ['faber', 'male', 'masculino', 'homem']
    female_voices = ['luana', 'yemoja', 'female', 'feminino', 'mulher']
    
    # Verificar no nome da voz
    for male_indicator in male_voices:
        if male_indicator in voice_lower or male_indicator in dataset_lower:
            return 'male'
    
    for female_indicator in female_voices:
        if female_indicator in voice_lower or female_indicator in dataset_lower:
            return 'female'
    
    return 'unknown'

def create_voice_display_name(voice_name: str, gender: str, quality: str) -> str:
    """
    Cria um nome de exibição amigável para a voz
    """
    # Extrair nome base (remover pt_BR- e qualidade)
    base_name = voice_name.replace('pt_BR-', '')
    name_parts = base_name.split('-')
    
    # Nome da pessoa/voz (primeira parte)
    voice_person = name_parts[0].title() if name_parts else "Voz"
    
    # Qualidade
    quality_display = quality.title()
    
    # Ícone de gênero
    gender_icon = '♂️' if gender == 'male' else '♀️' if gender == 'female' else '🎤'
    
    return f"{voice_person} {quality_display} {gender_icon}"

def create_voice_description(voice_name: str, gender: str, quality: str, dataset: str) -> str:
    """
    Cria uma descrição detalhada da voz
    """
    gender_text = {
        'male': 'masculina',
        'female': 'feminina',
        'unknown': 'neutra'
    }.get(gender, 'neutra')
    
    quality_text = {
        'low': 'baixa (mais rápida)',
        'medium': 'média',
        'high': 'alta (mais lenta)'
    }.get(quality, 'média')
    
    base_name = voice_name.replace('pt_BR-', '').split('-')[0].title()
    
    return f"Voz {gender_text} {base_name}, qualidade {quality_text}"

def get_legacy_voices():
    """
    Retorna vozes no formato legacy (compatibilidade)
    """
    voices = {}
    
    # Voz padrão legacy
    default_path = "models/piper/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx"
    if os.path.exists(default_path):
        voices['pt_BR-faber-medium'] = {
            'path': default_path,
            'config': default_path + '.json',
            'display_name': 'Faber Medium ♂️ (Padrão)',
            'sample_rate': 22050,
            'language': 'pt-BR',
            'description': 'Voz masculina padrão',
            'gender': 'male',
            'quality': 'medium'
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