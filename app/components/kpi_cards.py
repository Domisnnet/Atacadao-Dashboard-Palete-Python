import streamlit as st

# 📊 KPI — Cards de Indicadores
def render_kpi_cards(df_filtrado) -> None:
  """Renderiza os 3 KPIs principais do Dashboard."""
  col1, col2, col3 = st.columns(3)
  col1.metric( label="📦 Total Recebido", value=f"{df_filtrado['Qtd_Recebida'].sum()} un")
  col2.metric( label="✅ Total Devolvido", value=f"{df_filtrado['Qtd_Devolvida'].sum()} un")
  col3.metric( label="⚠ Saldo Retido no CD", value=f"{df_filtrado['Saldo_Retido'].sum()} un")
  st.divider()