import os
import time
import shutil
import logging
import urllib3
import warnings
from datetime import datetime

# Bibliotecas Selenium
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException

# Gerenciador de Driver
from webdriver_manager.chrome import ChromeDriverManager

# --- 1. CONFIGURAÇÕES DE AMBIENTE ---
# Ignorar avisos de SSL (necessário para rede corporativa)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
warnings.filterwarnings("ignore", category=urllib3.exceptions.InsecureRequestWarning)

# Credenciais e URLs
URL = "https://jsl.trafegus.com.br/"
USER = "JSL_SSMA"
PASS = "Jslsa@2023"

# Datas do Filtro (Conforme solicitado no prompt)
DATA_DE = "29/12/2025"
DATA_ATE = "04/01/2025"

# Caminhos de Diretório
DIR_DOWNLOAD_PADRAO = os.path.join(os.path.expanduser("~"), "Downloads")
DIR_DESTINO = r"G:\Meu Drive\01_Portfólio_Rogério_Hatsuo_Yoshitake\03_Projetos\00_Projetos_Pessoais\Python_Projects"
# Nome do arquivo com Data Stamp
NOME_ARQUIVO_FINAL = f"Relatorio_Velocidade_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

def configurar_driver_blindado():
    """
    Configura o Chrome para rodar em ambientes corporativos bloqueados.
    Remove verificação de SSL e desativa sandbox para evitar crash.
    """
    print(">> [SETUP] Iniciando configuração do Driver (Modo V5)...")
    
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-dev-shm-usage") # Evita erro de memória
    options.add_argument("--no-sandbox")            # Evita erro de permissão
    options.add_argument("--disable-gpu")           # Evita erro gráfico
    options.add_argument("--ignore-certificate-errors") # Ignora SSL no navegador
    
    # Variáveis de ambiente para o Webdriver Manager baixar o driver sem travar no firewall
    os.environ['WDM_SSL_VERIFY'] = '0'
    os.environ['WDM_LOG_LEVEL'] = '0'
    
    try:
        servico = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=servico, options=options)
        return driver
    except Exception as e:
        print(f">> [AVISO] Download automático falhou: {e}")
        print(">> [AÇÃO] Tentando driver local 'chromedriver.exe'...")
        try:
            driver = webdriver.Chrome(options=options)
            return driver
        except:
            raise Exception("FALHA CRÍTICA: Não foi possível iniciar o navegador. Certifique-se de que o 'chromedriver.exe' está na pasta.")

def forcar_preenchimento_js(driver, elemento, valor):
    """Insere valor via JavaScript (burla máscaras de data e bloqueios de input)."""
    driver.execute_script("arguments[0].value = arguments[1];", elemento, valor)
    driver.execute_script("arguments[0].dispatchEvent(new Event('change'));", elemento)
    driver.execute_script("arguments[0].dispatchEvent(new Event('input'));", elemento)

def automacao_trafegus():
    driver = None
    try:
        driver = configurar_driver_blindado()
        wait = WebDriverWait(driver, 30) # Timeout aumentado para 30s
        
        # --- PASSO 1: ACESSAR ---
        print(">> 1. Acessando Trafegus...")
        driver.get(URL)
        
        # --- PASSO 2: LOGIN ---
        print(">> 2. Realizando Login...")
        
        # Usuário
        elem_user = wait.until(EC.presence_of_element_located((By.XPATH, "//input[contains(@placeholder, 'Login') or contains(@name, 'login') or contains(@class, 'form-control')]")))
        elem_user.clear()
        elem_user.send_keys(USER)

        # Senha
        elem_pass = driver.find_element(By.XPATH, "//input[@type='password']")
        elem_pass.clear()
        elem_pass.send_keys(PASS)
        
        # Botão ACESSAR (Correção baseada na Imagem: Texto Maiúsculo)
        print("   -> Clicando em ACESSAR...")
        try:
            # Tenta clicar no botão vermelho "ACESSAR"
            btn_acessar = driver.find_element(By.XPATH, "//button[contains(text(), 'ACESSAR')]")
            btn_acessar.click()
        except:
            # Plano B: Apertar Enter no campo de senha
            print("   -> (Botão não clicável, usando ENTER no teclado)")
            elem_pass.send_keys(Keys.ENTER)

        # --- PASSO 3: NAVEGAÇÃO MENU ---
        print(">> 3. Navegando no Menu...")
        
        # Garante que logou esperando o menu lateral aparecer
        wait.until(EC.presence_of_element_located((By.CLASS_NAME, "sidebar-toggle")))
        
        # 3.1 Clicar em RELATÓRIOS
        print("   -> 3.1 Menu: Relatórios")
        # Às vezes o menu precisa ser aberto clicando no sanduíche primeiro
        try:
            menu_btn = driver.find_element(By.CLASS_NAME, "sidebar-toggle")
            menu_btn.click()
            time.sleep(1)
        except:
            pass

        wait.until(EC.element_to_be_clickable((By.XPATH, "//span[contains(text(), 'Relatórios')]"))).click()
        
        # 3.2 Clicar em EVENTOS
        print("   -> 3.2 Submenu: Eventos")
        wait.until(EC.element_to_be_clickable((By.XPATH, "//span[contains(text(), 'Eventos')]"))).click()
        
        # 3.3 Clicar em VELOCIDADE VIOLADA
        print("   -> 3.3 Relatório: Velocidade Violada")
        link_relatorio = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Velocidade Violada')]")))
        link_relatorio.click()
        
        # --- PASSO 4: FILTROS ---
        print(">> 4. Abrindo Filtros...")
        # Clicar no ícone de Funil Vermelho (baseado na Imagem 4)
        try:
            btn_filtro = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(@class, 'btn-danger') and .//i[contains(@class, 'filter')]] | //button[@title='Filtro']")))
            btn_filtro.click()
            time.sleep(1)
        except:
            print("   (Painel de filtros já parece estar aberto)")

        # --- PASSO 5 e 6: DATAS ---
        print(f">> 5-6. Inserindo Datas: {DATA_DE} até {DATA_ATE}")
        
        # Campo Data DE (Primeiro input de data)
        input_de = wait.until(EC.presence_of_element_located((By.XPATH, "(//input[contains(@class, 'datepicker') or contains(@data-mask, 'date')])[1]")))
        forcar_preenchimento_js(driver, input_de, DATA_DE)
        
        # Campo Data ATÉ (Segundo input de data)
        input_ate = driver.find_element(By.XPATH, "(//input[contains(@class, 'datepicker') or contains(@data-mask, 'date')])[2]")
        forcar_preenchimento_js(driver, input_ate, DATA_ATE)

        # --- PASSO 7: ATUALIZAR GRID ---
        print(">> 7. Atualizando Grid (Sincronizar)...")
        # Botão Vermelho com ícone de Sync (Imagem 6)
        btn_atualizar = driver.find_element(By.XPATH, "//button[contains(@class, 'btn-danger') and .//i[contains(@class, 'sync')]] | //button[contains(@class, 'refresh')]")
        driver.execute_script("arguments[0].click();", btn_atualizar)
        
        # Espera técnica para carregamento dos dados
        print("   -> Aguardando 10 segundos para carga dos dados...")
        time.sleep(10)

        # --- PASSO 8: DOWNLOAD CSV ---
        print(">> 8. Baixando CSV...")
        # Botão CSV (Imagem 7 - Ícone Verde/Planilha)
        # Procura por botão que tenha texto CSV ou classe de excel/csv
        btn_csv = driver.find_element(By.XPATH, "//button[contains(text(), 'CSV') or contains(text(), 'csv') or .//i[contains(@class, 'file-excel')]]")
        driver.execute_script("arguments[0].click();", btn_csv)

        # --- GESTÃO DE ARQUIVO (MOVE PARA G: DRIVE) ---
        print(">> Monitorando pasta de Downloads...")
        timeout = 60
        fim_tempo = time.time() + timeout
        sucesso = False
        
        while time.time() < fim_tempo:
            # Lista arquivos na pasta de download
            arquivos = os.listdir(DIR_DOWNLOAD_PADRAO)
            csvs = [f for f in arquivos if f.endswith('.csv')]
            
            if csvs:
                # Pega o caminho completo dos CSVs
                full_paths = [os.path.join(DIR_DOWNLOAD_PADRAO, f) for f in csvs]
                # Acha o mais recente
                mais_recente = max(full_paths, key=os.path.getctime)
                
                # Se o arquivo foi criado nos últimos 60 segundos, é o nosso
                if (time.time() - os.path.getctime(mais_recente)) < 60:
                    print(f"   -> Arquivo detectado: {os.path.basename(mais_recente)}")
                    
                    # Verifica/Cria diretório de destino
                    if not os.path.exists(DIR_DESTINO):
                        print(f"   -> Criando diretório: {DIR_DESTINO}")
                        os.makedirs(DIR_DESTINO)
                    
                    caminho_final = os.path.join(DIR_DESTINO, NOME_ARQUIVO_FINAL)
                    
                    # Loop de tentativa de mover (caso o arquivo esteja em uso/downloading)
                    for i in range(5):
                        try:
                            shutil.move(mais_recente, caminho_final)
                            print("\n" + "="*50)
                            print(f"SUCESSO TOTAL! Arquivo salvo em:\n{caminho_final}")
                            print("="*50)
                            sucesso = True
                            break
                        except Exception as e:
                            time.sleep(2) # Espera o download terminar de fato
                    
                    if sucesso: break
            
            time.sleep(1)
        
        if not sucesso:
            print("\n[ERRO] O download não foi concluído ou encontrado no tempo limite.")

    except Exception as e:
        print("\n" + "!"*40)
        print(f"[ERRO NA EXECUÇÃO]: {e}")
        print("!"*40)
        if driver:
            try:
                driver.save_screenshot("erro_print_v5.png")
                print("Print do erro salvo como 'erro_print_v5.png'")
            except:
                pass

    finally:
        if driver:
            print(">> Encerrando navegador.")
            driver.quit()

if __name__ == "__main__":
    automacao_trafegus()