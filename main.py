# Importar bibliotecas
import streamlit as st
import pandas as pd
import yfinance as yf

# Função para carregar dados de qualquer ação


@st.cache_data
def carregar_dados(empresa):
    dados_acao = yf.Ticker(f"{empresa}.SA")
    cotacoes_acao = dados_acao.history(
        period="1d", start="2010-01-01", end="2025-02-07")
    return cotacoes_acao[["Close"]]


# Carregar dados das ações
dados_itau = carregar_dados("ITUB4")
dados_petrobras = carregar_dados("PETR4")

# Criar a interface
st.write("""
         # App Preço de Ações
         O gráfico abaixo representa a evolução do preço das ações do Itaú (ITUB4) e Petrobras (PETR4) ao longo dos anos.
         """)

# Criar gráficos
st.line_chart(dados_itau, use_container_width=True)
st.line_chart(dados_petrobras, use_container_width=True)

st.write("Desenvolvido por Rogério Hatsuo Yoshitake")
