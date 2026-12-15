import streamlit as st
import os
import sys
from datetime import datetime

# ⚙ CONFIG — Configurações do Projeto
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BASE_DIR)

from src.etl import processar_dados
from app.components.header import render_header
from app.components.sidebar import render_sidebar
from app.views import overview, suppliers, pallets, traceability, aging, finance, accuracy, audit

# 🖥 PAGE — Configuração da Página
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
render_header(data_atualizacao=datetime.now().strftime("%d/%m/%Y às %H:%M"),status="SISTEMA OPERACIONAL")

# 🧭 ROUTER — Roteamento das Páginas
from app.views import aging, finance, accuracy, audit
pagina = filtros["pagina"]
if pagina == "Visão Executiva": overview.render(df_filtrado)
elif pagina == "Fornecedores": suppliers.render(df_filtrado)
elif pagina == "PBR x CHEP": pallets.render(df_filtrado)
elif pagina == "Rastreabilidade": traceability.render(df_filtrado)
elif pagina == "Aging de Pendências": aging.render(df_filtrado)
elif pagina == "Financeiro": finance.render(df_filtrado)
elif pagina == "Acuracidade": accuracy.render(df_filtrado)
elif pagina == "Auditoria": audit.render(df_filtrado)
