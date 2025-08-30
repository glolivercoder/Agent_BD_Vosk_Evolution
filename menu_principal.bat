@echo off
title Agent BD Vosk Evolution - Menu Principal
color 0A
setlocal enabledelayedexpansion

:menu
cls
echo.
echo ==========================================
echo   AGENT BD VOSK EVOLUTION - v2.1
echo   Menu Principal de Opcoes
echo ==========================================
echo.
echo 🚀 OPCOES PRINCIPAIS:
echo.
echo   1. Iniciar Sistema Completo
echo   2. Iniciar Apenas Interface Web
echo   3. Iniciar Apenas API FastAPI
echo.
echo 🎭 GERENCIAMENTO DE VOZES:
echo.
echo   4. Baixar Vozes TTS (Português BR)
echo   5. Testar Todas as Vozes
echo   6. Listar Vozes Instaladas
echo.
echo 🧪 TESTES E DIAGNOSTICOS:
echo.
echo   7. Teste Completo do Sistema
echo   8. Teste Apenas STT/TTS
echo   9. Verificar Dependencias
echo.
echo 📚 DOCUMENTACAO E AJUDA:
echo.
echo   A. Abrir Manual Evolution API
echo   B. Abrir Documentacao da API
echo   C. Mostrar Informacoes do Sistema
echo.
echo   0. Sair
echo.
echo ==========================================

set /p opcao="Escolha uma opcao (0-9, A-C): "

if "%opcao%"=="1" goto iniciar_completo
if "%opcao%"=="2" goto iniciar_interface
if "%opcao%"=="3" goto iniciar_api
if "%opcao%"=="4" goto baixar_vozes
if "%opcao%"=="5" goto testar_vozes
if "%opcao%"=="6" goto listar_vozes
if "%opcao%"=="7" goto teste_completo
if "%opcao%"=="8" goto teste_audio
if "%opcao%"=="9" goto verificar_deps
if /i "%opcao%"=="A" goto manual_evolution
if /i "%opcao%"=="B" goto docs_api
if /i "%opcao%"=="C" goto info_sistema
if "%opcao%"=="0" goto sair

echo.
echo ❌ Opcao invalida! Pressione qualquer tecla para continuar...
pause >nul
goto menu

:iniciar_completo
cls
echo 🚀 Iniciando Sistema Completo...
call Iniciar_BD_Agent_Vosk.bat
goto menu

:iniciar_interface
cls
echo 🎨 Iniciando Interface Web...
call start_interface.bat
goto menu

:iniciar_api
cls
echo 📡 Iniciando API FastAPI...
call .venv\Scripts\activate.bat
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
pause
goto menu

:baixar_vozes
cls
echo 📥 Baixando Vozes TTS...
call download_voices.bat
pause
goto menu

:testar_vozes
cls
echo 🎭 Testando Todas as Vozes...
call .venv\Scripts\activate.bat
python test_all_voices.py
pause
goto menu

:listar_vozes
cls
echo 📋 Listando Vozes Instaladas...
call .venv\Scripts\activate.bat
python -c "
from services.tts_service import get_available_voices
import json

voices = get_available_voices()
print(f'🎭 VOZES INSTALADAS: {len(voices)}')
print('=' * 40)

if voices:
    for voice_id, info in voices.items():
        gender_icon = '♂️' if info.get('gender') == 'male' else '♀️' if info.get('gender') == 'female' else '🎤'
        quality = info.get('quality', 'medium').title()
        sample_rate = info.get('sample_rate', 22050)
        
        print(f'{gender_icon} {info[\"display_name\"]}')
        print(f'   ID: {voice_id}')
        print(f'   Qualidade: {quality} | Taxa: {sample_rate}Hz')
        print(f'   Descrição: {info.get(\"description\", \"N/A\")}')
        print()
else:
    print('❌ Nenhuma voz encontrada!')
    print('💡 Execute a opcao 4 para baixar vozes')
"
echo.
pause
goto menu

:teste_completo
cls
echo 🧪 Executando Teste Completo...
call teste_completo.bat
pause
goto menu

:teste_audio
cls
echo 🎤 Testando STT/TTS...
call .venv\Scripts\activate.bat
python test_audio_services.py
pause
goto menu

:verificar_deps
cls
echo 🔍 Verificando Dependencias...
call .venv\Scripts\activate.bat
echo.
echo Verificando ambiente virtual...
python --version
echo.
echo Verificando bibliotecas principais...
python -c "
import sys
libraries = [
    'fastapi', 'streamlit', 'vosk', 'pydub', 'requests', 
    'pandas', 'plotly', 'google.generativeai', 'openai'
]

print('📦 DEPENDENCIAS:')
print('=' * 30)

for lib in libraries:
    try:
        __import__(lib)
        print(f'✅ {lib}')
    except ImportError:
        print(f'❌ {lib} - NAO INSTALADO')

print()
print('📁 ESTRUTURA DE DIRETORIOS:')
print('=' * 30)

import os
dirs = ['models/vosk', 'models/piper', 'logs', 'data', 'services']
for dir_path in dirs:
    if os.path.exists(dir_path):
        print(f'✅ {dir_path}')
    else:
        print(f'❌ {dir_path} - NAO ENCONTRADO')
"
echo.
pause
goto menu

:manual_evolution
cls
echo 📚 Abrindo Manual Evolution API...
start "" "Manual.html"
echo Manual aberto no navegador!
timeout /t 2 /nobreak >nul
goto menu

:docs_api
cls
echo 📖 Abrindo Documentacao da API...
start "" "http://localhost:8000/docs"
echo Documentacao aberta no navegador!
echo (Certifique-se de que a API esta rodando)
timeout /t 2 /nobreak >nul
goto menu

:info_sistema
cls
echo ℹ️ INFORMACOES DO SISTEMA
echo ==========================================
echo.
echo 📊 Agent BD Vosk Evolution v2.1
echo 🏠 Diretorio: %CD%
echo 💻 Sistema: %OS%
echo 👤 Usuario: %USERNAME%
echo 📅 Data: %DATE%
echo 🕐 Hora: %TIME%
echo.
echo 🔧 COMPONENTES:
echo   • STT: Vosk (Português)
echo   • TTS: Piper (Múltiplas vozes PT-BR)
echo   • LLM: Gemini / OpenRouter
echo   • Interface: Streamlit
echo   • API: FastAPI
echo   • WhatsApp: Evolution API
echo.
echo 🌐 URLS PADRAO:
echo   • Interface: http://localhost:8501
echo   • API: http://localhost:8000
echo   • Docs: http://localhost:8000/docs
echo.
pause
goto menu

:sair
cls
echo.
echo 👋 Obrigado por usar o Agent BD Vosk Evolution!
echo.
timeout /t 2 /nobreak >nul
exit /b 0