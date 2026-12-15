import streamlit as st

# ◎ PAGE — Acuracidade
def render(df_filtrado) -> None:
  """Renderiza a Acuracidade de Devolução."""
  total_recebido = df_filtrado["Qtd_Recebida"].sum()
  total_devolvido = df_filtrado["Qtd_Devolvida"].sum()
  taxa = (total_devolvido / total_recebido * 100) if total_recebido > 0 else 0

  with st.container(border=True):
    st.subheader("Acuracidade")
    col1, col2, col3 = st.columns(3)
    col1.metric("✅ Taxa de Devolução", f"{taxa:.1f}%")
    col2.metric("📦 Total Recebido", f"{total_recebido} un")
    col3.metric("✅ Total Devolvido", f"{total_devolvido} un")

  with st.container(border=True):
    df_acur = (df_filtrado.groupby("Fornecedor")
      .agg(Recebido=("Qtd_Recebida", "sum"), Devolvido=("Qtd_Devolvida", "sum"))
      .reset_index()
    )
    df_acur["Taxa_Devolucao"] = (df_acur["Devolvido"] / df_acur["Recebido"] * 100).round(1)
    st.dataframe(df_acur, width="stretch", hide_index=True)
