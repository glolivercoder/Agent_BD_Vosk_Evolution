#!/usr/bin/env python3
"""
Script de teste para os serviços de áudio STT e TTS
"""

import os
import sys
import time
from pathlib import Path

def test_tts():
    """Testa o serviço TTS"""
    print("🔊 Testando TTS (Text-to-Speech)...")
    
    try:
        from services.tts_service import get_available_voices, generate_audio
        
        # Listar vozes
        voices = get_available_voices()
        print(f"✅ {len(voices)} voz(es) encontrada(s):")
        
        for voice_id, voice_info in voices.items():
            print(f"   - {voice_info['display_name']} ({voice_id})")
        
        # Testar geração de áudio
        test_text = "Olá! Este é um teste do sistema de síntese de voz em português brasileiro."
        output_file = "test_tts_output.wav"
        
        print(f"\n🎵 Gerando áudio: '{test_text[:50]}...'")
        
        # Usar primeira voz disponível
        voice_to_use = list(voices.keys())[0] if voices else None
        success = generate_audio(test_text, output_file, voice_to_use)
        
        if success and os.path.exists(output_file):
            file_size = os.path.getsize(output_file)
            print(f"✅ Áudio gerado com sucesso!")
            print(f"📊 Arquivo: {output_file} ({file_size:,} bytes)")
            
            # Manter arquivo para teste manual
            print(f"🎧 Reproduza o arquivo '{output_file}' para testar o áudio")
            return True
        else:
            print("❌ Falha na geração de áudio")
            return False
            
    except Exception as e:
        print(f"❌ Erro no TTS: {e}")
        return False

def test_stt():
    """Testa o serviço STT"""
    print("\n🎤 Testando STT (Speech-to-Text)...")
    
    try:
        from services.stt_service import transcribe_audio
        
        # Verificar se existe um arquivo de áudio de teste
        test_files = ["test_tts_output.wav", "test_audio.wav"]
        audio_file = None
        
        for test_file in test_files:
            if os.path.exists(test_file):
                audio_file = test_file
                break
        
        if not audio_file:
            print("⚠️ Nenhum arquivo de áudio encontrado para teste")
            print("💡 Execute primeiro o teste TTS para gerar um áudio")
            return False
        
        print(f"📁 Usando arquivo: {audio_file}")
        
        # Transcrever áudio
        print("🔄 Transcrevendo áudio...")
        text = transcribe_audio(audio_file)
        
        if text and text.strip():
            print(f"✅ Transcrição realizada!")
            print(f"📝 Texto: '{text}'")
            return True
        else:
            print("❌ Não foi possível transcrever o áudio")
            return False
            
    except Exception as e:
        print(f"❌ Erro no STT: {e}")
        return False

def test_audio_conversion():
    """Testa conversão de formatos de áudio"""
    print("\n🔄 Testando conversão de áudio...")
    
    try:
        from services.stt_service import convert_to_wav
        
        # Verificar se pydub está funcionando
        from pydub import AudioSegment
        print("✅ Pydub disponível para conversão")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro na conversão: {e}")
        return False

def main():
    """Função principal"""
    print("=" * 50)
    print("🧪 TESTE DOS SERVIÇOS DE ÁUDIO")
    print("=" * 50)
    
    # Verificar ambiente
    print("🔍 Verificando ambiente...")
    
    # Verificar modelos
    vosk_model = Path("models/vosk/vosk-model-small-pt-0.3")
    piper_model = Path("models/piper/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx")
    
    if vosk_model.exists():
        print("✅ Modelo Vosk encontrado")
    else:
        print("❌ Modelo Vosk não encontrado")
    
    if piper_model.exists():
        print("✅ Modelo Piper encontrado")
    else:
        print("❌ Modelo Piper não encontrado")
    
    # Executar testes
    results = {
        'conversion': test_audio_conversion(),
        'tts': test_tts(),
        'stt': test_stt()
    }
    
    # Resumo
    print("\n" + "=" * 50)
    print("📊 RESUMO DOS TESTES")
    print("=" * 50)
    
    for test_name, result in results.items():
        status = "✅ PASSOU" if result else "❌ FALHOU"
        print(f"{test_name.upper()}: {status}")
    
    total_passed = sum(results.values())
    print(f"\n🎯 Resultado: {total_passed}/{len(results)} testes passaram")
    
    if total_passed == len(results):
        print("🎉 Todos os testes passaram! Sistema funcionando corretamente.")
    else:
        print("⚠️ Alguns testes falharam. Verifique as configurações.")
    
    # Limpeza
    cleanup_files = ["test_tts_output.wav"]
    for file in cleanup_files:
        if os.path.exists(file):
            try:
                os.remove(file)
                print(f"🧹 Arquivo {file} removido")
            except:
                pass

if __name__ == "__main__":
    main()