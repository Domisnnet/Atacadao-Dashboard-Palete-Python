import streamlit as st
import plotly.express as px

# 🔄 PAGE — PBR x CHEP
def render(df_filtrado) -> None:
  """Renderiza a comparação PBR x CHEP."""
  col1, col2 = st.columns(2)
  
  with col1:
    with st.container(border=True):
      st.subheader("PBR x CHEP")
      df_tipo = (
        df_filtrado.groupby("Tipo_Palete")
        .agg(
          Recebido=("Qtd_Recebida", "sum"),
          Devolvido=("Qtd_Devolvida", "sum"),
          Retido=("Saldo_Retido", "sum")
        )
        .reset_index()
      )
      st.dataframe(df_tipo, width="stretch", hide_index=True)
      
  with col2:
    with st.container(border=True):
      st.subheader("Saldo Retido por Tipo")
      df_tipo = (df_filtrado.groupby("Tipo_Palete")["Saldo_Retido"].sum().reset_index())
      if not df_tipo.empty:
        fig = px.bar(df_tipo, x="Tipo_Palete", y="Saldo_Retido", color="Tipo_Palete")
        fig.update_layout(
          plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
          font=dict(color="#FAFAFA"), xaxis_title="", yaxis_title=""
        )
        st.plotly_chart(fig, width="stretch")
