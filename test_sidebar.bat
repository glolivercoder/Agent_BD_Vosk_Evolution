@echo off
echo Testando Sidebar do Streamlit...
echo.

call .venv\Scripts\activate.bat

echo Iniciando teste na porta 8502...
echo Acesse: http://localhost:8502
echo.

streamlit run test_streamlit.py --server.port 8502 --server.address 0.0.0.0