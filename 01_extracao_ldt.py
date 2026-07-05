# === versão adaptada a partir da vS003 (base: 01_extracao_ldt.py) ===
# === em caso de dúvidas, entre em contato com (11) 94959-7214 (Rogério Hatsuo Yoshitake)
# Script focado na extração e tratamento da base LDT (Teste de Prontidão),
# sem necessidade de baixar/tratar base de colaboradores no fluxo principal.

from playwright.sync_api import sync_playwright
from pathlib import Path
import pandas as pd

# ==========================================================
# BLOCO ÚNICO DE CONFIGURAÇÃO
# ==========================================================

# Usuário que está executando o script (usuário do Windows):
##USER_WINDOWS = "thiffanny.priscilla"  # <<<< coloque aqui o usuário
# URL e credenciais da aplicação
SSMA_URL_LOGIN = "https://ssma.jsl.tech/#/auth/entrar"
SSMA_LOGIN = "ELIZEU.SANTOS"        # mantenha/ajuste conforme anexo
SSMA_PASSWORD = "GWMfqh$$69"        # mantenha/ajuste conforme anexo

# Período padrão do filtro (mantendo parâmetros do anexo)
DATA_INICIAL_PADRAO = "01/02/2026"
DATA_FINAL_PADRAO = "31/03/2026"

# Diretório de download / base de dados SSMA
# ATENÇÃO: Ajustado para o caminho solicitado (OneDrive - JSL SA\SSMA JSL CORPORATIVO...)
PASTA_DOWNLOAD_PADRAO = (
    r"G:\Meu Drive\01_Portfólio_Rogério_Hatsuo_Yoshitake"
    r"\03_Projetos\00_Projetos_Pessoais\Python_Projects"
)

# Nomes de arquivos
NOME_ARQUIVO_PADRAO = "01_base_ldt.csv"         # base LDT final
NOME_ARQUIVO_TRATADO = "01_base_ldt_tratado.csv"  # temporário para tratamento da LDT

# Base de colaboradores (mantida como parâmetro, mas não usada no fluxo principal)
NOME_BASE_COLABORADORES = "base_Colaboradores_LDT.csv"

# Configurações Playwright
HEADLESS_DEFAULT = False  # True = sem janela; False = mostra navegador
TIMEOUT_POS_FILTRAR_MS = 25000   # 30 segundos após clicar em "Filtrar"
PLAYWRIGHT_DEFAULT_TIMEOUT_MS = 25000
PLAYWRIGHT_NAVIGATION_TIMEOUT_MS = 25000
DOWNLOAD_TIMEOUT_MS = 50000     # 200 segundos para download (conforme solicitado)

# Configurações para tratamento do CSV
ENCODING_ARQUIVO = "latin1"
VALIDAR_TRATADO_COM_PANDAS = False  # True se quiser ver validação no console

# Prefixo de usuários de teste a serem removidos (apenas na base LDT)
PREFIXO_USUARIO_TESTE = "USUÁRIO DE TESTE -"

# Lista de nomes na coluna "Nome" que devem ser excluídos (apenas na base LDT)
NOMES_BLOQUEADOS = {
    "ELIZEU ALEXANDRE DOS SANTOS",
    "THIFFANNY PRISCILLA DANTAS",
    "PAULA CRISTINA DIAS",
}

# ==========================================================
# FIM DO BLOCO DE CONFIGURAÇÃO
# ==========================================================


# ------------------------ PLAYWRIGHT ------------------------ #
def selecionar_periodo_personalizado(page):
    """
    PASSO 7/8 - Abre o dropdown de 'Período de busca' e seleciona 'Personalizado'.
    Implementação robusta com diferentes tentativas de seletor.
    """
    print("PASSO 7/8 - Selecionando 'Período de busca = Personalizado'...")
    try:
        dropdown = page.locator("button.select-button").first
        dropdown.wait_for(state="visible")
        dropdown.click()

        # Tentativa 1: opção como role=option
        try:
            page.get_by_role("option", name="Personalizado").click()
        except Exception:
            # Tentativa 2: nb-option com texto 'Personalizado'
            try:
                page.locator("nb-option").filter(
                    has_text="Personalizado"
                ).first.click()
            except Exception:
                # Tentativa 3: texto visível 'Personalizado'
                page.get_by_text("Personalizado", exact=True).click()

        page.wait_for_timeout(300)
        dropdown_text = dropdown.inner_text().strip()
        print(f"  Texto atual do dropdown de período: '{dropdown_text}'")

    except Exception as e:
        raise RuntimeError(
            "Não foi possível selecionar 'Personalizado' no campo 'Período de busca'.\n"
            "Verifique se o botão continua com a classe 'select-button' e se a opção existe.\n"
            f"Erro original: {e}"
        )


def baixar_planilha_teste_prontidao(
    data_inicial: str = DATA_INICIAL_PADRAO,
    data_final: str = DATA_FINAL_PADRAO,
    pasta_download: str = PASTA_DOWNLOAD_PADRAO,
    nome_arquivo: str = NOME_ARQUIVO_PADRAO,
    headless: bool = HEADLESS_DEFAULT,
):
    """
    Automatiza o login no SSMA, navega até Teste de Prontidão > Avaliações,
    seleciona Período = Personalizado, aplica os filtros de data e baixa a planilha CSV.

    Mapeamento com os passos:
    - 1 a 3: Login
    - 4: Teste de Prontidão
    - 5: Avaliações
    - 6/7: Abrir filtros e escolher 'Personalizado'
    - 8/9: Datas inicial/final
    - 10: Filtrar (aguarda 30s)
    - 11/12/13: Baixar CSV (timeout 200s)
    """
    if not SSMA_LOGIN or not SSMA_PASSWORD:
        raise RuntimeError(
            "Credenciais SSMA_LOGIN/SSMA_PASSWORD não preenchidas no bloco de configuração."
        )

    pasta_path = Path(pasta_download)
    pasta_path.mkdir(parents=True, exist_ok=True)
    caminho_destino = pasta_path / nome_arquivo

    with sync_playwright() as p:
        print("Iniciando navegador Chromium...")
        browser = p.chromium.launch(
            headless=headless,
            args=["--disable-gpu", "--disable-dev-shm-usage", "--no-sandbox"],
        )

        context = browser.new_context(
            accept_downloads=True,
            ignore_https_errors=True,
        )
        page = context.new_page()
        page.set_default_timeout(PLAYWRIGHT_DEFAULT_TIMEOUT_MS)
        page.set_default_navigation_timeout(PLAYWRIGHT_NAVIGATION_TIMEOUT_MS)

        # PASSO 1 — Login
        print("PASSO 1 - Acessando página de login...")
        page.goto(SSMA_URL_LOGIN)

        print("PASSO 2 - Preenchendo usuário...")
        page.wait_for_selector("#input-email")
        page.fill("#input-email", SSMA_LOGIN)

        print("PASSO 3 - Preenchendo senha...")
        page.wait_for_selector("#input-password")
        page.fill("#input-password", SSMA_PASSWORD)

        print("PASSO 4 - Clicando no botão 'Entrar'...")
        try:
            page.get_by_role("button", name="Entrar").click()
        except Exception:
            page.get_by_text("Entrar", exact=False).click()
        page.wait_for_timeout(1000)

        # PASSO 5 — Teste de Prontidão
        print("PASSO 5 - Clicando em 'Teste de Prontidão'...")
        page.get_by_text("Teste de Prontidão", exact=True).click()
        page.wait_for_timeout(1000)

        # PASSO 6 — Avaliações
        print("PASSO 6 - Clicando em 'Avaliações'...")
        try:
            avaliacao_link = page.locator('a[ng-reflect-router-link="/avaliacoes"]')
            if avaliacao_link.count() > 0:
                avaliacao_link.first.click()
            else:
                page.get_by_text("Avaliações", exact=False).click()
        except Exception:
            page.get_by_text("Avaliações", exact=False).click()
        page.wait_for_timeout(1000)

        # PASSO 7 — Abrir filtros (equivalente ao ícone de expandir)
        print("PASSO 7 - Abrindo seção de filtros...")
        try:
            page.get_by_text("Filtros", exact=False).click()
        except Exception:
            print(
                "Aviso: não foi possível clicar em 'Filtros' pelo texto. "
                "Verifique seletor se necessário."
            )

        # PASSO 8 — Período = Personalizado
        selecionar_periodo_personalizado(page)

        # Verificar campos de data
        print("Verificando existência dos campos de data...")
        page.wait_for_selector("input#dataInicialDatePicker")
        page.wait_for_selector("input#dataFinalDatePicker")

        # PASSO 9 — Data inicial
        print(f"PASSO 9 - Preenchendo Data Inicial: {data_inicial}")
        page.fill("input#dataInicialDatePicker", data_inicial)
        page.keyboard.press("Escape")

        # PASSO 10 — Data final
        print(f"PASSO 10 - Preenchendo Data Final: {data_final}")
        page.fill("input#dataFinalDatePicker", data_final)
        page.keyboard.press("Escape")

        # PASSO 11 — Filtrar (aguardar 30 segundos)
        print("PASSO 11 - Clicando em 'Filtrar' e aguardando retorno...")
        page.click("button#btnFilter")
        page.wait_for_timeout(TIMEOUT_POS_FILTRAR_MS)  # 30 segundos

        # (Opcional) log da quantidade de linhas retornadas
        try:
            linhas = page.locator("tbody tr").count()
            print(f"Qtde de linhas retornadas na tabela após filtro: {linhas}")
        except Exception:
            print("Não foi possível contar as linhas da tabela (estrutura pode ter mudado).")

        # PASSO 12/13 — Download com múltiplas estratégias de fallback
        print("PASSO 12/13 - Baixando planilha CSV ('BAIXAR PLANILHA .CSV')...")
        import time as _time

        page.wait_for_selector(
            "button#btnRelatorio", state="visible", timeout=DOWNLOAD_TIMEOUT_MS
        )
        btn_relatorio = page.locator("button#btnRelatorio")
        print(
            "  Botão Relatório visível?", btn_relatorio.is_visible(),
            " habilitado?", btn_relatorio.is_enabled(),
        )

        download_ok = False

        # --- Estratégia 1: evento de download direto na página atual ---
        print("  [Estratégia 1] Aguardando evento de download na página atual...")
        try:
            with page.expect_download(timeout=DOWNLOAD_TIMEOUT_MS) as dl_info:
                btn_relatorio.click()
            dl = dl_info.value
            dl.save_as(str(caminho_destino))
            download_ok = True
            print("  [Estratégia 1] ✅ Download capturado na página atual.")
        except Exception as e1:
            print(f"  [Estratégia 1] ✗ Falhou: {e1}")

        # --- Estratégia 2: download abre em nova aba/popup ---
        if not download_ok:
            print("  [Estratégia 2] Verificando se o download abriu em nova aba...")
            try:
                pages_antes = len(context.pages)
                btn_relatorio.click()
                _time.sleep(3)
                pages_depois = context.pages
                if len(pages_depois) > pages_antes:
                    nova_pagina = pages_depois[-1]
                    nova_pagina.wait_for_load_state("networkidle", timeout=DOWNLOAD_TIMEOUT_MS)
                    # Tenta capturar download na nova aba
                    with nova_pagina.expect_download(timeout=DOWNLOAD_TIMEOUT_MS) as dl_info2:
                        pass
                    dl2 = dl_info2.value
                    dl2.save_as(str(caminho_destino))
                    download_ok = True
                    print("  [Estratégia 2] ✅ Download capturado em nova aba.")
                else:
                    print("  [Estratégia 2] ✗ Nenhuma nova aba detectada.")
            except Exception as e2:
                print(f"  [Estratégia 2] ✗ Falhou: {e2}")

        # --- Estratégia 3: interceptar URL do arquivo via resposta de rede ---
        if not download_ok:
            print("  [Estratégia 3] Interceptando URL de download via rede...")
            try:
                import requests as _requests

                download_url = None

                def _capturar_url(response):
                    nonlocal download_url
                    content_type = response.headers.get("content-type", "")
                    content_disp = response.headers.get("content-disposition", "")
                    if (
                        "text/csv" in content_type
                        or "octet-stream" in content_type
                        or "attachment" in content_disp
                        or response.url.endswith(".csv")
                    ):
                        download_url = response.url

                page.on("response", _capturar_url)
                btn_relatorio.click()
                page.wait_for_timeout(15000)  # aguarda 15s para capturar URL

                if download_url:
                    print(f"  [Estratégia 3] URL interceptada: {download_url}")
                    # Copia cookies do contexto para requests
                    cookies = {c["name"]: c["value"] for c in context.cookies()}
                    resp = _requests.get(download_url, cookies=cookies, timeout=120)
                    resp.raise_for_status()
                    caminho_destino.write_bytes(resp.content)
                    download_ok = True
                    print("  [Estratégia 3] ✅ Arquivo baixado via requests.")
                else:
                    print("  [Estratégia 3] ✗ Nenhuma URL de download detectada.")
            except Exception as e3:
                print(f"  [Estratégia 3] ✗ Falhou: {e3}")

        if not download_ok:
            browser.close()
            raise RuntimeError(
                "Todas as estratégias de download falharam.\n"
                "Verifique manualmente se o filtro retornou linhas e se o botão\n"
                "'btnRelatorio' ainda realiza o download do CSV."
            )

        print(f"✅ Download concluído. Arquivo salvo em: {caminho_destino}")
        browser.close()


# ------------------ TRATAMENTO DA BASE LDT BAIXADA ------------------ #
def tratar_quebras_linha(
    caminho_origem: Path = Path(PASTA_DOWNLOAD_PADRAO) / NOME_ARQUIVO_PADRAO,
    caminho_destino: Path = Path(PASTA_DOWNLOAD_PADRAO) / NOME_ARQUIVO_TRATADO,
    encoding: str = ENCODING_ARQUIVO,
):
    """
    PASSO 14 - Abre o arquivo gerado e corrige falhas (quebras de linha + filtros).

    Lê o CSV bruto (com possíveis quebras de linha dentro de alguns registros) e gera
    um novo CSV onde cada registro está em uma única linha.

    Adicionalmente:
    - Remove registros em que qualquer campo comece com 'USUÁRIO DE TESTE -'.
    - Remove registros em que a coluna 'Nome' seja um dos nomes em NOMES_BLOQUEADOS.
    """
    if not caminho_origem.exists():
        raise FileNotFoundError(f"Arquivo de origem não encontrado: {caminho_origem}")

    print(f"\n🔧 Lendo arquivo original LDT: {caminho_origem}")

    # Normalizar lista de nomes bloqueados para UPPER
    nomes_bloqueados_upper = {n.upper() for n in NOMES_BLOQUEADOS}

    with caminho_origem.open("r", encoding=encoding, errors="ignore") as fin, \
            caminho_destino.open("w", encoding=encoding, newline="") as fout:

        header = fin.readline()
        if not header:
            raise RuntimeError("Arquivo está vazio (sem cabeçalho).")

        header = header.rstrip("\n").rstrip("\r")
        fout.write(header + "\n")
        colunas = header.split(";")

        try:
            idx_nome = colunas.index("Nome")
        except ValueError:
            raise RuntimeError("Coluna 'Nome' não encontrada no cabeçalho do CSV.")

        expected_separators = header.count(";")
        print(f"Número esperado de ';' por linha: {expected_separators}")

        buffer = ""
        linhas_processadas = 0
        registros_gravados = 0
        registros_removidos_teste = 0
        registros_removidos_nomes = 0

        for raw in fin:
            linhas_processadas += 1
            line = raw.rstrip("\n").rstrip("\r")
            if not line:
                continue

            if not buffer:
                buffer = line
            else:
                buffer += " " + line

            # Quando atingir a quantidade esperada de separadores,
            # consideramos um registro completo
            if buffer.count(";") >= expected_separators:
                campos = buffer.split(";")

                # 1) Filtro de usuários de teste
                if any(c.strip().startswith(PREFIXO_USUARIO_TESTE) for c in campos):
                    registros_removidos_teste += 1
                    print(f"⚠ Linha removida (usuário de teste): {buffer[:80]}...")
                    buffer = ""
                    continue

                # 2) Filtro de nomes específicos na coluna 'Nome'
                if idx_nome < len(campos):
                    nome = campos[idx_nome].strip().upper()
                    if nome in nomes_bloqueados_upper:
                        registros_removidos_nomes += 1
                        print(f"⚠ Linha removida (Nome bloqueado): {nome}")
                        buffer = ""
                        continue

                # Se passou nos filtros, grava o registro
                fout.write(buffer + "\n")
                registros_gravados += 1
                buffer = ""

        # Se sobrar algo no buffer ao final
        if buffer:
            campos = buffer.split(";")
            remover = False

            if any(c.strip().startswith(PREFIXO_USUARIO_TESTE) for c in campos):
                registros_removidos_teste += 1
                remover = True
                print(f"⚠ Linha removida no final (usuário de teste): {buffer[:80]}...")

            if not remover and idx_nome < len(campos):
                nome = campos[idx_nome].strip().upper()
                if nome in nomes_bloqueados_upper:
                    registros_removidos_nomes += 1
                    remover = True
                    print(f"⚠ Linha removida no final (Nome bloqueado): {nome}")

            if not remover:
                print(
                    "Aviso: sobrou conteúdo no buffer ao final. "
                    "Gravando como último registro."
                )
                fout.write(buffer + "\n")
                registros_gravados += 1

        print(f"Linhas lidas (sem cabeçalho) LDT: {linhas_processadas}")
        print(f"Registros gravados no tratado LDT: {registros_gravados}")
        print(f"Registros removidos LDT (usuário de teste): {registros_removidos_teste}")
        print(f"Registros removidos LDT (nomes bloqueados): {registros_removidos_nomes}")
        print(f"Arquivo LDT tratado gerado em: {caminho_destino}")

    # Substituir o arquivo original pelo tratado
    caminho_origem.unlink()
    caminho_destino.rename(caminho_origem)
    print(f"✅ Arquivo LDT final sobrescrito como: {caminho_origem}")


# ------------------ (OPCIONAL) TRATAMENTO BASE COLABORADORES ------------------ #
def tratar_base_colaboradores(
    caminho_base: Path = Path(PASTA_DOWNLOAD_PADRAO) / NOME_BASE_COLABORADORES,
    encoding: str = ENCODING_ARQUIVO,
):
    """
    OPCIONAL - Não chamado no fluxo principal, conforme solicitado.
    Mantido apenas para reaproveitamento futuro.

    Trata base_Colaboradores_LDT.csv:
      1) Mantém somente registros com Status = 'Ativo'
      2) Remove CPFs duplicados na coluna 'CPF'
    """
    if not caminho_base.exists():
        raise FileNotFoundError(f"Arquivo de colaboradores não encontrado: {caminho_base}")

    print(f"\n👥 Tratando base de colaboradores: {caminho_base}")

    # Leitura robusta, tratando diferenças de versão do pandas
    try:
        df = pd.read_csv(
            caminho_base,
            sep=";",
            dtype=str,
            engine="python",
            encoding=encoding,
            on_bad_lines="skip",
        )
        print("Leitura da base de colaboradores concluída com 'on_bad_lines=\"skip\"'.")
    except TypeError:
        df = pd.read_csv(
            caminho_base,
            sep=";",
            dtype=str,
            engine="python",
            encoding=encoding,
            error_bad_lines=False,
            warn_bad_lines=True,
        )
        print(
            "Leitura da base de colaboradores concluída com "
            "'error_bad_lines=False' (pandas legado)."
        )
    except Exception as e:
        raise RuntimeError(f"Erro ao ler base_Colaboradores_LDT.csv: {e}")

    linhas_originais = len(df)
    print(
        "Linhas lidas na base de colaboradores "
        "(após ignorar linhas malformadas, se houver):",
        linhas_originais,
    )

    # Garantir colunas esperadas
    colunas_atuais = set(df.columns)
    if "Status" not in colunas_atuais:
        raise RuntimeError("Coluna 'Status' não encontrada na base de colaboradores.")
    if "CPF" not in colunas_atuais:
        raise RuntimeError("Coluna 'CPF' não encontrada na base de colaboradores.")

    # 1) Filtrar somente Status = 'Ativo'
    df["Status"] = df["Status"].fillna("").astype(str).str.strip()
    mask_ativo = df["Status"].str.upper() == "ATIVO"
    df_ativos = df[mask_ativo].copy()
    removidos_status = linhas_originais - len(df_ativos)
    print(f"Registros removidos por Status em branco ou Inativo: {removidos_status}")

    # 2) Remover CPFs duplicados
    df_ativos["CPF"] = df_ativos["CPF"].fillna("").astype(str).str.strip()
    antes_dup = len(df_ativos)
    df_final = df_ativos.drop_duplicates(subset=["CPF"], keep="first")
    removidos_duplicados = antes_dup - len(df_final)
    print(f"Registros removidos por CPF duplicado: {removidos_duplicados}")
    print(f"Total final de linhas na base de colaboradores: {len(df_final)}")

    # Salvar sobrescrevendo o arquivo original
    df_final.to_csv(
        caminho_base,
        sep=";",
        index=False,
        encoding=encoding,
    )
    print(f"✅ Base de colaboradores tratada e sobrescrita em: {caminho_base}")


# ------------------ VALIDAÇÃO OPCIONAL (BASE LDT) ------------------ #
def validar_arquivo_tratado(
    caminho_tratado: Path = Path(PASTA_DOWNLOAD_PADRAO) / NOME_ARQUIVO_PADRAO
):
    """
    Valida o arquivo LDT tratado com pandas (opcional).
    Imprime quantidade de linhas, colunas e amostra das 5 primeiras linhas.
    """
    print(f"\n📊 Validando arquivo LDT tratado com pandas: {caminho_tratado}")
    df = pd.read_csv(
        caminho_tratado,
        sep=";",
        dtype=str,
        engine="python",
        encoding=ENCODING_ARQUIVO,
    )
    print(f"Total de linhas (exceto cabeçalho): {len(df)}")
    print(f"Total de colunas: {len(df.columns)}")
    print("Colunas:")
    for i, col in enumerate(df.columns, start=1):
        print(f" {i:02d} - {col}")

    print("\nAmostra das 5 primeiras linhas:")
    with pd.option_context("display.max_columns", None, "display.width", 200):
        print(df.head(5))


# ----------------------------- MAIN ----------------------------- #
if __name__ == "__main__":
    # 1) Extração da base LDT (Teste de Prontidão)
    baixar_planilha_teste_prontidao(
        data_inicial=DATA_INICIAL_PADRAO,
        data_final=DATA_FINAL_PADRAO,
        pasta_download=PASTA_DOWNLOAD_PADRAO,
        nome_arquivo=NOME_ARQUIVO_PADRAO,
        headless=HEADLESS_DEFAULT,
    )

    # 2) Tratamento da base LDT (quebras de linha + filtros de teste/nome)
    tratar_quebras_linha()

    # 3) NÃO tratar base de colaboradores neste fluxo (conforme solicitado)
    # tratar_base_colaboradores()

    # 4) (Opcional) Validação da base LDT com pandas
    if VALIDAR_TRATADO_COM_PANDAS:
        validar_arquivo_tratado()

    print("\n🎉 PROCESSO FINALIZADO –")
    print(
        " - 01_base_ldt.csv pronta, tratada (sem 'USUÁRIO DE TESTE -' e sem nomes bloqueados);"
    )
    print(
        " - Base de colaboradores NÃO foi tratada/baixada neste fluxo (função opcional apenas)."
    )