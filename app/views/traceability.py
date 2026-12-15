from app.components.tables import render_tabela_rastreamento
import streamlit as st

# ⌕ PAGE — Rastreabilidade
def render(df_filtrado) -> None:
  """Renderiza a Página de Rastreabilidade"""
  with st.container(border=True): render_tabela_rastreamento(df_filtrado)
