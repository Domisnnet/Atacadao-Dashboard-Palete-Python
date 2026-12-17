import streamlit as st

from app.components.tables import render_tabela_rastreamento


def render(df_filtrado) -> None:
    """Apresenta a rastreabilidade das notas fiscais de entrada."""
    with st.container(border=True):
        render_tabela_rastreamento(df_filtrado)
