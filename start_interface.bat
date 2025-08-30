@echo off
echo Iniciando Interface Grafica do Agent_BD_Vosk_Evolution...
echo.

REM Ativar ambiente virtual
call .venv\Scripts\activate.bat

REM Verificar se o .env existe
if not exist .env (
    echo AVISO: Arquivo .env nao encontrado!
    echo Sera criado um arquivo .env padrao.
    echo.
)

REM Criar diretórios necessários
if not exist logs mkdir logs
if not exist received_audios mkdir received_audios
if not exist generated_audios mkdir generated_audios
if not exist data mkdir data

REM Iniciar interface Streamlit
echo Iniciando interface grafica na porta 8501...
echo Acesse: http://localhost:8501 para usar a interface
echo.
echo Para parar a interface, pressione Ctrl+C
echo.
streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0