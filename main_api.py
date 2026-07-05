from fastapi import FastAPI, HTTPException
import pandas as pd
from sqlalchemy import create_engine
import urllib
import uvicorn

app = FastAPI(title="CABOFIX API", description="API para consumo de dados do SQL Server")

# --- CONFIGURAÇÕES DE CONEXÃO ---
SERVER = r'NOTEBOOK\YOSHITAKE_SQL'
DATABASE = 'CABOFIX'
TABLE = 'tbAPontProd_Cabofix'

def get_db_engine():
    connection_string = (
        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
        f"SERVER={SERVER};"
        f"DATABASE={DATABASE};"
        f"Trusted_Connection=yes;"
    )
    quoted_conn = urllib.parse.quote_plus(connection_string)
    return create_engine(f"mssql+pyodbc:///?odbc_connect={quoted_conn}")

@app.get("/")
def read_root():
    return {"message": "Bem-vindo à API CABOFIX. Acesse /docs para ver a documentação."}

@app.get("/dados")
def get_all_data():
    """Retorna todos os registros da tabela de apontamento."""
    try:
        engine = get_db_engine()
        query = f"SELECT TOP 100 * FROM {TABLE} ORDER BY Carimbo_Data_Hora DESC"
        df = pd.read_sql(query, engine)
        
        # Converte para dicionário (JSON)
        # Orient="records" faz cada linha ser um objeto JSON
        return df.to_dict(orient="records")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao acessar o banco de dados: {str(e)}")

@app.get("/dados/maquina/{nome_maquina}")
def get_by_machine(nome_maquina: str):
    """Filtra os dados por nome da máquina."""
    try:
        engine = get_db_engine()
        query = f"SELECT * FROM {TABLE} WHERE Maquina = '{nome_maquina}'"
        df = pd.read_sql(query, engine)
        return df.to_dict(orient="records")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao filtrar por máquina: {str(e)}")

if __name__ == "__main__":
    # Roda o servidor na porta 8000
    # 0.0.0.0 permite que o computador seja acessado por outros aparelhos na mesma rede
    uvicorn.run(app, host="0.0.0.0", port=8000)
