import streamlit as st
import pandas as pd
import yfinance as yf
from datetime import datetime


@st.cache_data
def carregar_dados(empresa, start_date, end_date, interval="1d"):
    dados_acao = yf.Ticker(f"{empresa}.SA")
    cotacoes_acao = dados_acao.history(
        period="1d", start=start_date, end=end_date, interval=interval)
    return cotacoes_acao.reset_index()


st.set_page_config(layout="wide")

data_final = datetime.today().strftime('%Y-%m-%d')
data_inicial = "2010-01-01"

dados_horarios = carregar_dados("LAVV3", data_final, data_final, interval="1h")

# Verificar se a coluna "Datetime" existe e renomeá-la para "Date" se necessário
if 'Datetime' in dados_horarios.columns:
    dados_horarios['Hora'] = pd.to_datetime(
        dados_horarios['Datetime']).dt.strftime('%H:%M')

# Exibir a tabela com os valores de abertura e fechamento por hora
st.write("### Últimos Fechamentos por Hora")

if not dados_horarios.empty:
    # Exibir hora de abertura e fechamento
    dados_horarios['Abertura'] = dados_horarios['Open']
    dados_horarios['Fechamento'] = dados_horarios['Close']

    # Filtrar do primeiro até o último horário
    primeiro_horario = dados_horarios.iloc[0]
    ultimo_horario = dados_horarios.iloc[-1]

    dados_filtrados = dados_horarios[
        (dados_horarios['Hora'] >= primeiro_horario['Hora']) &
        (dados_horarios['Hora'] <= ultimo_horario['Hora'])
    ]

    st.dataframe(
        dados_filtrados[['Hora', 'Abertura', 'Fechamento']], height=400)
else:
    st.write("Sem dados disponíveis para o dia atual.")
