@echo off
title Download de Vozes Piper TTS - Português BR
color 0B
echo.
echo ==========================================
echo   DOWNLOAD DE VOZES PIPER TTS
echo   Português Brasileiro
echo ==========================================
echo.

REM Ativar ambiente virtual
echo [1/3] Ativando ambiente virtual...
call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERRO: Ambiente virtual nao encontrado!
    echo Execute primeiro: python -m venv .venv
    pause
    exit /b 1
)
echo ✓ Ambiente virtual ativo

REM Verificar dependências
echo.
echo [2/3] Verificando dependencias...
python -c "import requests" >nul 2>&1
if errorlevel 1 (
    echo Instalando requests...
    pip install requests
)
echo ✓ Dependencias verificadas

REM Executar download
echo.
echo [3/3] Iniciando download das vozes...
echo.
echo 📦 Vozes que serao baixadas:
echo   • pt_BR-faber-medium (Masculina, Qualidade Media)
echo   • pt_BR-luana-medium (Feminina, Qualidade Media)  
echo   • pt_BR-luana-low (Feminina, Qualidade Baixa)
echo   • pt_BR-yemoja-medium (Feminina, Qualidade Media)
echo   • pt_BR-yemoja-low (Feminina, Qualidade Baixa)
echo.
echo ⚠️ AVISO: O download pode demorar varios minutos
echo   Cada voz tem aproximadamente 50-100 MB
echo.

set /p continuar="Deseja continuar? (S/N): "
if /i not "%continuar%"=="S" (
    echo Download cancelado pelo usuario.
    pause
    exit /b 0
)

echo.
echo 🚀 Iniciando download...
python download_piper_voices.py

echo.
echo ==========================================
echo   DOWNLOAD CONCLUIDO!
echo ==========================================
echo.

REM Verificar se as vozes foram instaladas
python -c "
import os
import json

manifest_path = 'models/piper/voices_manifest.json'
if os.path.exists(manifest_path):
    with open(manifest_path, 'r', encoding='utf-8') as f:
        voices = json.load(f)
    
    print(f'✅ {len(voices)} voz(es) instalada(s):')
    for voice_id, info in voices.items():
        gender_icon = '♂️' if info.get('gender') == 'male' else '♀️'
        quality = info.get('quality', 'medium').title()
        print(f'   {gender_icon} {voice_id} ({quality})')
else:
    print('❌ Nenhuma voz foi instalada')
"

echo.
echo 💡 Para usar as novas vozes:
echo   1. Reinicie a aplicacao Streamlit
echo   2. Va para a aba 'Teste de Audio'
echo   3. Escolha a voz no dropdown
echo.
echo Pressione qualquer tecla para continuar...
pause >nul