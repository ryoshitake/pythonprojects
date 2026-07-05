@echo off
REM Navega para a pasta do projeto
cd /d "G:\Meu Drive\01_Portfólio_Rogério_Hatsuo_Yoshitake\03_Projetos\00_Projetos_Pessoais\Python_Projects"

REM Ativa o ambiente virtual
call .venv\Scripts\activate.bat

REM Executa o script
python 05_Scrapping_Apont_Prod_Cabofix.py --once

REM Pausa para ver a saída
pause