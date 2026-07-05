import pandas as pd
import sqlalchemy
import urllib
from sqlalchemy import create_engine, text
import sys
import time
from datetime import datetime

# ========================================
# ⚙️ CONFIGURAÇÕES - EDITE AQUI
# ========================================
HORARIOS_EXECUCAO = [
    "22:49",  # 8 da manhã
    "22:41",  # 11h53
    "22:43",  # 22h19
    "22:45",  # 22h30
]

# MODO AGENDADOR
MODO_AGENDADOR = True  # Mude para False para modo interativo com menu

# --- CONFIGURAÇÕES DO BANCO DE DADOS ---
SHEET_ID = "1qggT9fIRpbCcf2duYz42X197_iY2TxKpOE6I4i6CsR4"
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv"

SERVER = r'NOTEBOOK\YOSHITAKE_SQL'
DATABASE = 'CABOFIX'
TABLE = 'tbAPontProd_Cabofix'

# SQL para criação da tabela conforme esquema fornecido
SQL_CREATE_TABLE = f"""
IF OBJECT_ID('{TABLE}', 'U') IS NOT NULL DROP TABLE {TABLE};

CREATE TABLE {TABLE} (
    [Carimbo_Data_Hora] DATETIME,
    [Data] DATE,
    [Maquina] NVARCHAR(100),
    [Artigo] NVARCHAR(255),
    [Turno] NVARCHAR(50),
    -- Colunas de Planejado (P00 a P23)
    [P00] FLOAT, [P01] FLOAT, [P02] FLOAT, [P03] FLOAT, [P04] FLOAT, [P05] FLOAT,
    [P06] FLOAT, [P07] FLOAT, [P08] FLOAT, [P09] FLOAT, [P10] FLOAT, [P11] FLOAT,
    [P12] FLOAT, [P13] FLOAT, [P14] FLOAT, [P15] FLOAT, [P16] FLOAT, [P17] FLOAT,
    [P18] FLOAT, [P19] FLOAT, [P20] FLOAT, [P21] FLOAT, [P22] FLOAT, [P23] FLOAT,
    -- Colunas de Realizado/Refugo (R00 a R23)
    [R00] FLOAT, [R01] FLOAT, [R02] FLOAT, [R03] FLOAT, [R04] FLOAT, [R05] FLOAT,
    [R06] FLOAT, [R07] FLOAT, [R08] FLOAT, [R09] FLOAT, [R10] FLOAT, [R11] FLOAT,
    [R12] FLOAT, [R13] FLOAT, [R14] FLOAT, [R15] FLOAT, [R16] FLOAT, [R17] FLOAT,
    [R18] FLOAT, [R19] FLOAT, [R20] FLOAT, [R21] FLOAT, [R22] FLOAT, [R23] FLOAT,
    -- Métricas e Informações Adicionais
    [Media_Peso_Peca] DECIMAL(18, 4),
    [Ciclo] INT,
    [Cavidade] INT,
    [Observacoes] NVARCHAR(MAX),
    [Responsavel_Apontamento] NVARCHAR(255)
);
"""

def carregar_dados():
    try:
        print("1. Extraindo dados da planilha Google...")
        # Forçamos encoding utf-8 para garantir leitura correta de acentos
        df = pd.read_csv(CSV_URL, encoding='utf-8')

        print("2. Tratando colunas e tipos de dados...")
        
        # Log das colunas originais para debug
        print(f"Colunas encontradas na planilha: {list(df.columns)}")

        # Mapeamento baseado nos headers observados na planilha
        mapping = {
            'carimbo': 'Carimbo_Data_Hora',
            'data': 'Data',
            'mquina': 'Maquina',
            'm\u00e1quina': 'Maquina',
            'artigo': 'Artigo',
            'turno': 'Turno',
            'm\u00e9dia': 'Media_Peso_Peca',
            'm\u00c9dia': 'Media_Peso_Peca',
            'm dia/peso pe a': 'Media_Peso_Peca',
            'ciclo': 'Ciclo',
            'cavidade': 'Cavidade',
            'observa': 'Observacoes',
            'respons': 'Responsavel_Apontamento'
        }
        
        # Renomeia as colunas de forma ultra robusta
        actual_mapping = {}
        for col in df.columns:
            col_lower = col.lower().strip()
            for key, target in mapping.items():
                if key in col_lower:
                    actual_mapping[col] = target
                    break
        
        df.rename(columns=actual_mapping, inplace=True)
        print(f"Colunas ap\u00f3s mapeamento: {list(df.columns)}")

        # Garante que as colunas essenciais existam (mesmo que vazias) para evitar KeyError
        essential_cols = ['Carimbo_Data_Hora', 'Data', 'Maquina', 'Artigo', 'Turno']
        for col in essential_cols:
            if col not in df.columns:
                print(f"w Aviso: Coluna '{col}' n\u00e3o encontrada e ser\u00e1 criada em branco.")
                df[col] = None

        # Garante que as colunas P00-P23 e R00-R23 sejam num\u00e9ricas (float)
        p_r_cols = [f'P{i:02d}' for i in range(24)] + [f'R{i:02d}' for i in range(24)]
        for col in p_r_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0.0)
            else:
                df[col] = 0.0

        # Tratamento de decimais (caso a planilha use v\u00edrgula)
        if 'Media_Peso_Peca' in df.columns:
            df['Media_Peso_Peca'] = df['Media_Peso_Peca'].astype(str).str.replace(',', '.').pipe(pd.to_numeric, errors='coerce').fillna(0.0)
        else:
            df['Media_Peso_Peca'] = 0.0

        # Tratamento de Datas
        if 'Carimbo_Data_Hora' in df.columns:
            df['Carimbo_Data_Hora'] = pd.to_datetime(df['Carimbo_Data_Hora'], dayfirst=True, errors='coerce')
        if 'Data' in df.columns:
            df['Data'] = pd.to_datetime(df['Data'], dayfirst=True, errors='coerce').dt.date

        # Truncamento de strings para evitar "String data, right truncation"
        field_limits = {
            'Maquina': 100,
            'Artigo': 255,
            'Turno': 50,
            'Observacoes': 4000,
            'Responsavel_Apontamento': 255
        }
        
        for col, limit in field_limits.items():
            if col in df.columns:
                df[col] = df[col].astype(str).str[:limit]
                # Converte "nan" e None para NULL (None)
                df[col] = df[col].replace('nan', None)
                df[col] = df[col].where(df[col] != 'None', None)

        # Conversão de Ciclo e Cavidade para INT
        if 'Ciclo' in df.columns:
            df['Ciclo'] = pd.to_numeric(df['Ciclo'], errors='coerce').fillna(0).astype('Int64')
        if 'Cavidade' in df.columns:
            df['Cavidade'] = pd.to_numeric(df['Cavidade'], errors='coerce').fillna(0).astype('Int64')

        print("3. Conectando ao SQL Server...")
        # String de conexão usando ODBC Driver 17 (mais estável e moderno)
        connection_string = (
            f"DRIVER={{ODBC Driver 17 for SQL Server}};"
            f"SERVER={SERVER};"
            f"DATABASE={DATABASE};"
            f"Trusted_Connection=yes;"
        )
        quoted_conn = urllib.parse.quote_plus(connection_string)
        engine = create_engine(f"mssql+pyodbc:///?odbc_connect={quoted_conn}", fast_executemany=True)

        print(f"4. Recriando a tabela {TABLE} no SQL Server...")
        with engine.begin() as conn:
            conn.execute(text(SQL_CREATE_TABLE))

        print(f"5. Fazendo o Insert dos dados...")
        # Reordena e seleciona apenas as colunas que batem com o esquema do SQL
        db_cols = [
            'Carimbo_Data_Hora', 'Data', 'Maquina', 'Artigo', 'Turno',
            'P00', 'P01', 'P02', 'P03', 'P04', 'P05', 'P06', 'P07', 'P08', 'P09', 'P10', 'P11',
            'P12', 'P13', 'P14', 'P15', 'P16', 'P17', 'P18', 'P19', 'P20', 'P21', 'P22', 'P23',
            'R00', 'R01', 'R02', 'R03', 'R04', 'R05', 'R06', 'R07', 'R08', 'R09', 'R10', 'R11',
            'R12', 'R13', 'R14', 'R15', 'R16', 'R17', 'R18', 'R19', 'R20', 'R21', 'R22', 'R23',
            'Media_Peso_Peca', 'Ciclo', 'Cavidade', 'Observacoes', 'Responsavel_Apontamento'
        ]
        
        # Filtra o dataframe final (apenas colunas que existem)
        cols_to_use = [col for col in db_cols if col in df.columns]
        df_final = df[cols_to_use].copy()
        
        # Insert via SQLAlchemy
        df_final.to_sql(TABLE, engine, if_exists='append', index=False)

        print(f"\n✅ Sucesso! {len(df_final)} registros integrados com sucesso na tabela {TABLE}.")

    except Exception as e:
        print(f"\n❌ Ocorreu um erro: {e}")


# ============================================
# FUNÇÕES DE AGENDAMENTO
# ============================================

def agendar_execucoes():
    """Agenda o script para executar nos horários definidos - RECARREGA DINAMICAMENTE"""
    global HORARIOS_EXECUCAO
    import os
    import re
    
    script_file = os.path.abspath(__file__)
    ultima_execucao = {}  # Guarda último minuto executado para cada horário
    
    print(f"\n{'='*60}")
    print("🚀 AGENDADOR COM MONITORAMENTO EM TEMPO REAL")
    print(f"{'='*60}")
    print(f"Data/Hora atual: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"Horários programados: {', '.join(HORARIOS_EXECUCAO)}")
    print("\n⏳ Aguardando próxima execução...")
    print("💡 Edite HORARIOS_EXECUCAO no script que atualiza automaticamente!\n")
    
    try:
        while True:
            agora = datetime.now()
            hora_atual = agora.strftime("%H:%M")
            timestamp_minuto = agora.strftime("%H:%M")  # Só até minuto para evitar múltiplas execuções
            
            # A cada 30 segundos, recarrega os horários do arquivo
            try:
                with open(script_file, 'r', encoding='utf-8') as f:
                    conteudo = f.read()
                    match = re.search(r'HORARIOS_EXECUCAO\s*=\s*\[(.*?)\]', conteudo, re.DOTALL)
                    if match:
                        # Remove comentários e espaços
                        horarios_str = '[' + match.group(1) + ']'
                        horarios_str = re.sub(r'#.*', '', horarios_str)  # Remove comentários
                        HORARIOS_EXECUCAO = eval(horarios_str)
            except:
                pass  # Continua com os horários anteriores se houver erro
            
            # Verifica se é hora de executar
            if hora_atual in HORARIOS_EXECUCAO:
                # Evita executar múltiplas vezes no mesmo minuto
                if timestamp_minuto not in ultima_execucao:
                    print(f"\n{'='*60}")
                    print(f"⏱️  HORA DE EXECUTAR: {hora_atual}")
                    print(f"{'='*60}")
                    carregar_dados()
                    ultima_execucao[timestamp_minuto] = True
                    print(f"{'='*60}\n")
            else:
                # Limpa registro de execução quando passa do minuto
                ultima_execucao.pop(hora_atual, None)
            
            time.sleep(10)  # Verifica a cada 10 segundos
            
    except KeyboardInterrupt:
        print("\n\n❌ Agendador interrompido pelo usuário")
        sys.exit(0)


def menu_principal():
    """Menu para escolher entre executar uma vez ou agendar"""
    import os
    
    # Se houver argumentos passados, usa modo não-interativo
    if len(sys.argv) > 1:
        if sys.argv[1] == "--scheduler":
            agendar_execucoes()
            return
        elif sys.argv[1] == "--once":
            carregar_dados()
            return
    
    # Modo interativo (com menu)
    print("\n" + "="*60)
    print("📅 ATUALIZADOR DE APONTAMENTOS CABOFIX")
    print("="*60)
    print("\nEscolha uma opção:")
    print("1. Executar agora (apenas uma vez)")
    print("2. Ativar agendador (automático nos horários configurados)")
    print("3. Sair")
    print("\nHorários configurados:", ", ".join(HORARIOS_EXECUCAO))
    
    try:
        opcao = input("\nOpção (padrão=1): ").strip() or "1"
    except EOFError:
        # Se não há entrada (rodando via agendador/batch), executa opção 1
        print("\n⚙️ Modo não-interativo. Executando...")
        carregar_dados()
        return
    except KeyboardInterrupt:
        print("\n❌ Operação cancelada")
        return
    
    if opcao == "1":
        print("\n")
        carregar_dados()
    elif opcao == "2":
        agendar_execucoes()
    elif opcao == "3":
        print("✅ Encerrando...")
    else:
        print("❌ Opção inválida!")

if __name__ == "__main__":
    if MODO_AGENDADOR:
        # Se MODO_AGENDADOR for True, inicia automático
        agendar_execucoes()
    else:
        # Caso contrário, mostra o menu
        menu_principal()
