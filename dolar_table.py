import streamlit as st
import yfinance as yf
import pandas as pd

# Baixar dados do dólar (USD/BRL) desde 1994
st.title("Histórico do Dólar (USD/BRL)")

st.write("Tabela com a abertura e fechamento do dólar desde 01/01/1994 até hoje.")

dolar = yf.download("USDBRL=X", start="1994-01-01")

df = dolar[["Open", "Close"]]
df = df.rename(columns={"Open": "Abertura", "Close": "Fechamento"})

# Resetar o índice para transformar a data em coluna
df.reset_index(inplace=True)
df.rename(columns={"Date": "Data"}, inplace=True)

# Ajustar formato da data
df["Data"] = df["Data"].dt.strftime("%d/%m/%Y")

# Ordenar do mais recente para o mais antigo
df = df.sort_values(by="Data", ascending=False)

st.table(df)