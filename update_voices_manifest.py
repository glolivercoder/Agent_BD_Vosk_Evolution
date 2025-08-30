#!/usr/bin/env python3
"""
Script para atualizar o manifest de vozes baseado nas vozes realmente disponíveis no diretório
"""

import os
import json
from pathlib import Path

def scan_all_voices(base_dir="models/piper"):
    """
    Escaneia todos os diretórios em busca de vozes Piper
    """
    voices = {}
    
    try:
        piper_path = Path(base_dir)
        
        if not piper_path.exists():
            print(f"❌ Diretório não encontrado: {base_dir}")
            return voices
        
        print(f"🔍 Escaneando diretório: {piper_path}")
        
        # Procurar recursivamente por arquivos .onnx
        onnx_files = list(piper_path.rglob("*.onnx"))
        print(f"📁 Encontrados {len(onnx_files)} arquivo(s) .onnx")
        
        for onnx_file in onnx_files:
            # Verificar se é uma voz em português (brasileiro ou europeu)
            if any(x in str(onnx_file).lower() for x in ["pt_br", "pt-br", "pt_pt", "pt-pt"]):
                voice_name = onnx_file.stem
                json_file = onnx_file.with_suffix('.onnx.json')
                
                print(f"  🎤 Processando: {voice_name}")
                print(f"     Modelo: {onnx_file}")
                print(f"     Config: {json_file}")
                
                if json_file.exists():
                    try:
                        # Ler configuração da voz
                        with open(json_file, 'r', encoding='utf-8') as f:
                            voice_config = json.load(f)
                        
                        # Extrair informações
                        audio_info = voice_config.get('audio', {})
                        language_info = voice_config.get('language', {})
                        dataset = voice_config.get('dataset', '')
                        
                        # Determinar gênero baseado no nome
                        gender = determine_gender(voice_name, dataset)
                        quality = audio_info.get('quality', 'medium')
                        sample_rate = audio_info.get('sample_rate', 22050)
                        
                        # Criar entrada no manifest
                        voices[voice_name] = {
                            "model_path": str(onnx_file).replace('\\', '/'),
                            "config_path": str(json_file).replace('\\', '/'),
                            "description": create_description(voice_name, gender, quality),
                            "gender": gender,
                            "quality": quality,
                            "sample_rate": sample_rate,
                            "language": language_info.get('code', 'pt-BR'),
                            "dataset": dataset,
                            "installed": True
                        }
                        
                        print(f"     ✅ Adicionada: {gender} {quality}")
                        
                    except Exception as e:
                        print(f"     ❌ Erro ao ler config: {e}")
                        # Adicionar com informações básicas
                        voices[voice_name] = {
                            "model_path": str(onnx_file).replace('\\', '/'),
                            "config_path": str(json_file).replace('\\', '/'),
                            "description": f"Voz {voice_name.replace('pt_BR-', '').title()}",
                            "gender": "unknown",
                            "quality": "medium",
                            "sample_rate": 22050,
                            "language": "pt-BR",
                            "dataset": "unknown",
                            "installed": True
                        }
                else:
                    print(f"     ⚠️ Arquivo de configuração não encontrado")
                
                print()
    
    except Exception as e:
        print(f"❌ Erro ao escanear: {e}")
    
    return voices

def determine_gender(voice_name, dataset):
    """
    Determina o gênero da voz
    """
    voice_lower = voice_name.lower()
    dataset_lower = dataset.lower()
    
    # Vozes masculinas conhecidas
    if any(x in voice_lower for x in ['faber']):
        return 'male'
    
    # Vozes femininas conhecidas
    if any(x in voice_lower for x in ['luana', 'yemoja']):
        return 'female'
    
    return 'unknown'

def create_description(voice_name, gender, quality):
    """
    Cria descrição da voz
    """
    gender_text = {
        'male': 'masculina',
        'female': 'feminina',
        'unknown': 'neutra'
    }.get(gender, 'neutra')
    
    quality_text = {
        'low': 'baixa (mais rápida)',
        'medium': 'média',
        'high': 'alta'
    }.get(quality, 'média')
    
    base_name = voice_name.replace('pt_BR-', '').replace('pt_PT-', '').split('-')[0].title()
    
    return f"Voz {gender_text} {base_name}, qualidade {quality_text}"

def save_manifest(voices, base_dir="models/piper"):
    """
    Salva o manifest atualizado
    """
    manifest_path = os.path.join(base_dir, "voices_manifest.json")
    
    try:
        # Criar diretório se não existir
        os.makedirs(base_dir, exist_ok=True)
        
        # Salvar manifest
        with open(manifest_path, 'w', encoding='utf-8') as f:
            json.dump(voices, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Manifest salvo: {manifest_path}")
        return True
        
    except Exception as e:
        print(f"❌ Erro ao salvar manifest: {e}")
        return False

def main():
    """
    Função principal
    """
    print("🎭 ATUALIZADOR DE MANIFEST DE VOZES PIPER")
    print("=" * 50)
    
    # Escanear vozes
    voices = scan_all_voices()
    
    if not voices:
        print("❌ Nenhuma voz encontrada!")
        print("💡 Verifique se há arquivos .onnx em models/piper/")
        return
    
    # Mostrar resumo
    print("📊 RESUMO DAS VOZES ENCONTRADAS:")
    print("=" * 50)
    
    male_count = sum(1 for v in voices.values() if v['gender'] == 'male')
    female_count = sum(1 for v in voices.values() if v['gender'] == 'female')
    unknown_count = sum(1 for v in voices.values() if v['gender'] == 'unknown')
    
    print(f"Total: {len(voices)} voz(es)")
    print(f"♂️ Masculinas: {male_count}")
    print(f"♀️ Femininas: {female_count}")
    print(f"🎤 Outras: {unknown_count}")
    print()
    
    # Listar vozes
    for voice_id, info in voices.items():
        gender_icon = '♂️' if info['gender'] == 'male' else '♀️' if info['gender'] == 'female' else '🎤'
        print(f"{gender_icon} {voice_id}")
        print(f"   📝 {info['description']}")
        print(f"   📊 {info['sample_rate']}Hz | {info['quality'].title()}")
        print(f"   📁 {info['model_path']}")
        print()
    
    # Salvar manifest
    if save_manifest(voices):
        print("🎉 Manifest atualizado com sucesso!")
        print("💡 Reinicie a aplicação para ver as novas vozes")
    else:
        print("❌ Falha ao atualizar manifest")

if __name__ == "__main__":
    main()