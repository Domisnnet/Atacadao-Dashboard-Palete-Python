from datetime import datetime
from pathlib import Path
import sys
import pandas as pd
import streamlit as st
BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path: sys.path.insert(0, str(BASE_DIR))
from app.components.header import render_header
from app.components.sidebar import render_sidebar
from app.views import accuracy, aging, audit, finance, overview, pallets, suppliers, traceability
from src.etl import processar_dados
CAMINHO_CSS = BASE_DIR / "assets" / "styles" / "dashboard.css"
CAMINHO_CSV = BASE_DIR / "data" / "raw" / "dados_palete.csv"

PAGINAS = {
  "Visão Executiva": overview.render,
  "Fornecedores": suppliers.render,
  "PBR x CHEP": pallets.render,
  "Rastreabilidade": traceability.render,
  "Aging de Pendências": aging.render,
  "Financeiro": finance.render,
  "Acuracidade": accuracy.render,
  "Auditoria": audit.render
}

def _carregar_css(caminho_css: Path) -> None:
  """Carrega a folha de estilos principal da aplicação."""
  if not caminho_css.is_file():
    raise FileNotFoundError(f"Arquivo CSS não encontrado: {caminho_css}")
  css = caminho_css.read_text(encoding="utf-8")
  st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

def _filtrar_dataframe(df: pd.DataFrame, filtros: dict) -> pd.DataFrame:
  """Aplica os filtros escolhidos na área operacional."""
  fornecedores = filtros.get("fornecedores") or sorted(df["Fornecedor"].dropna().unique())
  tipos_palete = filtros.get("tipos_palete") or sorted(df["Tipo_Palete"].dropna().unique())
  mascara = df["Fornecedor"].isin(fornecedores)
  mascara &= df["Tipo_Palete"].isin(tipos_palete)
  return df.loc[mascara].copy()

def main() -> None:
  """Orquestra a aplicação: estilos, dados, sidebar, header e página."""
  # 🖥 PAGE — Configuração global da aplicação
  st.set_page_config(
    page_title="Pallet Intelligence | Atacadão",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
  )

  # 🎨 STYLES — Carregamento da identidade visual
  try:
    _carregar_css(CAMINHO_CSS)
  except OSError as erro:
    st.error(f"Não foi possível carregar o estilo do dashboard: {erro}")
    st.stop()

  # 📂 DATA — Extração e transformação da base CSV
  try:
    df = processar_dados(CAMINHO_CSV)
  except (OSError, ValueError, pd.errors.ParserError) as erro:
    st.error(f"Falha ao carregar os dados operacionais: {erro}")
    st.stop()

  # 🧭 SIDEBAR — Navegação institucional
  menu = render_sidebar()

  # 🏢 HEADER — Cabeçalho da página
  atualizacao = datetime.fromtimestamp(
    CAMINHO_CSV.stat().st_mtime
  ).strftime("%d/%m/%Y %H:%M")
  filtros = render_header(df, data_atualizacao=atualizacao)
  df_filtrado = _filtrar_dataframe(df, filtros)

  # 🧭 ROUTER — Encaminhamento para a página selecionada
  pagina = menu.get("pagina", "Visão Executiva")
  renderizar = PAGINAS.get(pagina, overview.render)

  if df_filtrado.empty:
    st.info(
      "Nenhum registro corresponde aos filtros selecionados. "
      "Ajuste os filtros para ver os indicadores."
    )
    return

  renderizar(df_filtrado)

if __name__ == "__main__":
  main()
