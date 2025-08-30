#!/usr/bin/env python3
"""
Script para baixar vozes em português brasileiro do Piper TTS
Baseado no repositório oficial: https://github.com/rhasspy/piper/blob/master/VOICES.md
"""

import os
import requests
import json
from pathlib import Path
import zipfile
import tempfile
from urllib.parse import urlparse

# Vozes disponíveis em português brasileiro (URLs verificadas)
PORTUGUESE_VOICES = {
    "pt_BR-faber-medium": {
        "url": "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx",
        "config_url": "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx.json",
        "description": "Voz masculina, qualidade média",
        "sample_rate": 22050,
        "gender": "male",
        "quality": "medium"
    }
    # Nota: Outras vozes pt_BR podem não estar disponíveis no repositório oficial
    # Verificar https://huggingface.co/rhasspy/piper-voices/tree/v1.0.0/pt/pt_BR
}

def download_file(url: str, destination: str, description: str = "") -> bool:
    """
    Baixa um arquivo da URL para o destino especificado
    """
    try:
        print(f"  📥 Baixando {description}...")
        
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()
        
        # Criar diretório se não existir
        os.makedirs(os.path.dirname(destination), exist_ok=True)
        
        # Baixar arquivo
        with open(destination, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        # Verificar se o arquivo foi baixado corretamente
        if os.path.exists(destination) and os.path.getsize(destination) > 0:
            file_size = os.path.getsize(destination) / (1024 * 1024)  # MB
            print(f"  ✅ {description} baixado ({file_size:.1f} MB)")
            return True
        else:
            print(f"  ❌ Erro: arquivo {description} vazio ou não criado")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"  ❌ Erro ao baixar {description}: {e}")
        return False
    except Exception as e:
        print(f"  ❌ Erro inesperado ao baixar {description}: {e}")
        return False

def download_voice(voice_id: str, voice_info: dict, base_dir: str = "models/piper") -> bool:
    """
    Baixa uma voz específica (modelo + configuração)
    """
    print(f"\n🎭 Baixando voz: {voice_id}")
    print(f"   📝 {voice_info['description']}")
    
    # Criar estrutura de diretórios
    voice_dir = os.path.join(base_dir, "voices", voice_id)
    os.makedirs(voice_dir, exist_ok=True)
    
    # Caminhos dos arquivos
    model_path = os.path.join(voice_dir, f"{voice_id}.onnx")
    config_path = os.path.join(voice_dir, f"{voice_id}.onnx.json")
    
    # Verificar se já existe
    if os.path.exists(model_path) and os.path.exists(config_path):
        print(f"  ℹ️ Voz {voice_id} já existe, pulando...")
        return True
    
    # Baixar modelo
    model_success = download_file(
        voice_info['url'], 
        model_path, 
        f"modelo {voice_id}"
    )
    
    # Baixar configuração
    config_success = download_file(
        voice_info['config_url'], 
        config_path, 
        f"configuração {voice_id}"
    )
    
    if model_success and config_success:
        print(f"  🎉 Voz {voice_id} instalada com sucesso!")
        return True
    else:
        print(f"  ❌ Falha ao instalar voz {voice_id}")
        # Limpar arquivos parciais
        for path in [model_path, config_path]:
            if os.path.exists(path):
                try:
                    os.remove(path)
                except:
                    pass
        return False

def create_voices_manifest(base_dir: str = "models/piper") -> None:
    """
    Cria um arquivo manifest com informações das vozes instaladas
    """
    manifest_path = os.path.join(base_dir, "voices_manifest.json")
    
    installed_voices = {}
    voices_dir = os.path.join(base_dir, "voices")
    
    if os.path.exists(voices_dir):
        for voice_id in os.listdir(voices_dir):
            voice_path = os.path.join(voices_dir, voice_id)
            if os.path.isdir(voice_path):
                model_file = os.path.join(voice_path, f"{voice_id}.onnx")
                config_file = os.path.join(voice_path, f"{voice_id}.onnx.json")
                
                if os.path.exists(model_file) and os.path.exists(config_file):
                    # Adicionar informações da voz
                    voice_info = PORTUGUESE_VOICES.get(voice_id, {})
                    installed_voices[voice_id] = {
                        "model_path": model_file,
                        "config_path": config_file,
                        "description": voice_info.get("description", "Voz em português"),
                        "gender": voice_info.get("gender", "unknown"),
                        "quality": voice_info.get("quality", "medium"),
                        "sample_rate": voice_info.get("sample_rate", 22050),
                        "installed": True
                    }
    
    # Salvar manifest
    with open(manifest_path, 'w', encoding='utf-8') as f:
        json.dump(installed_voices, f, indent=2, ensure_ascii=False)
    
    print(f"\n📋 Manifest criado: {manifest_path}")
    print(f"   📊 {len(installed_voices)} voz(es) instalada(s)")

def main():
    """
    Função principal
    """
    print("=" * 60)
    print("🎭 DOWNLOAD DE VOZES PIPER TTS - PORTUGUÊS BRASILEIRO")
    print("=" * 60)
    print(f"📦 Vozes disponíveis: {len(PORTUGUESE_VOICES)}")
    
    # Criar diretório base
    base_dir = "models/piper"
    os.makedirs(base_dir, exist_ok=True)
    
    # Estatísticas
    success_count = 0
    total_count = len(PORTUGUESE_VOICES)
    
    # Baixar cada voz
    for voice_id, voice_info in PORTUGUESE_VOICES.items():
        try:
            if download_voice(voice_id, voice_info, base_dir):
                success_count += 1
        except Exception as e:
            print(f"❌ Erro ao processar voz {voice_id}: {e}")
    
    # Criar manifest
    create_voices_manifest(base_dir)
    
    # Resumo final
    print("\n" + "=" * 60)
    print("📊 RESUMO DO DOWNLOAD")
    print("=" * 60)
    print(f"✅ Vozes instaladas com sucesso: {success_count}/{total_count}")
    print(f"📁 Diretório: {os.path.abspath(base_dir)}")
    
    if success_count == total_count:
        print("🎉 Todas as vozes foram instaladas com sucesso!")
    elif success_count > 0:
        print("⚠️ Algumas vozes foram instaladas. Verifique os erros acima.")
    else:
        print("❌ Nenhuma voz foi instalada. Verifique sua conexão com a internet.")
    
    print("\n💡 Para usar as vozes, reinicie a aplicação Streamlit.")

if __name__ == "__main__":
    main()