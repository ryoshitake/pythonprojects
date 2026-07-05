import streamlit as st
import pandas as pd
import yfinance as yf


import altair as alt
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

dados_diarios = carregar_dados("LAVV3", data_inicial, data_final)
dados_horarios = carregar_dados("LAVV3", data_final, data_final, interval="1h")

# Verificar se a coluna "Datetime" existe e renomeá-la para "Date" se necessário
if 'Datetime' in dados_diarios.columns:
    dados_diarios['Date'] = pd.to_datetime(dados_diarios['Datetime']).dt.date

if 'Datetime' in dados_horarios.columns:
    dados_horarios['Hora'] = pd.to_datetime(
        dados_horarios['Datetime']).dt.strftime('%H:%M')

# Garantir que o DataFrame não está vazio antes de acessar os anos
anos = sorted(dados_diarios['Date'].dt.year.unique()
              ) if not dados_diarios.empty else []

dados_diarios['Média Móvel 30D'] = dados_diarios['Close'].rolling(
    window=30).mean()

st.write(""" 
         # App Preço de Ações 
         Abaixo, o gráfico mostra a evolução do preço da ação da Lavvi (LAVV3), 
         com a linha da média móvel de 30 dias. 
         """)

anos_selecionados = st.multiselect("Selecione os anos", anos, default=[])

if anos_selecionados:
    dados_diarios = dados_diarios[dados_diarios['Date'].dt.year.isin(
        anos_selecionados)]

ultimo_valor = dados_diarios.iloc[-1]['Close'] if not dados_diarios.empty else 'N/A'
data_ultima_operacao = dados_diarios.iloc[-1]['Date'].strftime(
    '%d/%m/%Y') if not dados_diarios.empty else 'N/A'

col1, col2 = st.columns([2, 1])

with col1:
    # Gráfico de Linha para Preço e Média Móvel
    chart_lavvi = alt.Chart(dados_diarios).mark_line(color="#00FF00").encode(
        x='Date:T',
        y='Close:Q',
        tooltip=["Date:T", "Close:Q"]
    ).properties(width=1090, height=500).add_selection(
        alt.selection_single(empty='all')
    ).encode(
        color=alt.value("green"),  # Linha verde
    )

    chart_lavvi_media = alt.Chart(dados_diarios).mark_line(color="blue", size=3).encode(
        x='Date:T',
        y='Média Móvel 30D:Q',
        tooltip=["Date:T", "Média Móvel 30D:Q"]
    ).properties(width=1090, height=500).add_selection(
        alt.selection_single(empty='all')
    ).encode(
        color=alt.value("blue"),  # Linha azul
    )

    st.altair_chart(chart_lavvi + chart_lavvi_media)

    # Exibir última operação e preço de fechamento
    st.markdown(f"""
        <div style="text-align: center; font-size: 18px; margin-top: 20px;">
            <strong>Última Operação:</strong> {data_ultima_operacao}<br>
            <strong>Último Fechamento:</strong> R$ {ultimo_valor:.2f}
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.write("### Últimos 10 Fechamentos")
    if not dados_diarios.empty:
        # Selecionar os últimos 10 fechamentos diários
        ultimos_10_dias = dados_diarios[['Date', 'Close']].tail(10)
        ultimos_10_dias['Date'] = pd.to_datetime(ultimos_10_dias['Date'])

        # Ordenar pela data (do mais recente para o mais antigo)
        ultimos_10_dias = ultimos_10_dias.sort_values(
            by='Date', ascending=False)

        # Calcular a variação percentual manualmente
        ultimos_10_dias['%'] = ((ultimos_10_dias['Close'] - ultimos_10_dias['Close'].shift(1)) /
                                ultimos_10_dias['Close'].shift(1)) * 100

        # Substituir NaN por 0 ou outro valor desejado
        ultimos_10_dias['%'].fillna(0, inplace=True)

        # Adicionar ícones para % positiva e negativa
        ultimos_10_dias['Var.'] = ultimos_10_dias['%'].apply(
            lambda x: "▲" if x > 0 else ("▼" if x < 0 else ""))

        # Formatar a data para o formato desejado
        ultimos_10_dias['Date'] = ultimos_10_dias['Date'].dt.strftime(
            '%d/%m/%Y')

        # Resetar o índice para garantir que nenhuma coluna indesejada seja exibida
        ultimos_10_dias = ultimos_10_dias.reset_index(drop=True)

        # Exibir a tabela com as variações, sem a coluna extra
        st.dataframe(
            ultimos_10_dias[['Date', 'Close', 'Var.', '%']], height=400)
    else:
        st.write("Sem dados disponíveis para o dia atual.")

st.write("Desenvolvido por Rogério Hatsuo Yoshitake (Y)")
