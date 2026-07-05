import os
import io
import re
from datetime import datetime, timedelta
from time import sleep
from PIL import Image
from playwright.sync_api import sync_playwright

# ==========================================================
# BLOCO DE MANUTENÇÃO (CONFIGURAÇÕES DO USUÁRIO)
# ==========================================================
CONFIG = {
    "CREDENCIAIS": {
        "USUARIO": "rhyoshitake",
        "SENHA": "r30169743",
        "URL_LOGIN": "https://admin.axyma.com.br/login"
    },
    "PERIODO": {
        "DATA_INICIO": datetime(2025, 1, 1),
        "DATA_FIM": datetime(2025, 1, 1)
    },
    "FILTROS": {
        "UNIDADES": ["INTRALOGÍTICA"],  # Ex: ["UNIDADE SP", "UNIDADE RJ"]
    },
    "DIRETORIO": {
        "RAIZ": "G:\Meu Drive\01_Portfólio_Rogério_Hatsuo_Yoshitake\03_Projetos\00_Projetos_Pessoais\Python_Projects\PDF_Axyma"
    },
    "BROWSER": {
        "HEADLESS": False,  # True para rodar escondido, False para ver o navegador
        "WIDTH": 1366,
        "HEIGHT": 768
    }
}
# ==========================================================

def limpar_nome_arquivo(texto):
    if not texto: return "N_A"
    texto = re.sub(r'[<>:"/\\|?*]', '', texto.replace("\n", " ").replace("\r", ""))
    return texto.strip().replace(" ", "_").upper()

def garantir_limpeza_total(page):
    try:
        marcados = page.locator("tbody input[type='checkbox']:checked").all()
        for check in marcados:
            check.uncheck(force=True)
            sleep(0.1)
        return True
    except: return False

def aplicar_filtros_unidade(page):
    unidades = CONFIG["FILTROS"]["UNIDADES"]
    if not unidades or unidades == [""]: return
    
    print("   > Aplicando filtros de Unidade...")
    input_unidade = page.locator(".MuiFormControl-root").filter(has_text="Selecione uma ou mais unidades").locator("input").first
    
    if not input_unidade.is_visible():
        try: page.locator("text=Filtros").first.click(); sleep(2)
        except: pass

    for termo in unidades:
        if not termo: continue
        input_unidade.click(force=True)
        input_unidade.type(termo, delay=30)
        sleep(2.0)
        opcoes = page.locator("li[role='option']").all()
        for op in opcoes:
            if op.inner_text().strip().upper() == termo.upper():
                op.click()
                sleep(1.0)
                break
    page.keyboard.press("Escape")

def selecionar_data_no_calendario(page, indice_campo, data_alvo):
    meses_pt = {1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril", 5: "Maio", 6: "Junho", 
                7: "Julho", 8: "Agosto", 9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro"}
    dia_target = str(int(data_alvo.strftime("%d")))
    target_mes_ano = f"{meses_pt[data_alvo.month]} {data_alvo.year}"
    
    botoes = page.locator('button[aria-label*="Choose date"]').all()
    if len(botoes) <= indice_campo: return
    botoes[indice_campo].click()
    
    popup = page.locator('div[role="dialog"]')
    popup.wait_for(state="visible", timeout=5000)
    
    for _ in range(24):
        if popup.get_by_text(target_mes_ano).is_visible(): break
        btn_prev = popup.locator('button[aria-label="Previous month"]')
        if btn_prev.is_visible(): btn_prev.click(); sleep(0.1)
        else: break

    btn_dia = popup.get_by_role("gridcell", name=dia_target, exact=True).first
    btn_dia.click() if btn_dia.is_visible() else popup.locator(f'button:text-is("{dia_target}")').first.click()
    sleep(0.5)

def run():
    # Extração de variáveis do bloco de configuração
    conf_cred = CONFIG["CREDENCIAIS"]
    conf_periodo = CONFIG["PERIODO"]
    conf_dir = CONFIG["DIRETORIO"]
    
    data_atual = conf_periodo["DATA_INICIO"]
    data_fim = conf_periodo["DATA_FIM"]
    contador = 1

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=CONFIG["BROWSER"]["HEADLESS"])
        context = browser.new_context(viewport={"width": CONFIG["BROWSER"]["WIDTH"], "height": CONFIG["BROWSER"]["HEIGHT"]})
        page = context.new_page()

        print(f">>> Acessando {conf_cred['URL_LOGIN']}")
        page.goto(conf_cred["URL_LOGIN"])
        page.fill('input[type="text"]', conf_cred["USUARIO"])
        page.fill('input[type="password"]', conf_cred["SENHA"])
        page.get_by_text("ENTRAR").click()
        page.wait_for_load_state("networkidle")

        page.click('text="Historico de Execuções"')
        page.wait_for_load_state("networkidle")

        while data_atual <= data_fim:
            str_data = data_atual.strftime("%d/%m/%Y")
            mes_pasta = f"{data_atual.month:02d}_{['Janeiro','Fevereiro','Março','Abril','Maio','Junho','Julho','Agosto','Setembro','Outubro','Novembro','Dezembro'][data_atual.month-1]}"
            caminho_final = os.path.join(conf_dir["RAIZ"], str(data_atual.year), mes_pasta, data_atual.strftime("%d"))
            os.makedirs(caminho_final, exist_ok=True)

            print(f"\n>>> Processando Data: {str_data}")
            try:
                selecionar_data_no_calendario(page, 1, data_atual) # Fim
                selecionar_data_no_calendario(page, 0, data_atual) # Início
                aplicar_filtros_unidade(page)
                
                page.locator('button:has-text("FILTRAR")').first.click()
                page.wait_for_load_state("networkidle")
                sleep(3)
            except Exception as e:
                print(f"Erro no filtro: {e}"); data_atual += timedelta(days=1); continue

            # Loop de Paginação
            while True:
                rows = page.locator("tbody tr input[type='checkbox']").all()
                if not rows: break

                for i in range(len(rows)):
                    garantir_limpeza_total(page)
                    row_atual = page.locator("tbody tr").nth(i)
                    checkbox = row_atual.locator("input[type='checkbox']")
                    
                    try:
                        row_atual.evaluate("el => el.scrollIntoView({block: 'center'})")
                        celulas = row_atual.locator("td").all()
                        nome_form = limpar_nome_arquivo(celulas[4].inner_text())
                        nome_cliente = limpar_nome_arquivo(celulas[7].inner_text())
                        nome_unidade = limpar_nome_arquivo(celulas[10].inner_text()) if len(celulas) > 10 else "NA"
                        nome_arquivo = f"{contador:04d}_{nome_form}_{data_atual.strftime('%Y%m%d')}_{nome_cliente}_{nome_unidade}.pdf"[:200] + ".pdf"
                        
                        checkbox.click(force=True)
                        page.locator('button:has-text("Abrir formulários")').click(force=True)
                        
                        container = page.locator("div.modal-card-body")
                        container.wait_for(state="visible", timeout=5000)
                        
                        # Ajuste de escala para PDF
                        altura = container.evaluate("el => el.scrollHeight")
                        page.set_viewport_size({"width": 1200, "height": int(altura) + 150})
                        
                        img_bytes = container.screenshot()
                        Image.open(io.BytesIO(img_bytes)).convert("RGB").save(os.path.join(caminho_final, nome_arquivo), "PDF")
                        print(f"   [v] Salvo: {nome_arquivo}")

                    except Exception as e: print(f"   [x] Erro no item {contador}: {e}")
                    finally:
                        page.set_viewport_size({"width": CONFIG["BROWSER"]["WIDTH"], "height": CONFIG["BROWSER"]["HEIGHT"]})
                        page.keyboard.press("Escape")
                        contador += 1

                btn_prox = page.locator('#pagination-next:not([disabled])')
                if btn_prox.is_visible():
                    btn_prox.click(force=True); sleep(3)
                else: break
            
            data_atual += timedelta(days=1)

        browser.close()
        print(">>> Execução Finalizada com Sucesso.")

if __name__ == "__main__":
    run()