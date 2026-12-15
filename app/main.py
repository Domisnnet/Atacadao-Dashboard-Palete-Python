import streamlit as st
import pandas as pd
import plotly.express as px
import sys
import os
from datetime import datetime

# ⚙️ CONFIG — Configurações do Projeto
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BASE_DIR)

from src.etl import processar_dados
from app.components.header import render_header
from app.components.sidebar import render_sidebar

# 🖥️ PAGE — Configuração da Página
st.set_page_config(page_title="Pallet Intelligence - Atacadão", page_icon="📦", layout="wide")

# 🎨 STYLES — Carregamento do CSS
caminho_css = os.path.join(BASE_DIR, "assets", "styles", "dashboard.css")
with open(caminho_css, "r", encoding="utf-8") as arquivo: css = arquivo.read()
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

# 📂 DATA — Carregamento dos Dados
caminho_csv = os.path.join(BASE_DIR, "data", "raw", "dados_palete.csv")
df = processar_dados(caminho_csv)

# 🧭 SIDEBAR — Barra Lateral e Filtros
filtros = render_sidebar(
  fornecedores=sorted(df["Fornecedor"].dropna().unique().tolist()),
  tipos_palete=sorted(df["Tipo_Palete"].dropna().unique().tolist())
)

df_filtrado = df[
  (df["Tipo_Palete"].isin(filtros["tipos_palete"])) & (df["Fornecedor"].isin(filtros["fornecedores"]))
]

# 🏢 HEADER — Cabeçalho Executivo
render_header(
  data_atualizacao=datetime.now().strftime("%d/%m/%Y às %H:%M"), status="SISTEMA OPERACIONAL"
)

# 📊 KPI — Indicadores Gerais
col1, col2, col3 = st.columns(3)
col1.metric(label="📦 Total Recebido", value=f"{df_filtrado['Qtd_Recebida'].sum()} un")
col2.metric(label="✅ Total Devolvido", value=f"{df_filtrado['Qtd_Devolvida'].sum()} un")
col3.metric(label="⚠️ Saldo Retido no CD", value=f"{df_filtrado['Saldo_Retido'].sum()} un")
st.divider()

# 📈 CHART — Saldo Retido por Fornecedor
st.subheader("Saldo Retido por Fornecedor")

cores_marcas = {
  "Ambev": "#F2B705",
  "Coca-Cola": "#E41E26",
  "Nestle": "#005B9F",
  "Unilever": "#1F3A93"
}

df_pizza = (df_filtrado.groupby("Fornecedor")["Saldo_Retido"] .sum() .reset_index())
df_pizza = df_pizza[df_pizza["Saldo_Retido"] > 0]
if not df_pizza.empty:
  fig_pizza = px.pie(
    df_pizza,
    values="Saldo_Retido",
    names="Fornecedor",
    hole=0.5,
    color="Fornecedor",
    color_discrete_map=cores_marcas
  )

  fig_pizza.update_traces(
    textposition="inside",
    textinfo="label+value",
    texttemplate="%{label}<br><b>%{value} un</b>",
    marker=dict(line=dict(color="#0E1117", width=2))
  )

  fig_pizza.update_layout(
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#FAFAFA", size=14),
    showlegend=False,
    margin=dict(t=30, b=30, l=30, r=30)
  )

  col_pizza1, col_pizza2, col_pizza3 = st.columns([1, 2, 1])
  with col_pizza2: st.plotly_chart(fig_pizza, use_container_width=True)
else: st.warning("Nenhum dado disponível para os filtros selecionados.")

st.divider()

# 📋 TABLE — Status de Rastreamento
st.subheader("Status de Rastreamento")
def colorir_status(valor):
  status = str(valor)
  if "Pendente" in status: return "color: #E41E26; font-weight: bold;"
  elif "Parcial" in status: return "color: #F2B705; font-weight: bold;"
  elif "Devolvido" in status: return "color: #00C853; font-weight: bold;"
  return ""

# 📑 DATAFRAME — Preparação da Tabela
df_exibicao = df_filtrado[
  [ "NF_Entrada", "Fornecedor", "Tipo_Palete", "Saldo_Retido", "Status_Devolucao" ]
].copy()
df_exibicao["NF_Entrada"] =(df_exibicao["NF_Entrada"] .astype(str) .str.replace(r"\.0$", "", regex=True))
df_exibicao["Status_Devolucao"] =(
  df_exibicao["Status_Devolucao"] .astype(str) .str.replace(r"\.0", "", regex=True)
)
df_exibicao["Saldo_Retido"] = (df_exibicao["Saldo_Retido"].astype(str) + " un")
styled_df = df_exibicao.style.map(colorir_status, subset=["Status_Devolucao"])

# 🖥️ RENDER — Exibição da Tabela
st.dataframe(
  styled_df,
  use_container_width=True,
  hide_index=True,
  column_config={
    "NF_Entrada": st.column_config.TextColumn("NF Entrada:", width="small"),
    "Fornecedor": st.column_config.TextColumn("Fornecedor:", width="medium"),
    "Tipo_Palete": st.column_config.TextColumn("Tipo de Palete:", width="small"),
    "Saldo_Retido": st.column_config.TextColumn("Saldo Retido:", width="small"),
    "Status_Devolucao": st.column_config.TextColumn("Status da Devolução:", width="medium")
  }
)
