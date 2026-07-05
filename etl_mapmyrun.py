import os
import time
import glob
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from sqlalchemy import create_engine, text
from sqlalchemy.types import Date
import urllib

# ==========================================
# Configurações do Projeto
# ==========================================
DOWNLOAD_DIR = r"G:\Meu Drive\01_Portfólio_Rogério_Hatsuo_Yoshitake\03_Projetos\MapMyRun"
FINAL_FILENAME = "MapMyRunTraining.csv"
FINAL_FILE_PATH = os.path.join(DOWNLOAD_DIR, FINAL_FILENAME)
LOGIN_URL = "https://www.mapmyfitness.com/auth/login/?next=%2Fworkouts%2Fdashboard%2Flifetime"
EMAIL = "rogerio.yoshitake@gmail.com"
PASSWORD = "Rhy182609*/"
SQL_SERVER = r"Notebook\YOSHITAKE_SQL"
DB_NAME = "MapMyRun"
TABLE_NAME = "MapMyRunTraining"

def setup_driver():
    """
    Configura o driver do Chrome para automação (Selenium).
    Define a pasta de download padrão e outras preferências.
    """
    print("--- Configurando Driver do Chrome ---")
    options = webdriver.ChromeOptions()
    prefs = {
        "download.default_directory": DOWNLOAD_DIR,       # Define pasta de download
        "download.prompt_for_download": False,            # Não perguntar onde salvar
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True
    }
    options.add_experimental_option("prefs", prefs)
    # options.add_argument("--headless") # Comentado para ver o navegador abrindo
    
    # Instala e inicia o driver compatível com a versão do Chrome instalada
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    return driver

def login_and_download(driver):
    """
    Realiza o login no site MapMyFitness e clica no botão de exportar CSV.
    Inclui uma pausa manual caso detecte CAPTCHA.
    """
    print("--- Iniciando Processo de Login e Download ---")
    print("Navegando para a página de login...")
    driver.get(LOGIN_URL)
    
    wait = WebDriverWait(driver, 20)
    
    # Preenchimento das credenciais
    print("Inserindo credenciais...")
    try:
        # Aguarda o campo de email aparecer e insere o email
        email_field = wait.until(EC.presence_of_element_located((By.NAME, "email")))
        email_field.send_keys(EMAIL)
        
        # Insere a senha
        password_field = driver.find_element(By.NAME, "password")
        password_field.send_keys(PASSWORD)
        
        # Clica no botão de Login
        login_button = driver.find_element(By.XPATH, "//button[@type='submit'] | //input[@type='submit']")
        login_button.click()
        print("Login enviado.")
        
        # Verificação de CAPTCHA ou falha no login
        time.sleep(5) # Aguarda um pouco para o redirecionamento
        if "dashboard" not in driver.current_url:
            print("\n!!! ATENÇÃO !!!")
            print("Parece que o login não foi completado automaticamente (possível CAPTCHA).")
            print("Por favor, resolva o CAPTCHA no navegador aberto.")
            input("Depois de resolver e entrar no Dashboard, pressione ENTER aqui para continuar...")
            
    except Exception as e:
        print(f"Erro durante a interação de login: {e}")
        # Tentativa de fallback: pressionar Enter no campo de senha
        password_field.send_keys(Keys.RETURN)

    # Aguarda o carregamento do Dashboard
    print("Aguardando o Dashboard...")
    time.sleep(5) 
    
    # Busca e clica no botão de Exportar CSV
    print("Procurando botão de Exportar...")
    try:
        # Tenta encontrar o botão por texto ou link
        export_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Export as CSV')] | //button[contains(text(), 'Export as CSV')] | //a[contains(@href, 'export')]")))
        export_btn.click()
        print("Botão de Exportar clicado.")
    except Exception as e:
        print(f"Não foi possível encontrar o botão pelo texto. Tentando busca genérica por CSV. Erro: {e}")
        # Fallback: tenta encontrar qualquer link que contenha 'csv'
        try:
            export_btn = driver.find_element(By.XPATH, "//a[contains(@href, 'csv')]")
            export_btn.click()
            print("Botão de Exportar clicado (método alternativo).")
        except Exception as e2:
            print(f"Falha ao exportar. Salvando página para debug.")
            with open(os.path.join(DOWNLOAD_DIR, "debug_page.html"), "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            raise e2

    # Aguarda o download completar
    print("Aguardando conclusão do download...")
    time.sleep(10) 

def rename_latest_file():
    """
    Encontra o arquivo CSV mais recente na pasta e o renomeia para o nome padrão.
    """
    print("--- Renomeando Arquivo Baixado ---")
    # Lista todos os arquivos .csv na pasta
    list_of_files = glob.glob(os.path.join(DOWNLOAD_DIR, "*.csv"))
    if not list_of_files:
        raise Exception("Nenhum arquivo CSV encontrado na pasta de download.")
    
    # Pega o arquivo mais recente (baseado na data de criação)
    latest_file = max(list_of_files, key=os.path.getctime)
    
    # Se já existe um arquivo com o nome final, remove o antigo
    if os.path.exists(FINAL_FILE_PATH):
        try:
            # Se for o mesmo arquivo, não faz nada
            if os.path.abspath(latest_file) == os.path.abspath(FINAL_FILE_PATH):
                print("O arquivo já está com o nome correto.")
                return
            os.remove(FINAL_FILE_PATH)
        except Exception as e:
            print(f"Aviso: Não foi possível remover o arquivo existente: {e}")

    # Renomeia o arquivo baixado
    os.rename(latest_file, FINAL_FILE_PATH)
    print(f"Arquivo renomeado para: {FINAL_FILENAME}")

def process_and_load_db():
    """
    Lê o CSV, trata os dados (datas) e carrega no SQL Server.
    """
    print("--- Processando CSV e Carregando no Banco de Dados ---")
    
    # Leitura do CSV (tenta UTF-8, se falhar tenta ISO-8859-1)
    try:
        df = pd.read_csv(FINAL_FILE_PATH, encoding='utf-8')
    except UnicodeDecodeError:
        print("UTF-8 falhou, tentando ISO-8859-1...")
        df = pd.read_csv(FINAL_FILE_PATH, encoding='ISO-8859-1')
    
    print(f"Linhas carregadas: {len(df)}")
    
    # Tradução das colunas
    print("Traduzindo colunas...")
    column_mapping = {
        'Date Submitted': 'Data Envio',
        'Workout Date': 'Data Treino',
        'Activity Type': 'Tipo Atividade',
        'Calories Burned (kCal)': 'Calorias (kCal)',
        'Distance (km)': 'Distancia (km)',
        'Workout Time (seconds)': 'Tempo Treino (s)',
        'Avg Pace (min/km)': 'Ritmo Medio (min/km)',
        'Max Pace (min/km)': 'Ritmo Max (min/km)',
        'Avg Speed (km/h)': 'Velocidade Media (km/h)',
        'Max Speed (km/h)': 'Velocidade Max (km/h)',
        'Avg Heart Rate': 'Freq Cardiaca Media',
        'Steps': 'Passos',
        'Notes': 'Notas',
        'Source': 'Fonte',
        'Link': 'Link'
    }
    df.rename(columns=column_mapping, inplace=True)
    
    # Tratamento de Datas
    print("Convertendo colunas de data...")
    
    def clean_date_truncate(x):
        """
        Função auxiliar para limpar datas.
        Remove pontos e trunca o nome do mês para 3 letras (ex: 'July' -> 'Jul').
        Isso padroniza datas mistas como 'Nov. 27' e 'July 29'.
        """
        if not isinstance(x, str):
            return x
        x = x.replace('.', '') # Remove pontos
        parts = x.split(' ')
        if len(parts) >= 3:
            month = parts[0][:3] # Pega apenas as 3 primeiras letras do mês
            return f"{month} {parts[1]} {parts[2]}"
        return x

    # Atualiza a lista de colunas de data com os novos nomes em português
    date_cols = ['Data Envio', 'Data Treino']
    for col in date_cols:
        if col in df.columns:
            # Aplica a limpeza
            df[col] = df[col].apply(clean_date_truncate)
            # Converte para datetime do Pandas
            df[col] = pd.to_datetime(df[col], format='%b %d, %Y', errors='coerce')
            print(f"Coluna '{col}' convertida para datetime.")
    
    # Conexão com SQL Server
    print("Conectando ao SQL Server...")
    
    # String de conexão para o banco 'master' (para criar o DB se não existir)
    params = urllib.parse.quote_plus(f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={SQL_SERVER};DATABASE=master;Trusted_Connection=yes;")
    engine_master = create_engine(f"mssql+pyodbc:///?odbc_connect={params}", isolation_level="AUTOCOMMIT")
    
    # Cria o banco de dados se não existir
    with engine_master.connect() as conn:
        conn.execute(text(f"IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = '{DB_NAME}') CREATE DATABASE [{DB_NAME}]"))
        print(f"Banco de dados '{DB_NAME}' garantido.")
    
    # Conecta ao banco de dados específico do projeto
    params_db = urllib.parse.quote_plus(f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={SQL_SERVER};DATABASE={DB_NAME};Trusted_Connection=yes;")
    engine_db = create_engine(f"mssql+pyodbc:///?odbc_connect={params_db}")
    
    # Upload para o SQL
    print(f"Carregando dados na tabela '{TABLE_NAME}'...")
    
    # Define o tipo das colunas de data explicitamente como DATE (sem hora)
    dtype_mapping = {
        'Data Envio': Date(),
        'Data Treino': Date()
    }
    
    # Salva o DataFrame no banco (substitui a tabela se existir)
    df.to_sql(TABLE_NAME, engine_db, if_exists='replace', index=False, dtype=dtype_mapping)
    print("Upload concluído com sucesso!")

def main():
    """
    Função principal que orquestra todo o fluxo ETL.
    """
    driver = setup_driver()
    try:
        login_and_download(driver)
        rename_latest_file()
        process_and_load_db()
    except Exception as e:
        print(f"Ocorreu um erro durante a execução: {e}")
    finally:
        # Garante que o navegador seja fechado no final
        driver.quit()

if __name__ == "__main__":
    main()
