from datetime import datetime
from pathlib import Path
import sys

import pandas as pd
import streamlit as st

# ⚙️ CONFIG — Caminhos absolutos e inicialização do projeto
BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app.components.filters import render_operational_filters
from app.components.header import render_header
from app.components.sidebar import render_sidebar
from app.views import accuracy, aging, audit, finance, overview, pallets, suppliers, traceability
from src.etl import processar_dados

# 🖥️ PAGE — Configuração global da aplicação
st.set_page_config(
    page_title="Pallet Intelligence | Atacadão",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _carregar_css(caminho_css: Path) -> None:
    """Carrega a folha de estilos principal da aplicação."""
    if not caminho_css.is_file():
        raise FileNotFoundError(f"Arquivo CSS não encontrado: {caminho_css}")
    css = caminho_css.read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def _filtrar_dataframe(df, filtros: dict):
    """Aplica os filtros escolhidos na área operacional."""
    mascara = df["Fornecedor"].isin(filtros["fornecedores"])
    mascara &= df["Tipo_Palete"].isin(filtros["tipos_palete"])
    return df.loc[mascara].copy()


# 🎨 STYLES — Carregamento da identidade visual
try:
    _carregar_css(BASE_DIR / "assets" / "styles" / "dashboard.css")
except OSError as erro:
    st.error(f"Não foi possível carregar o estilo do dashboard: {erro}")
    st.stop()

# 📂 DATA — Extração e transformação da base CSV
CAMINHO_CSV = BASE_DIR / "data" / "raw" / "dados_palete.csv"
try:
    df = processar_dados(CAMINHO_CSV)
except (OSError, ValueError, pd.errors.ParserError) as erro:
    st.error(f"Falha ao carregar os dados operacionais: {erro}")
    st.stop()

# 🧭 SIDEBAR — Navegação institucional
menu = render_sidebar()

# 🏢 HEADER — Data real de modificação do arquivo de dados
atualizacao = datetime.fromtimestamp(CAMINHO_CSV.stat().st_mtime).strftime("%d/%m/%Y às %H:%M")
render_header(data_atualizacao=atualizacao, status="SISTEMA OPERACIONAL")

# 🎛️ FILTERS — Seleções operacionais fora da navegação lateral
filtros = render_operational_filters(df)
df_filtrado = _filtrar_dataframe(df, filtros)

# 🧭 ROUTER — Encaminhamento para a página selecionada
pagina = menu["pagina"]
paginas = {
    "Visão Executiva": overview.render,
    "Fornecedores": suppliers.render,
    "PBR x CHEP": pallets.render,
    "Rastreabilidade": traceability.render,
    "Aging de Pendências": aging.render,
    "Financeiro": finance.render,
    "Acuracidade": accuracy.render,
    "Auditoria": audit.render,
}

if df_filtrado.empty:
    st.info("Nenhum registro corresponde aos filtros selecionados. Ajuste os filtros para visualizar os indicadores.")
else:
    paginas[pagina](df_filtrado)
