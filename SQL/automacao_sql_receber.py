import win32com.client
import pyodbc
import os
import time

# Caminho da planilha com macro
CAMINHO_PLANILHA = r"C:\Users\115346\TENDA ATACADO SA\Time MKT - Retail\Financeiro\Controle_Financeiro\Controle_Financeiro_Retail_Media_2025.xlsb"

# Nome da macro VBA
NOME_MACRO = "Exportar_SQL_Receber"

# Caminho do arquivo SQL gerado
CAMINHO_SQL = r"C:\Users\115346\OneDrive - TENDA ATACADO SA\BI_RetailMedia - Documentos\10_Queries_SQL\INSERT_RM_BASE_FINAN_REC_2025.sql"

# Dados da conexão
SERVIDOR = "TENDADBSQL1"
BANCO = "Retail_Media"

def rodar_macro():
    print("Abrindo Excel em segundo plano...")
    excel = win32com.client.Dispatch("Excel.Application")
    excel.Visible = False

    wb = excel.Workbooks.Open(CAMINHO_PLANILHA)
    print("Rodando macro...")
    excel.Application.Run(NOME_MACRO)
    time.sleep(2)  # Pequena pausa para garantir que o arquivo .sql seja salvo

    wb.Close(SaveChanges=True)
    excel.Quit()
    print("Macro executada e Excel fechado.")

def executar_sql():
    print("Lendo script SQL...")
    with open(CAMINHO_SQL, 'r', encoding='utf-8') as f:
        script = f.read()

    print("Conectando ao SQL Server...")
    conn_str = (
        f"DRIVER={{SQL Server}};"
        f"SERVER={SERVIDOR};"
        f"DATABASE={BANCO};"
        f"Trusted_Connection=yes;"  # Usa autenticação do Windows
    )

    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()

    print("Executando script SQL...")
    cursor.execute(script)
    conn.commit()

    cursor.close()
    conn.close()
    print("Script executado com sucesso.")

def main():
    rodar_macro()
    executar_sql()

if __name__ == "__main__":
    main()
