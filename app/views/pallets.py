import streamlit as st
import plotly.express as px

# 🔄 PAGE — PBR x CHEP
def render(df_filtrado) -> None:
  """Renderiza a comparação PBR x CHEP"""
  st.subheader("PBR x CHEP")
  df_tipo = (
    df_filtrado.groupby("Tipo_Palete")
    .agg(
      Recebido=("Qtd_Recebida", "sum"),Devolvido=("Qtd_Devolvida", "sum"),Retido=("Saldo_Retido", "sum")
    )
    .reset_index()
  )
  col1, col2 = st.columns(2)
  with col1: st.dataframe(df_tipo, width="stretch", hide_index=True)
  with col2:
    fig = px.bar(
      df_tipo, x="Tipo_Palete", y="Retido", title="Saldo Retido por Tipo", color="Tipo_Palete"
    )
    fig.update_layout(
      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#FAFAFA")
    )
    st.plotly_chart(fig, width="stretch")
