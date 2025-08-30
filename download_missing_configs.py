#!/usr/bin/env python3
"""
Script para baixar arquivos de configuração JSON das vozes do Piper
"""

import requests
import json
import os
from pathlib import Path

def download_config(voice_id, language_path, voice_name, quality):
    """
    Baixa o arquivo de configuração JSON de uma voz
    """
    base_url = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0"
    config_url = f"{base_url}/{language_path}/{voice_name}/{quality}/{voice_id}.onnx.json"
    
    print(f"🔗 Baixando: {config_url}")
    
    try:
        response = requests.get(config_url, timeout=30)
        response.raise_for_status()
        
        # Criar diretório
        voice_dir = Path(f"models/piper/voices/{voice_id}")
        voice_dir.mkdir(parents=True, exist_ok=True)
        
        # Salvar JSON
        json_path = voice_dir / f"{voice_id}.onnx.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(response.json(), f, indent=2, ensure_ascii=False)
        
        print(f"✅ Salvo: {json_path}")
        return True
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

def main():
    """
    Baixa configurações das vozes mencionadas
    """
    print("📥 DOWNLOAD DE CONFIGURAÇÕES JSON")
    print("=" * 50)
    
    # Vozes para baixar (baseado na lista fornecida)
    voices_to_download = [
        # Polonês
        ("pl_PL-gosia-medium", "pl/pl_PL", "gosia", "medium"),
        ("pl_PL-mc_speech-medium", "pl/pl_PL", "mc_speech", "medium"),
        ("pl_PL-mls_6892-low", "pl/pl_PL", "mls_6892", "low"),
        
        # Português (caso você queira baixar mais)
        # Já temos: cadu, edresson, faber, jeff, tugão
    ]
    
    success_count = 0
    
    for voice_id, language_path, voice_name, quality in voices_to_download:
        print(f"\\n🎤 {voice_id}")
        if download_config(voice_id, language_path, voice_name, quality):
            success_count += 1
    
    print(f"\\n📊 Resultado: {success_count}/{len(voices_to_download)} configurações baixadas")
    
    if success_count > 0:
        print("\\n🔄 Atualizando manifest...")
        try:
            import subprocess
            result = subprocess.run(['python', 'update_voices_manifest.py'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ Manifest atualizado")
            else:
                print("⚠️ Execute: python update_voices_manifest.py")
        except:
            print("⚠️ Execute: python update_voices_manifest.py")

if __name__ == "__main__":
    main()