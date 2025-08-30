@echo off
echo Iniciando Agent_BD_Vosk_Evolution...
echo.

REM Ativar ambiente virtual
call .venv\Scripts\activate.bat

REM Verificar se o .env existe
if not exist .env (
    echo AVISO: Arquivo .env nao encontrado!
    echo Copie .env.example para .env e configure suas variaveis.
    echo.
    pause
    exit /b 1
)

REM Criar diretórios necessários
if not exist logs mkdir logs
if not exist received_audios mkdir received_audios
if not exist generated_audios mkdir generated_audios

REM Iniciar servidor
echo Iniciando servidor FastAPI na porta 8000...
echo Acesse: http://localhost:8000/docs para ver a documentacao da API
echo.
uvicorn main:app --host 0.0.0.0 --port 8000 --reload