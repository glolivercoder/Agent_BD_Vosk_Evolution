#!/usr/bin/env python3
"""
Script para criar arquivos de configuração JSON para vozes do Piper
baseado no modelo funcional do Faber
"""

import json
import os
import shutil
from pathlib import Path

def determine_voice_info(voice_filename):
    """
    Determina informações da voz baseado no nome do arquivo
    """
    # Extrair informações do nome do arquivo
    # Formato: pt_BR-nome-qualidade.onnx
    parts = voice_filename.replace('.onnx', '').split('-')
    
    if len(parts) >= 3:
        language_code = parts[0]
        voice_name = parts[1]
        quality = parts[2]
    else:
        # Fallback para formatos diferentes
        language_code = "pt_BR"
        voice_name = "unknown"
        quality = "medium"
    
    # Determinar gênero baseado no nome
    male_names = ['faber', 'cadu', 'edresson', 'jeff', 'tugao', 'mc_speech']
    female_names = ['luana', 'yemoja', 'bruna', 'leticia', 'gosia']
    
    voice_lower = voice_name.lower()
    if voice_lower in male_names:
        gender = 'male'
    elif voice_lower in female_names:
        gender = 'female'
    else:
        gender = 'unknown'
    
    # Determinar região e idioma
    if language_code.startswith('pt_BR'):
        region_info = {
            "code": "pt_BR",
            "family": "pt",
            "region": "BR",
            "name_native": "Português",
            "name_english": "Portuguese",
            "country_english": "Brazil"
        }
        espeak_voice = "pt-br"
    elif language_code.startswith('pt_PT'):
        region_info = {
            "code": "pt_PT",
            "family": "pt", 
            "region": "PT",
            "name_native": "Português",
            "name_english": "Portuguese",
            "country_english": "Portugal"
        }
        espeak_voice = "pt"
    elif language_code.startswith('pl_PL'):
        region_info = {
            "code": "pl_PL",
            "family": "pl",
            "region": "PL", 
            "name_native": "Polski",
            "name_english": "Polish",
            "country_english": "Poland"
        }
        espeak_voice = "pl"
    else:
        # Default para português brasileiro
        region_info = {
            "code": "pt_BR",
            "family": "pt",
            "region": "BR",
            "name_native": "Português", 
            "name_english": "Portuguese",
            "country_english": "Brazil"
        }
        espeak_voice = "pt-br"
    
    return {
        'voice_name': voice_name,
        'quality': quality,
        'gender': gender,
        'language': region_info,
        'espeak_voice': espeak_voice
    }

def create_config_json(base_config, voice_info, voice_filename):
    """
    Cria um arquivo de configuração JSON baseado no modelo do Faber
    """
    # Copiar configuração base
    new_config = base_config.copy()
    
    # Atualizar informações específicas da voz
    new_config['audio']['quality'] = voice_info['quality']
    new_config['language'] = voice_info['language']
    new_config['espeak']['voice'] = voice_info['espeak_voice']
    new_config['dataset'] = voice_info['voice_name']
    
    # Ajustar parâmetros de inferência baseado na qualidade
    if voice_info['quality'] == 'low':
        new_config['inference']['noise_scale'] = 0.8
        new_config['inference']['length_scale'] = 1.1
        new_config['inference']['noise_w'] = 0.9
    elif voice_info['quality'] == 'high':
        new_config['inference']['noise_scale'] = 0.5
        new_config['inference']['length_scale'] = 0.9
        new_config['inference']['noise_w'] = 0.6
    # medium mantém os valores padrão
    
    return new_config

def main():
    """
    Função principal para processar todas as vozes
    """
    print("🎭 CRIADOR DE CONFIGURAÇÕES JSON PARA VOZES PIPER")
    print("=" * 60)
    
    # Carregar configuração base do Faber
    faber_config_path = "models/piper/voices/pt_BR-faber-medium/pt_BR-faber-medium.onnx.json"
    
    if not os.path.exists(faber_config_path):
        print(f"❌ Arquivo base não encontrado: {faber_config_path}")
        return
    
    with open(faber_config_path, 'r', encoding='utf-8') as f:
        base_config = json.load(f)
    
    print(f"✅ Configuração base carregada: {faber_config_path}")
    
    # Processar vozes na pasta piper-voices
    voices_dir = Path("piper-voices")
    if not voices_dir.exists():
        print(f"❌ Diretório não encontrado: {voices_dir}")
        return
    
    # Encontrar todos os arquivos .onnx
    onnx_files = list(voices_dir.glob("*.onnx"))
    
    if not onnx_files:
        print("❌ Nenhum arquivo .onnx encontrado na pasta piper-voices")
        return
    
    print(f"📁 Encontrados {len(onnx_files)} arquivo(s) .onnx")
    
    created_count = 0
    
    for onnx_file in onnx_files:
        voice_filename = onnx_file.name
        voice_id = voice_filename.replace('.onnx', '')
        
        print(f"\\n🎤 Processando: {voice_filename}")
        
        # Determinar informações da voz
        voice_info = determine_voice_info(voice_filename)
        
        print(f"   📋 Nome: {voice_info['voice_name']}")
        print(f"   🎯 Qualidade: {voice_info['quality']}")
        print(f"   👤 Gênero: {voice_info['gender']}")
        print(f"   🌍 Idioma: {voice_info['language']['code']}")
        
        # Criar diretório de destino
        target_dir = Path(f"models/piper/voices/{voice_id}")
        target_dir.mkdir(parents=True, exist_ok=True)
        
        # Copiar arquivo .onnx
        target_onnx = target_dir / f"{voice_id}.onnx"
        if not target_onnx.exists():
            shutil.copy2(onnx_file, target_onnx)
            print(f"   📋 Copiado: {target_onnx}")
        else:
            print(f"   ✅ Já existe: {target_onnx}")
        
        # Criar arquivo JSON
        config_json = create_config_json(base_config, voice_info, voice_filename)
        
        json_path = target_dir / f"{voice_id}.onnx.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(config_json, f, indent=2, ensure_ascii=False)
        
        print(f"   ✅ JSON criado: {json_path}")
        created_count += 1
    
    print(f"\\n🎉 Processamento concluído!")
    print(f"📊 {created_count} configuração(ões) criada(s)")
    
    # Atualizar manifest
    print(f"\\n🔄 Atualizando manifest de vozes...")
    try:
        import subprocess
        result = subprocess.run(['python', 'update_voices_manifest.py'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Manifest atualizado com sucesso")
        else:
            print(f"⚠️ Erro ao atualizar manifest: {result.stderr}")
    except Exception as e:
        print(f"⚠️ Execute manualmente: python update_voices_manifest.py")
    
    print(f"\\n📋 Vozes disponíveis:")
    voices_dir = Path("models/piper/voices")
    for voice_dir in sorted(voices_dir.iterdir()):
        if voice_dir.is_dir():
            onnx_file = voice_dir / f"{voice_dir.name}.onnx"
            json_file = voice_dir / f"{voice_dir.name}.onnx.json"
            
            status_onnx = "✅" if onnx_file.exists() else "❌"
            status_json = "✅" if json_file.exists() else "❌"
            
            print(f"   🎭 {voice_dir.name}")
            print(f"      ONNX: {status_onnx}  JSON: {status_json}")

if __name__ == "__main__":
    main()