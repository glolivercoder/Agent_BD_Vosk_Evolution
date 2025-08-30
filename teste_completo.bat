@echo off
title Teste Completo - Agent BD Vosk Evolution
color 0B
echo.
echo ==========================================
echo   TESTE COMPLETO DO SISTEMA
echo ==========================================
echo.

REM Ativar ambiente virtual
echo [1/4] Ativando ambiente virtual...
call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo ❌ ERRO: Ambiente virtual nao encontrado!
    pause
    exit /b 1
)
echo ✅ Ambiente virtual ativo

REM Testar dependencias
echo.
echo [2/4] Testando dependencias...
python -c "import streamlit, fastapi, vosk, pandas, plotly; print('✅ Todas as dependencias OK')" 2>nul
if errorlevel 1 (
    echo ❌ ERRO: Dependencias faltando!
    echo Execute: pip install -r requirements.txt
    pause
    exit /b 1
)

REM Testar arquivos principais
echo.
echo [3/4] Testando arquivos principais...
if not exist "streamlit_app.py" (
    echo ❌ ERRO: streamlit_app.py nao encontrado!
    pause
    exit /b 1
)
if not exist "main.py" (
    echo ❌ ERRO: main.py nao encontrado!
    pause
    exit /b 1
)
echo ✅ Arquivos principais OK

REM Testar Streamlit
echo.
echo [4/4] Testando Streamlit...
echo → Iniciando teste do Streamlit (porta 8503)...

REM Iniciar Streamlit em background para teste
start "Teste Streamlit" /min cmd /c "streamlit run test_streamlit.py --server.port 8503 --server.headless true"

REM Aguardar inicializar
timeout /t 5 /nobreak >nul

REM Testar se está respondendo
curl -s http://localhost:8503 >nul 2>&1
if errorlevel 1 (
    echo ❌ Streamlit nao iniciou corretamente
) else (
    echo ✅ Streamlit funcionando!
    echo → Abrindo teste no navegador...
    start "" "http://localhost:8503"
)

echo.
echo ==========================================
echo   TESTE CONCLUIDO!
echo ==========================================
echo.
echo 🧪 Teste Streamlit: http://localhost:8503
echo.
echo Pressione qualquer tecla para continuar...
pause >nul

echo.
echo Deseja iniciar o sistema completo? (S/N)
set /p resposta="> "

if /i "%resposta%"=="S" (
    echo.
    echo Iniciando sistema completo...
    call Iniciar_BD_Agent_Vosk.bat
) else (
    echo.
    echo Teste finalizado.
    pause
)