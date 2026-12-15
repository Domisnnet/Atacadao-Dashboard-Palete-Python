import streamlit as st
import plotly.express as px

# ⏳ PAGE — Aging de Pendências
def render(df_filtrado) -> None:
  """Renderiza o Aging só do que ainda está retido."""
  df_pendente = df_filtrado[df_filtrado["Saldo_Retido"] > 0].copy()
  if df_pendente.empty: st.success("Nenhuma pendência. Tudo devolvido.")
  return

  with st.container(border=True):
    st.subheader("Aging de Pendências")
    col1, col2, col3 = st.columns(3)
    col1.metric("📦 Paletes Retidos", f"{df_pendente['Saldo_Retido'].sum()} un")
    col2.metric("⏳ Maior Aging", f"{df_pendente['Dias_Retido'].max()} dias")
    col3.metric("⚠ Críticos (30+ dias)", f"{df_pendente[df_pendente['Dias_Retido'] > 30]['Saldo_Retido'].sum()} un")

  with st.container(border=True):
    df_aging = (
      df_pendente.groupby("Faixa_Aging")["Saldo_Retido"] .sum() .reset_index()
    )
    fig = px.bar(
      df_aging, x="Faixa_Aging", y="Saldo_Retido",
      category_orders={"Faixa_Aging": ["0-7 dias", "8-15 dias", "16-30 dias", "30+ dias"]}
    )
    fig.update_layout(
      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
      font=dict(color="#FAFAFA"), xaxis_title="", yaxis_title=""
    )
    st.plotly_chart(fig, width="stretch")

  with st.container(border=True):
    st.dataframe(
      df_pendente[
        [
          "NF_Entrada", "Fornecedor", "Tipo_Palete", "Saldo_Retido", 
          "Dias_Retido", "Faixa_Aging", "Status_Devolucao"
        ]
      ].sort_values("Dias_Retido", ascending=False),
      width="stretch", hide_index=True
    )
