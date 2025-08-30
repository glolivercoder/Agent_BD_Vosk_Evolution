#!/usr/bin/env python3
"""
Script para testar todas as vozes instaladas do Piper TTS
"""

import os
import time
from pathlib import Path

def test_all_voices():
    """
    Testa todas as vozes disponíveis
    """
    print("🎭 TESTE DE TODAS AS VOZES PIPER TTS")
    print("=" * 50)
    
    try:
        from services.tts_service import get_available_voices, generate_audio
        
        # Carregar vozes
        voices = get_available_voices()
        
        if not voices:
            print("❌ Nenhuma voz encontrada!")
            print("💡 Execute 'download_voices.bat' para instalar vozes")
            return
        
        print(f"📊 {len(voices)} voz(es) encontrada(s)")
        print()
        
        # Texto de teste
        test_text = "Olá! Meu nome é {name}. Esta é uma demonstração da síntese de voz em português brasileiro."
        
        # Criar diretório para testes
        test_dir = "voice_tests"
        os.makedirs(test_dir, exist_ok=True)
        
        # Testar cada voz
        success_count = 0
        
        for i, (voice_id, voice_info) in enumerate(voices.items(), 1):
            print(f"[{i}/{len(voices)}] 🎤 Testando: {voice_info['display_name']}")
            print(f"   📝 {voice_info.get('description', 'Sem descrição')}")
            
            # Personalizar texto com nome da voz
            voice_name = voice_id.replace('pt_BR-', '').replace('-', ' ').title()
            personalized_text = test_text.format(name=voice_name)
            
            # Gerar áudio
            output_file = os.path.join(test_dir, f"{voice_id}_test.wav")
            
            try:
                start_time = time.time()
                success = generate_audio(personalized_text, output_file, voice_id)
                end_time = time.time()
                
                if success and os.path.exists(output_file):
                    file_size = os.path.getsize(output_file) / 1024  # KB
                    duration = end_time - start_time
                    
                    print(f"   ✅ Sucesso! ({file_size:.1f} KB, {duration:.1f}s)")
                    success_count += 1
                else:
                    print(f"   ❌ Falha na geração")
                    
            except Exception as e:
                print(f"   ❌ Erro: {e}")
            
            print()
        
        # Resumo
        print("=" * 50)
        print("📊 RESUMO DOS TESTES")
        print("=" * 50)
        print(f"✅ Vozes funcionando: {success_count}/{len(voices)}")
        print(f"📁 Arquivos de teste: {os.path.abspath(test_dir)}")
        
        if success_count == len(voices):
            print("🎉 Todas as vozes estão funcionando perfeitamente!")
        elif success_count > 0:
            print("⚠️ Algumas vozes apresentaram problemas")
        else:
            print("❌ Nenhuma voz está funcionando corretamente")
        
        # Listar arquivos gerados
        if success_count > 0:
            print("\n🎧 Arquivos de áudio gerados:")
            for file in sorted(os.listdir(test_dir)):
                if file.endswith('.wav'):
                    file_path = os.path.join(test_dir, file)
                    file_size = os.path.getsize(file_path) / 1024
                    print(f"   🔊 {file} ({file_size:.1f} KB)")
        
        print(f"\n💡 Para ouvir os testes, reproduza os arquivos em: {test_dir}/")
        
    except ImportError as e:
        print(f"❌ Erro de importação: {e}")
        print("💡 Certifique-se de que o ambiente virtual está ativo")
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")

def cleanup_test_files():
    """
    Remove arquivos de teste antigos
    """
    test_dir = "voice_tests"
    if os.path.exists(test_dir):
        try:
            import shutil
            shutil.rmtree(test_dir)
            print(f"🧹 Arquivos de teste removidos: {test_dir}")
        except Exception as e:
            print(f"⚠️ Não foi possível remover arquivos de teste: {e}")

def main():
    """
    Função principal
    """
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--cleanup":
        cleanup_test_files()
        return
    
    test_all_voices()
    
    print("\n" + "=" * 50)
    print("Para limpar os arquivos de teste:")
    print("python test_all_voices.py --cleanup")

if __name__ == "__main__":
    main()