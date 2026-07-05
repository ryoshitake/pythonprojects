# Importar bibliotecas
import streamlit as st
import yfinance as yf
import altair as alt
from datetime import datetime

# Função para carregar dados de qualquer ação
@st.cache_data
def carregar_dados(ticker, start_date, end_date):
    acao = yf.Ticker(f"{ticker}.SA")
    dados = acao.history(start=start_date, end=end_date)
    dados = dados[["Close"]].rename(columns={"Close": ticker}).reset_index()
    return dados

# Configurar a página
st.set_page_config(layout="wide")

# Datas
data_inicial = "2010-01-01"
data_final = datetime.today().strftime("%Y-%m-%d")

# Carregar dados
dados_jsl = carregar_dados("JSLG3", data_inicial, data_final)
dados_petr = carregar_dados("PETR4", data_inicial, data_final)

# Médias móveis
dados_jsl["Média Móvel 30D"] = dados_jsl["JSLG3"].rolling(30).mean()
dados_petr["Média Móvel 30D"] = dados_petr["PETR4"].rolling(30).mean()

# Filtro de anos
anos = sorted(dados_jsl["Date"].dt.year.unique())

st.write("""
# App Preço de Ações  
Evolução do preço das ações com média móvel de 30 dias.
""")

anos_selecionados = st.multiselect("Selecione os anos", anos)

if anos_selecionados:
    dados_jsl = dados_jsl[dados_jsl["Date"].dt.year.isin(anos_selecionados)]
    dados_petr = dados_petr[dados_petr["Date"].dt.year.isin(anos_selecionados)]

# Layout
col1, col2, _ = st.columns([5, 5, 1])

# Gráfico JSL
with col1:
    st.write("### JSL (JSLG3)")
    st.altair_chart(
        alt.Chart(dados_jsl).mark_line(color="#00FF00").encode(
            x="Date:T",
            y="JSLG3:Q"
        ) +
        alt.Chart(dados_jsl).mark_line(color="blue", size=3).encode(
            x="Date:T",
            y="Média Móvel 30D:Q"
        ),
        use_container_width=True
    )

# Gráfico Petrobras
with col2:
    st.write("### Petrobras (PETR4)")
    st.altair_chart(
        alt.Chart(dados_petr).mark_line(color="#00FF00").encode(
            x="Date:T",
            y="PETR4:Q"
        ) +
        alt.Chart(dados_petr).mark_line(color="blue", size=3).encode(
            x="Date:T",
            y="Média Móvel 30D:Q"
        ),
        use_container_width=True
    )

st.write("Desenvolvido por Rogério Hatsuo Yoshitake (Y)")
