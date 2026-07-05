@echo off
REM =====================================================
REM Script para iniciar o agendador de atualizacoes
REM =====================================================

echo.
echo Iniciando agendador de atualizacoes...
echo.

REM Ativa o ambiente virtual
call .venv\Scripts\activate.bat

REM Executa o agendador
python scheduler_apontamentos.py

pause
