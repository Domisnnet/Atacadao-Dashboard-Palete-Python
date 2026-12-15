import streamlit as st

# 🏢 PAGE — Fornecedores
def render(df_filtrado) -> None:
  """Renderiza a página de Fornecedores"""
  with st.container(border=True):
    st.subheader("Fornecedores")
    df_resumo = (df_filtrado.groupby("Fornecedor")
      .agg(
        Recebido=("Qtd_Recebida", "sum"),
        Devolvido=("Qtd_Devolvida", "sum"),
        Retido=("Saldo_Retido", "sum")
      )
      .reset_index() .sort_values("Retido", ascending=False)
    )
    st.dataframe(df_resumo, width="stretch", hide_index=True)
