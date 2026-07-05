import time
import os
import glob
import shutil
import traceback
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager

# ==============================================================================
# --- CONFIGURAÇÃO GERAL DO SCRIPT ---
# ==============================================================================

# 1. Credenciais e Acesso
URL_LOGIN = "https://admin.axyma.com.br/login"
USUARIO = "rhyoshitake"
SENHA_ATUAL = "r30169743" 

# 2. Caminhos e Diretórios
DIRETORIO_DOWNLOAD = r"G:\Meu Drive\01_Portfólio_Rogério_Hatsuo_Yoshitake\03_Projetos\00_Projetos_Pessoais\Python_Projects\PDF_Axyma"

# 3. Filtros de Pesquisa
DATA_INICIO_FILTRO = "01/12/2025"
DATA_FIM_FILTRO = "31/12/2025"
NOME_FORMULARIO_BUSCA = "CULTURA DE SEGURANÇA ZERO ACIDENTES - CAMINHADA DE SEGURANÇA"  # Texto para buscar no dropdown

# 4. Configurações de Tempo e Espera
TIMEOUT_ELEMENTOS = 20        # Tempo máximo esperando um elemento aparecer
TEMPO_ESPERA_POS_MENU = 10    # Tempo de espera após clicar no menu (solicitado pelo usuário)
TEMPO_ESPERA_DOWNLOAD = 10     # Tempo esperando o download/impressão

# ==============================================================================

# Garante que o diretório de download existe
if not os.path.exists(DIRETORIO_DOWNLOAD):
    os.makedirs(DIRETORIO_DOWNLOAD)

def configurar_driver():
    print("Inicializando Driver do Chrome...")
    options = webdriver.ChromeOptions()
    
    settings = {
        "recentDestinations": [{
            "id": "Save as PDF",
            "origin": "local",
            "account": "",
        }],
        "selectedDestinationId": "Save as PDF",
        "version": 2,
        "isHeaderFooterEnabled": False,
        "isLandscapeEnabled": True 
    }
    
    prefs = {
        'savefile.default_directory': DIRETORIO_DOWNLOAD,
        'download.default_directory': DIRETORIO_DOWNLOAD,
        'download.prompt_for_download': False,
        'download.directory_upgrade': True,
        'safebrowsing.enabled': True
    }
    
    # Kiosk printing permite imprimir silenciosamente se "Save as PDF" for o padrão
    options.add_argument('--kiosk-printing') 
    options.add_experimental_option('prefs', prefs)
    
    # Maximizar para garantir que os elementos estejam visíveis
    options.add_argument("--start-maximized")

    print("Iniciando Navegador (Modo Rápido/Nativo)...")
    # service = Service(ChromeDriverManager().install()) # Comentado para agilizar inicio
    # O Selenium moderno já gerencia o driver nativamente sem precisar baixar toda vez
    driver = webdriver.Chrome(options=options)
    print("Navegador iniciado.")
    return driver

def obter_pdf_mais_recente(diretorio_download):
    """Aguarda um novo PDF aparecer no diretório e retorna seu caminho."""
    padrao_busca = os.path.join(diretorio_download, "*.pdf")
    timeout = 20
    tempo_inicio = time.time()
    
    while time.time() - tempo_inicio < timeout:
        arquivos = glob.glob(padrao_busca)
        if not arquivos:
            time.sleep(1)
            continue
            
        arquivo_recente = max(arquivos, key=os.path.getctime)
        
        if ".crdownload" in arquivo_recente:
            time.sleep(1)
            continue
            
        return arquivo_recente
    return None

def definir_data_macro(driver, rotulo, data_valor):
    """
    ESTILO MACRO DE EXCEL: Clica no rótulo e usa TAB para ir para o campo, 
    depois digita como um usuário cego.
    """
    print(f"MACRO: Definindo '{rotulo}' para '{data_valor}'...")
    try:
        # 1. Encontrar e Clicar no Rótulo para garantir foco na região
        xpath_label = f"//label[contains(text(), '{rotulo}')] | //span[contains(text(), '{rotulo}')]"
        elemento_rotulo = driver.find_element(By.XPATH, xpath_label)
        
        driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", elemento_rotulo)
        time.sleep(0.5)
        elemento_rotulo.click()
        time.sleep(0.2)
        
        # 2. Navegar via Teclado (TAB) para cair no input
        actions = webdriver.ActionChains(driver)
        actions.send_keys(Keys.TAB) 
        time.sleep(0.2)
        
        # 3. Limpar (Ctrl+A -> Del) e Digitar
        actions.send_keys(Keys.CONTROL + "a")
        actions.send_keys(Keys.DELETE)
        actions.pause(0.2)
        
        # Digita números direto (vence máscaras de /)
        apenas_numeros = "".join([c for c in data_valor if c.isdigit()])
        for char in apenas_numeros:
            actions.send_keys(char)
            actions.pause(0.1) # Digitação lenta
            
        actions.perform()
        print(f"MACRO: Digitação de '{apenas_numeros}' concluída.")
        time.sleep(1)
        
    except Exception as e:
        print(f"MACRO FALHOU para {rotulo}: {e}")

def main():
    print("Script iniciado.")
    driver = configurar_driver()
    wait = WebDriverWait(driver, TIMEOUT_ELEMENTOS)
    
    try:
        # 1. Login
        print("Navegando para login...")
        driver.get(URL_LOGIN)
        time.sleep(3)
        
        print("Inserindo credenciais...")
        try:
            campo_usuario = driver.find_element(By.NAME, "username") 
            campo_senha = driver.find_element(By.NAME, "password") 
        except:
            inputs = driver.find_elements(By.TAG_NAME, "input")
            campo_usuario = inputs[0]
            campo_senha = inputs[1]

        campo_usuario.clear()
        campo_usuario.send_keys(USUARIO)
        campo_senha.clear()
        campo_senha.send_keys(SENHA_ATUAL)
        
        try:
            btn_login = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        except:
            btn_login = driver.find_element(By.XPATH, "//button[contains(text(), 'Entrar') or contains(text(), 'Login')]")
            
        btn_login.click()
        
        # 2. Menu "Histórico de Execuções"
        print("Aguardando painel/menu...")
        time.sleep(5) 
        
        try:
            menu_item = None
            try:
                menu_item = driver.find_element(By.XPATH, "//a[@href='/relatorios']")
            except:
                menu_item = driver.find_element(By.XPATH, "//font[contains(text(), 'Histórico de Execuções')]")
            
            driver.execute_script("arguments[0].click();", menu_item)
            print("Clicou em 'Histórico de Execuções'.")
            
        except Exception as e:
            print(f"Falha ao clicar no menu: {e}")
            raise e
        
        # 3. Aguarde TEMPO_ESPERA_POS_MENU
        print(f"Aguardando {TEMPO_ESPERA_POS_MENU} segundos...")
        time.sleep(TEMPO_ESPERA_POS_MENU)
        
        # 4. Filtro - Datas (ESTILO MACRO)
        print("Configurando filtros de data (Modo Macro)...")
        definir_data_macro(driver, "Período de", DATA_INICIO_FILTRO)
        time.sleep(1)
        definir_data_macro(driver, "Até", DATA_FIM_FILTRO)

        # 4.5 Expandir "Filtros"
        try:
            cabecalho_filtros = driver.find_element(By.XPATH, "//div[contains(text(), 'Filtros')] | //span[contains(text(), 'Filtros')]")
            driver.execute_script("arguments[0].click();", cabecalho_filtros)
            time.sleep(2)
        except:
            pass 

        # 5. Selecionar Formulário
        print(f"Selecionando formulário: {NOME_FORMULARIO_BUSCA}...")
        try:
             # Tenta achar o input/div do formulário e clicar com JS para garantir
             area_input_form = driver.find_element(By.XPATH, "//*[contains(text(), 'formulários')]/following::div[1] | //*[contains(text(), 'formulários')]/following::input[1]")
             driver.execute_script("arguments[0].click();", area_input_form)
             time.sleep(1)
             
             actions = webdriver.ActionChains(driver)
             actions.send_keys(NOME_FORMULARIO_BUSCA)
             actions.perform()
             time.sleep(2)
             
             termo_parcial = "ZERO ACIDENTES"
             opcao = driver.find_element(By.XPATH, f"//li[contains(., '{termo_parcial}')] | //div[contains(., '{termo_parcial}')]")
             driver.execute_script("arguments[0].click();", opcao)
             
             try:
                driver.find_element(By.TAG_NAME, "body").click()
             except: pass
        except Exception as e:
            print(f"Erro na seleção do formulário: {e}.")

        # --- MODO ASSISTIDO: PAUSA OBRIGATÓRIA PARA CORREÇÃO ---
        print("\n" + "="*60)
        print("PAUSA PARA CHECAGEM")
        print("SE AS DATAS ESTIVEREM ERRADAS, CORRIJA NA MÃO AGORA.")
        print("SE O FORMULÁRIO ESTIVER ERRADO, CORRIJA AGORA.")
        print("Pressione ENTER ABAIXO para o robô continuar...")
        input(">>> [TECLE ENTER AQUI] <<<")
        print("="*60 + "\n")
        # ----------------------------------------------

        # 6. Filtrar
        try:
            btn_filtrar = driver.find_element(By.XPATH, "//button[contains(text(), 'FILTRAR') or contains(text(), 'Filtrar')]")
            driver.execute_script("arguments[0].click();", btn_filtrar)
            print("Clicou em 'FILTRAR'.")
        except Exception as e:
            print(f"Erro ao clicar em filtrar: {e}")
            raise e
        
        time.sleep(5) 
        
        # 7. Loop de Resultados
        print("Iniciando processamento...")
        
        while True:
            try:
                wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "table tbody tr")))
                linhas = driver.find_elements(By.CSS_SELECTOR, "table tbody tr")
            except:
                print("Nenhuma linha encontrada.")
                linhas = []

            print(f"Linhas nesta página: {len(linhas)}")
            
            janela_original = driver.current_window_handle
            
            for i in range(len(linhas)):
                try:
                    linhas = driver.find_elements(By.CSS_SELECTOR, "table tbody tr")
                    if i >= len(linhas): break
                    linha = linhas[i]
                    
                    # Rola até a linha
                    driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", linha)
                    time.sleep(0.5)

                    print(f"Processando linha {i+1}...")

                    # Checkbox
                    try:
                        btn_check = linha.find_element(By.CSS_SELECTOR, "input[type='checkbox']")
                        if not btn_check.is_selected():
                            driver.execute_script("arguments[0].click();", btn_check)
                            time.sleep(0.5) # Espera botão "Abrir" ativar
                    except Exception as e:
                        print(f"Erro no check: {e}")

                    # Botão Abrir - Tenta VÁRIOS seletores
                    try:
                        # Opção 1: Texto Exato
                        xpath_btns = [
                            "//button[contains(text(), 'Abrir Formulários')]",
                            "//button[contains(text(), 'Abrir')]",
                            "//*[@title='Abrir Formulários']",
                            "//span[contains(text(), 'Abrir')]/.."
                        ]
                        
                        btn_abrir = None
                        for xp in xpath_btns:
                            try:
                                btn_abrir = driver.find_element(By.XPATH, xp)
                                if btn_abrir.is_displayed() and btn_abrir.is_enabled():
                                    break
                            except: continue
                        
                        if btn_abrir:
                            driver.execute_script("arguments[0].click();", btn_abrir)
                        else:
                            print(f"Botão 'Abrir' NÃO ENCONTRADO para linha {i+1}. Verifique se ele aparece ao marcar o check.")
                            # Tira print para debug
                            driver.save_screenshot(os.path.join(DIRETORIO_DOWNLOAD, f"erro_botao_linha_{i+1}.png"))
                            continue
                            
                    except Exception as e:
                        print(f"Erro ao tentar clicar em Abrir: {e}")
                        continue
                    
                    # Imprimir
                    try:
                        btn_menu_imprimir = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'IMPRIMIR E GERAR PDF')]")))
                        driver.execute_script("arguments[0].click();", btn_menu_imprimir)
                        
                        btn_final_imprimir = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Imprimir')][not(contains(text(), 'PDF'))]")))
                        driver.execute_script("arguments[0].click();", btn_final_imprimir)
                        
                        print(f"Aguardando download ({TEMPO_ESPERA_DOWNLOAD}s)...")
                        time.sleep(TEMPO_ESPERA_DOWNLOAD) 
                        
                        pdf_recente = obter_pdf_mais_recente(DIRETORIO_DOWNLOAD)
                        if pdf_recente:
                            novo_caminho = os.path.join(DIRETORIO_DOWNLOAD, nome_limpo)
                            if os.path.exists(novo_caminho):
                                os.remove(novo_caminho)
                            shutil.move(pdf_recente, novo_caminho)
                            print(f"Salvo: {nome_limpo}")
                        else:
                            print("Nenhum PDF encontrado.")
                            
                    except Exception as e:
                        print(f"Erro ao imprimir: {e}")

                    if len(driver.window_handles) > 1:
                        driver.close()
                        driver.switch_to.window(janela_original)
                    
                    time.sleep(1)

                except Exception as e:
                    print(f"Erro na linha {i}: {e}")
                    if len(driver.window_handles) > 1:
                        driver.close()
                        driver.switch_to.window(janela_original)
                    continue

            print("Página finalizada. Verificando próxima página...")
            try:
                botoes = driver.find_elements(By.TAG_NAME, "button")
                btn_proxima = None
                
                for btn in botoes:
                    label = btn.get_attribute("aria-label") or ""
                    titulo = btn.get_attribute("title") or ""
                    texto = btn.text or ""
                    
                    if "next" in label.lower() or "próxima" in label.lower() or ">" in texto:
                        btn_proxima = btn
                        break
                
                if btn_proxima:
                    if not btn_proxima.is_enabled() or "disabled" in btn_proxima.get_attribute("class"):
                        print("Fim da paginação.")
                        break
                    
                    print("Avançando página...")
                    driver.execute_script("arguments[0].click();", btn_proxima)
                    time.sleep(5)
                else:
                    print("Botão próxima página não encontrado.")
                    break
                    
            except Exception as e:
                print(f"Erro paginação: {e}")
                break
            
    except Exception as e:
        print(f"Erro Crítico: {e}")
        traceback.print_exc()
        input("Pressione Enter para fechar...")

    input("Finalizado. Enter para sair.")

if __name__ == "__main__":
    main()
