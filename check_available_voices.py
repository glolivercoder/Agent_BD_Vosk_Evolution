#!/usr/bin/env python3
"""
Script para verificar quais vozes estão realmente disponíveis no repositório do Piper
"""

import requests
import json

def check_voice_availability(voice_id, base_url):
    """
    Verifica se uma voz está disponível no repositório
    """
    model_url = f"{base_url}/{voice_id}.onnx"
    config_url = f"{base_url}/{voice_id}.onnx.json"
    
    try:
        # Verificar modelo
        model_response = requests.head(model_url, timeout=10)
        model_available = model_response.status_code == 200
        
        # Verificar configuração
        config_response = requests.head(config_url, timeout=10)
        config_available = config_response.status_code == 200
        
        return {
            'available': model_available and config_available,
            'model_url': model_url,
            'config_url': config_url,
            'model_status': model_response.status_code,
            'config_status': config_response.status_code
        }
        
    except Exception as e:
        return {
            'available': False,
            'error': str(e),
            'model_url': model_url,
            'config_url': config_url
        }

def main():
    """
    Verifica todas as vozes possíveis em português brasileiro
    """
    print("🔍 VERIFICAÇÃO DE VOZES DISPONÍVEIS")
    print("=" * 50)
    
    # Base URL do repositório
    base_repo = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/pt/pt_BR"
    
    # Vozes para verificar
    voices_to_check = [
        ("faber", ["low", "medium", "high"]),
        ("luana", ["low", "medium", "high"]),
        ("yemoja", ["low", "medium", "high"]),
        ("bruna", ["low", "medium", "high"]),
        ("leticia", ["low", "medium", "high"])
    ]
    
    available_voices = {}
    
    for speaker, qualities in voices_to_check:
        print(f"\n🎤 Verificando: {speaker}")
        
        for quality in qualities:
            voice_id = f"pt_BR-{speaker}-{quality}"
            voice_url = f"{base_repo}/{speaker}/{quality}"
            
            print(f"  📋 {voice_id}...")
            
            result = check_voice_availability(voice_id, voice_url)
            
            if result['available']:
                print(f"    ✅ Disponível")
                available_voices[voice_id] = {
                    "url": result['model_url'],
                    "config_url": result['config_url'],
                    "description": f"Voz {speaker.title()}, qualidade {quality}",
                    "sample_rate": 22050,
                    "gender": "unknown",  # Será determinado depois
                    "quality": quality
                }
            else:
                status_info = ""
                if 'model_status' in result:
                    status_info = f" (HTTP {result['model_status']}/{result['config_status']})"
                print(f"    ❌ Não disponível{status_info}")
    
    # Resumo
    print("\n" + "=" * 50)
    print("📊 RESUMO DAS VOZES DISPONÍVEIS")
    print("=" * 50)
    
    if available_voices:
        print(f"✅ {len(available_voices)} voz(es) encontrada(s):")
        
        for voice_id, info in available_voices.items():
            print(f"  🎭 {voice_id}")
            print(f"     📝 {info['description']}")
            print(f"     🔗 {info['url']}")
        
        # Salvar lista de vozes disponíveis
        with open("available_voices.json", "w", encoding="utf-8") as f:
            json.dump(available_voices, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Lista salva em: available_voices.json")
        
    else:
        print("❌ Nenhuma voz adicional encontrada")
        print("💡 Apenas pt_BR-faber-medium está confirmadamente disponível")
    
    print("\n🔗 Para verificar manualmente:")
    print("   https://huggingface.co/rhasspy/piper-voices/tree/v1.0.0/pt/pt_BR")

if __name__ == "__main__":
    main()