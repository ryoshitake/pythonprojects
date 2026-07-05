import os
import time
import shutil
import urllib3
import warnings
from datetime import datetime

# Bibliotecas Selenium
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

# Gerenciador de Driver
from webdriver_manager.chrome import ChromeDriverManager

# --- CONFIGURAÇÕES ---
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
warnings.filterwarnings("ignore", category=urllib3.exceptions.InsecureRequestWarning)

# Dados de Acesso
URL_BASE = "https://jsl.trafegus.com.br"
URL_LOGIN = f"{URL_BASE}/"
# URL direta do relatório para caso o menu falhe (Fallback)
URL_RELATORIO = f"{URL_BASE}/trafeguswebnovo/relatoriovelocidadeviolada"

USER = "JSL_SSMA"
PASS = "Jslsa@2023"

# Filtros
DATA_DE = "01/01/2026"
DATA_ATE = "09/01/2026"

# Caminhos
DIR_DOWNLOAD_PADRAO = os.path.join(os.path.expanduser("~"), "Downloads")
DIR_DESTINO = r"G:\Meu Drive\01_Portfólio_Rogério_Hatsuo_Yoshitake\03_Projetos\00_Projetos_Pessoais\Python_Projects"
NOME_ARQUIVO_FINAL = f"BaseRelatVelocidadeTrafegus.csv"

def configurar_driver_v11():
    print(">> [SETUP] Iniciando Driver V11 (Visual + Teleporte)...")
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--no-sandbox")
    options.add_argument("--ignore-certificate-errors")
    options.add_argument("--disable-gpu")
    
    os.environ['WDM_SSL_VERIFY'] = '0'
    os.environ['WDM_LOG_LEVEL'] = '0'
    
    try:
        servico = Service(ChromeDriverManager().install())
        return webdriver.Chrome(service=servico, options=options)
    except:
        return webdriver.Chrome(options=options)

def destacar_visual(driver, elemento):
    """
    Usa OUTLINE em vez de BORDER para não quebrar o layout do menu.
    Destaque vermelho grosso e fundo amarelo claro.
    """
    try:
        driver.execute_script("arguments[0].style.outline = '5px solid red';", elemento)
        driver.execute_script("arguments[0].style.backgroundColor = 'yellow';", elemento)
        driver.execute_script("arguments[0].style.color = 'black';", elemento) # Garante contraste
        time.sleep(1) # Pausa de 1 segundo para você ver o destaque
    except:
        pass

def clicar_com_destaque(driver, elemento):
    """Destaca e clica."""
    destacar_visual(driver, elemento)
    # Tenta clique padrão primeiro, depois JS
    try:
        elemento.click()
    except:
        driver.execute_script("arguments[0].click();", elemento)

def preencher_com_destaque(driver, elemento, valor):
    """Destaca e preenche."""
    destacar_visual(driver, elemento)
    driver.execute_script(f"arguments[0].value = '{valor}';", elemento)
    # Eventos para ativar o formulário
    driver.execute_script("arguments[0].dispatchEvent(new Event('change'));", elemento)
    driver.execute_script("arguments[0].dispatchEvent(new Event('input'));", elemento)

def tratar_paginacao(driver):
    """
    Tenta expandir o número de linhas por página e salva o HTML para debug.
    """
    print("\n>> [PAGINAÇÃO] Iniciando tratamento...")
    
    # 1. Salvar HTML para análise (CRÍTICO para sabermos os seletores corretos)
    try:
        with open("debug_trafegus_report.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        print("   -> HTML da página salvo em 'debug_trafegus_report.html'.")
    except Exception as e:
        print(f"   [AVISO] Não foi possível salvar HTML de debug: {e}")

    # 2. Tentar expandir linhas (Heurística)
    try:
        # Procura por SELECTs que geralmente controlam paginação (próximos do rodapé ou topo de grids)
        selects = driver.find_elements(By.TAG_NAME, "select")
        paginacao_select = None
        
        for sel in selects:
            # Critério: geralmente tem opções numéricas como 10, 25, 50, 100 ou "Todos"
            opcoes = [opts.text for opts in Select(sel).options]
            if any(x in ["100", "Todos", "All", "500"] for x in opcoes):
                paginacao_select = sel
                break
        
        if paginacao_select:
            destacar_visual(driver, paginacao_select)
            select_obj = Select(paginacao_select)
            
            # Tenta selecionar o maior valor numérico ou "Todos"
            melhor_opcao = None
            max_valor = 0
            
            for opt in select_obj.options:
                texto = opt.text.strip()
                if texto.lower() in ["todos", "all", "tudo"]:
                    melhor_opcao = texto
                    max_valor = 999999
                    break
                if texto.isdigit():
                    val = int(texto)
                    if val > max_valor:
                        max_valor = val
                        melhor_opcao = texto
            
            if melhor_opcao:
                print(f"   -> Selecionando '{melhor_opcao}' registros por página...")
                select_obj.select_by_visible_text(melhor_opcao)
                time.sleep(5) # Aguarda recarregar grid
            else:
                print("   -> Nenhuma opção de expansão óbvia encontrada no select.")
        else:
            print("   -> Nenhum dropdown de paginação padrão encontrado.")
            
    except Exception as e:
        print(f"   [AVISO] Falha ao tentar expandir linhas: {e}") 


def automacao_trafegus_v11():
    driver = None
    try:
        driver = configurar_driver_v11()
        wait = WebDriverWait(driver, 30)
        
        # --- 1. ACESSAR ---
        print(">> 1. Acessando site...")
        driver.get(URL_LOGIN)
        
        # --- 2. LOGIN ---
        print(">> 2. Login...")
        elem_user = wait.until(EC.presence_of_element_located((By.ID, "usua_login")))
        preencher_com_destaque(driver, elem_user, USER)
        
        elem_pass = driver.find_element(By.ID, "usua_senha")
        preencher_com_destaque(driver, elem_pass, PASS)
        
        print("   -> Clicando em ACESSAR...")
        btn_acessar = driver.find_element(By.XPATH, "//input[@value='ACESSAR']")
        clicar_com_destaque(driver, btn_acessar)

        # --- 3. NAVEGAÇÃO (ESTRATÉGIA TELEPORTE) ---
        print(">> 3. Navegando para o Relatório...")
        
        # Tentativa 1: Via Menu (Visual para você ver)
        navegacao_sucesso = False
        try:
            # Espera carregar a home
            wait.until(EC.presence_of_element_located((By.ID, "menu-button")))
            
            print("   -> (Tentativa Visual) Abrindo Menu...")
            menu_btn = driver.find_element(By.ID, "menu-button")
            clicar_com_destaque(driver, menu_btn)
            time.sleep(1)
            
            print("   -> Clicando em Relatórios...")
            link_rel = wait.until(EC.visibility_of_element_located((By.XPATH, "//a[contains(text(), 'Relatórios')]")))
            clicar_com_destaque(driver, link_rel)
            time.sleep(1)
            
            print("   -> Clicando em Eventos...")
            link_evt = wait.until(EC.visibility_of_element_located((By.XPATH, "//a[contains(text(), 'Eventos')]")))
            clicar_com_destaque(driver, link_evt)
            time.sleep(1)
            
            print("   -> Clicando em Velocidade Violada...")
            link_final = wait.until(EC.visibility_of_element_located((By.ID, "item_relvelocidadeviolada")))
            clicar_com_destaque(driver, link_final)
            
            # Verifica se a URL mudou
            time.sleep(3)
            if "relatoriovelocidadeviolada" in driver.current_url:
                print("   [SUCESSO] Navegação pelo menu funcionou!")
                navegacao_sucesso = True
            else:
                print("   [AVISO] Menu clicado, mas a página não mudou. Ativando Teleporte...")
        
        except Exception as e:
            print(f"   [AVISO] Erro na navegação visual ({e}). Ativando Teleporte...")

        # Tentativa 2: Teleporte (Se o menu falhou)
        if not navegacao_sucesso:
            print(f">> [TELEPORTE] Indo direto para: {URL_RELATORIO}")
            driver.get(URL_RELATORIO)
            # Espera forçada para garantir carregamento
            time.sleep(5)

        # Confirmação final de que estamos na tela certa
        if "relatoriovelocidadeviolada" not in driver.current_url:
            raise Exception("Não foi possível acessar a tela do relatório. Verifique o login.")

        # --- 4. FILTROS ---
        print(">> 4. Filtros...")
        # Agora estamos garantidamente na tela certa.
        # Verifica se precisa abrir o filtro
        try:
            input_check = wait.until(EC.presence_of_element_located((By.ID, "data_val_ini")))
            if not input_check.is_displayed():
                print("   -> Abrindo painel de filtros...")
                btn_filtro = driver.find_element(By.ID, "btnFiltros")
                clicar_com_destaque(driver, btn_filtro)
                time.sleep(1)
            else:
                print("   -> Filtros já visíveis.")
        except:
            # Se der erro, tenta clicar no botão de filtro de qualquer jeito
            driver.execute_script("document.getElementById('btnFiltros').click();")

        # --- 5. DATAS ---
        print(f">> 5. Inserindo Datas ({DATA_DE} - {DATA_ATE})...")
        
        # Data DE
        input_ini = wait.until(EC.visibility_of_element_located((By.ID, "data_val_ini")))
        preencher_com_destaque(driver, input_ini, DATA_DE)
        
        # Data ATE
        input_fim = driver.find_element(By.ID, "data_val_fim")
        preencher_com_destaque(driver, input_fim, DATA_ATE)

        # --- 6. ATUALIZAR GRID ---
        print(">> 6. Sincronizando...")
        btn_sync = driver.find_element(By.ID, "btnAtualizaRelVelocidadeViolada")
        clicar_com_destaque(driver, btn_sync)
        
        print("   -> Aguardando 10s...")
        time.sleep(10)

        # --- NOVA ETAPA: Paginacao e Debug ---
        tratar_paginacao(driver)
        
        # --- 7. DOWNLOAD ---
        print(">> 7. Baixando CSV...")
        try:
            # Tenta clicar na imagem
            btn_csv = driver.find_element(By.XPATH, "//img[contains(@src, 'exportar-csv.png')]")
            destacar_visual(driver, btn_csv) # Destaca antes de clicar
            # Tenta clicar no elemento pai (link <a>) se a imagem não for clicável
            try:
                btn_csv.click()
            except:
                driver.execute_script("arguments[0].click();", btn_csv)
                
        except Exception as e:
            print("[ERRO] Botão CSV não encontrado.")
            driver.save_screenshot("erro_sem_csv_v11.png")
            raise e

        # --- 8. MOVER ARQUIVO ---
        print(">> 8. Verificando Download...")
        fim_wait = time.time() + 60
        sucesso = False
        
        while time.time() < fim_wait:
            arquivos = os.listdir(DIR_DOWNLOAD_PADRAO)
            csvs = [f for f in arquivos if f.endswith('.csv')]
            
            if csvs:
                full_paths = [os.path.join(DIR_DOWNLOAD_PADRAO, f) for f in csvs]
                recente = max(full_paths, key=os.path.getctime)
                
                if (time.time() - os.path.getctime(recente)) < 60:
                    if not os.path.exists(DIR_DESTINO):
                        os.makedirs(DIR_DESTINO)
                        
                    caminho_final = os.path.join(DIR_DESTINO, NOME_ARQUIVO_FINAL)
                    
                    try:
                        shutil.move(recente, caminho_final)
                        print("\n" + "="*50)
                        print(f"SUCESSO V11! Arquivo salvo em:\n{caminho_final}")
                        print("="*50)
                        sucesso = True
                        break
                    except:
                        time.sleep(1)
            time.sleep(1)
        
        if not sucesso:
            print("[FALHA] Download não detectado.")

    except Exception as e:
        print(f"\n[ERRO FATAL]: {e}")
        if driver: driver.save_screenshot("erro_v11.png")
        
    finally:
        if driver:
            print(">> Encerrando V11.")
            driver.quit()

if __name__ == "__main__":
    automacao_trafegus_v11()