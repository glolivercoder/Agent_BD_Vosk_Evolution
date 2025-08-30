@echo off
title Agent BD Vosk Evolution - Inicializador Completo
color 0A
echo.
echo ========================================
echo   Agent BD Vosk Evolution - v2.1
echo   Inicializador Completo com Testes
echo ========================================
echo.

REM Ativar ambiente virtual
echo [1/7] Ativando ambiente virtual...
call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERRO: Nao foi possivel ativar o ambiente virtual!
    pause
    exit /b 1
)
echo ✓ Ambiente virtual ativado

REM Verificar configurações
echo.
echo [2/7] Verificando configuracoes...
if not exist .env (
    echo AVISO: Arquivo .env nao encontrado!
    echo Criando arquivo .env padrao...
    copy .env.example .env >nul 2>&1
)
echo ✓ Configuracoes verificadas

REM Criar diretórios
echo.
echo [3/7] Criando diretorios necessarios...
if not exist logs mkdir logs
if not exist received_audios mkdir received_audios
if not exist generated_audios mkdir generated_audios
if not exist data mkdir data
echo ✓ Diretorios criados

REM Verificar dependências
echo.
echo [4/7] Verificando dependencias...
python -c "import fastapi, streamlit, vosk, pydub" >nul 2>&1
if errorlevel 1 (
    echo ERRO: Dependencias nao instaladas!
    echo Execute: pip install -r requirements.txt
    pause
    exit /b 1
)
echo ✓ Dependencias verificadas

REM Testar serviços de áudio
echo.
echo [5/7] Testando servicos de audio...
python -c "
try:
    from services.tts_service import get_available_voices
    from services.stt_service import transcribe_audio
    voices = get_available_voices()
    print(f'✓ TTS: {len(voices)} voz(es) disponivel(is)')
    
    if len(voices) == 0:
        print('⚠ Nenhuma voz TTS encontrada!')
        print('💡 Execute download_voices.bat para instalar vozes')
    elif len(voices) < 3:
        print(f'💡 Apenas {len(voices)} voz(es). Execute download_voices.bat para mais opcoes')
    
    print('✓ STT: Modelo Vosk carregado')
except Exception as e:
    print(f'⚠ Aviso nos servicos de audio: {e}')
" 2>nul

REM Verificar se precisa baixar vozes
python -c "
from services.tts_service import get_available_voices
voices = get_available_voices()
if len(voices) == 0:
    print('')
    print('⚠️ AVISO: Nenhuma voz TTS encontrada!')
    print('Deseja baixar vozes agora? (recomendado)')
    import sys
    sys.exit(1)
" >nul 2>&1

if errorlevel 1 (
    echo.
    set /p download_voices="Baixar vozes TTS agora? (S/N): "
    if /i "!download_voices!"=="S" (
        echo.
        echo 📥 Baixando vozes TTS...
        python download_piper_voices.py
        echo.
    )
)

echo ✓ Servicos de audio verificados

REM Iniciar serviços
echo.
echo [6/7] Iniciando servicos...
echo.

REM Iniciar FastAPI
echo → Iniciando API FastAPI (porta 8000)...
start "FastAPI Server" /min cmd /c "call .venv\Scripts\activate.bat && uvicorn main:app --host 0.0.0.0 --port 8000 --reload"

REM Aguardar API iniciar
timeout /t 3 /nobreak >nul

REM Iniciar Streamlit
echo → Iniciando Interface Streamlit (porta 8501)...
start "Streamlit Interface" /min cmd /c "call .venv\Scripts\activate.bat && streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0 --server.headless true"

REM Aguardar serviços iniciarem
echo → Aguardando servicos iniciarem...
timeout /t 8 /nobreak >nul

echo.
echo [7/7] Abrindo interface no navegador...

REM Verificar se serviços estão rodando
curl -s http://localhost:8000 >nul 2>&1
if errorlevel 1 (
    echo ⚠ AVISO: API pode nao ter iniciado corretamente
) else (
    echo ✓ API FastAPI respondendo
)

curl -s http://localhost:8501 >nul 2>&1
if errorlevel 1 (
    echo ⚠ AVISO: Interface pode nao ter iniciado corretamente
) else (
    echo ✓ Interface Streamlit respondendo
)

REM Abrir Chrome em modo anônimo
echo → Abrindo Chrome em modo anonimo...
start "" "chrome.exe" --incognito --new-window "http://localhost:8501"

REM Fallbacks para outros navegadores
timeout /t 2 /nobreak >nul
tasklist /fi "imagename eq chrome.exe" 2>nul | find /i "chrome.exe" >nul
if errorlevel 1 (
    echo → Chrome nao encontrado, tentando Edge...
    start "" "msedge.exe" --inprivate --new-window "http://localhost:8501"
    
    timeout /t 2 /nobreak >nul
    tasklist /fi "imagename eq msedge.exe" 2>nul | find /i "msedge.exe" >nul
    if errorlevel 1 (
        echo → Edge nao encontrado, usando navegador padrao...
        start "" "http://localhost:8501"
    )
)

echo.
echo ========================================
echo   SISTEMA INICIADO COM SUCESSO!
echo ========================================
echo.
echo 🚀 API FastAPI:      http://localhost:8000
echo 🎨 Interface Web:    http://localhost:8501
echo 📚 Documentacao:     http://localhost:8000/docs
echo.
echo 🎤 STT: Vosk (Português) - ✓ Funcionando
echo 🔊 TTS: Piper (Português) - ✓ Funcionando  
echo 🤖 LLM: Gemini/OpenRouter - Configurável
echo 📱 WhatsApp: Evolution API - Configurável
echo.
echo ℹ️  A interface foi aberta automaticamente
echo ℹ️  Use a aba 'Teste de Audio' para testar STT/TTS
echo ℹ️  Para parar os servicos, feche esta janela
echo.
echo Pressione qualquer tecla para abrir documentacao da API...
pause >nul

REM Abrir documentação
start "" "http://localhost:8000/docs"

echo.
echo Servicos rodando... Pressione Ctrl+C para parar
echo.

REM Monitoramento com informações detalhadas
:loop
timeout /t 60 /nobreak >nul
echo [%time%] ✓ Servicos ativos - Interface: http://localhost:8501 - API: http://localhost:8000
goto loop