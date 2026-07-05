import streamlit as st
import pandas as pd
import yfinance as yf
import altair as alt
from datetime import datetime


@st.cache_data
def carregar_dados(empresa, start_date, end_date, interval="1d"):
    dados_acao = yf.Ticker(empresa)
    cotacoes_acao = dados_acao.history(
        period="1d", start=start_date, end=end_date, interval=interval)
    return cotacoes_acao.reset_index()


st.set_page_config(layout="wide")

data_final = datetime.today().strftime('%Y-%m-%d')
data_inicial = "1994-07-01"  # Começo dos dados para o dólar

# Carregar dados para a cotação do dólar
dados_diarios = carregar_dados("USDBRL=X", data_inicial, data_final)

# Verificar se o DataFrame está vazio
if dados_diarios.empty:
    st.error("Não foi possível carregar os dados do dólar.")
else:
    # Calcular a média móvel de 30 dias
    dados_diarios['Média Móvel 30D'] = dados_diarios['Close'].rolling(
        window=30).mean()

    # Filtrar os anos
    anos = sorted(dados_diarios['Date'].dt.year.unique())
    anos_selecionados = st.multiselect("Selecione os anos", anos)

    # Filtrar os dados com base nos anos selecionados
    if anos_selecionados:
        dados_diarios = dados_diarios[dados_diarios['Date'].dt.year.isin(
            anos_selecionados)]

    # Definir os gráficos
    col1, col2 = st.columns([2, 1])

    with col1:
        # Gráfico de Linha para o preço do dólar
        chart_dolar = alt.Chart(dados_diarios).mark_line(color="#00FF00").encode(
            x='Date:T',
            y='Close:Q',
            tooltip=["Date:T", "Close:Q"]
        ).properties(width=1090, height=500).add_selection(
            alt.selection_single(empty='all')
        ).encode(
            color=alt.value("green"),  # Linha verde
        )

        # Gráfico para a Média Móvel
        chart_media_movel = alt.Chart(dados_diarios).mark_line(color="blue", size=3).encode(
            x='Date:T',
            y='Média Móvel 30D:Q',
            tooltip=["Date:T", "Média Móvel 30D:Q"]
        ).properties(width=1090, height=500).add_selection(
            alt.selection_single(empty='all')
        ).encode(
            color=alt.value("blue"),  # Linha azul
        )

        st.altair_chart(chart_dolar + chart_media_movel)

    with col2:
        # Tabela com os últimos 10 fechamentos
        st.write("### Últimos 10 Fechamentos")
        ultimos_10_dias = dados_diarios[['Date', 'Close']].tail(10)
        ultimos_10_dias['Date'] = pd.to_datetime(ultimos_10_dias['Date'])
        ultimos_10_dias = ultimos_10_dias.sort_values(
            by='Date', ascending=False)

        ultimos_10_dias['%'] = ((ultimos_10_dias['Close'] - ultimos_10_dias['Close'].shift(1)) /
                                ultimos_10_dias['Close'].shift(1)) * 100
        ultimos_10_dias['%'].fillna(0, inplace=True)

        ultimos_10_dias['Var.'] = ultimos_10_dias['%'].apply(
            lambda x: "▲" if x > 0 else ("▼" if x < 0 else ""))

        # Adicionar tendência na tabela com base na média móvel de 30 dias
        tendencia = "Estabilidade"
        if ultimos_10_dias['Close'].iloc[0] > dados_diarios['Média Móvel 30D'].iloc[-1]:
            tendencia = "Alta"
        elif ultimos_10_dias['Close'].iloc[0] < dados_diarios['Média Móvel 30D'].iloc[-1]:
            tendencia = "Queda"

        # Adicionar a coluna de tendência
        ultimos_10_dias['Tendência'] = tendencia
        ultimos_10_dias['Date'] = ultimos_10_dias['Date'].dt.strftime(
            '%d/%m/%Y')

        ultimos_10_dias = ultimos_10_dias.reset_index(drop=True)

        # Exibir a tabela com as variações e a tendência
        st.dataframe(
            ultimos_10_dias[['Date', 'Close', 'Var.', '%', 'Tendência']], height=400)

        # Exibir Insights com base na média móvel de 30 dias
        dolar_hoje = dados_diarios['Close'].iloc[-1]
        if dolar_hoje > dados_diarios['Média Móvel 30D'].iloc[-1]:
            st.markdown(
                f"<h3 style='color: green;'>Insight: Tendência de Alta</h3>", unsafe_allow_html=True)
            st.write(
                "O preço do dólar está acima da média móvel de 30 dias, indicando uma possível tendência de alta.")
        elif dolar_hoje < dados_diarios['Média Móvel 30D'].iloc[-1]:
            st.markdown(
                f"<h3 style='color: red;'>Insight: Tendência de Queda</h3>", unsafe_allow_html=True)
            st.write(
                "O preço do dólar está abaixo da média móvel de 30 dias, indicando uma possível tendência de queda.")
        else:
            st.markdown(
                f"<h3 style='color: orange;'>Insight: Estabilidade</h3>", unsafe_allow_html=True)
            st.write(
                "O preço do dólar está próximo da média móvel de 30 dias, sugerindo um período de estabilidade.")

    st.write("Desenvolvido por Rogério Hatsuo Yoshitake (Y)")
