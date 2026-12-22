import streamlit as st
import pandas as pd

def render(df: pd.DataFrame):
  if df.empty:
    st.warning("Nenhum dado encontrado com os filtros atuais.")
    return
  st.markdown("### 🔍 Rastreabilidade de Notas Fiscais")
  st.caption("Acompanhamento completo de NFs de entrada, devoluções e saldo")
  tabela = df.copy()
  tabela["Saldo"] = tabela["Qtd_Recebida"] - tabela["Qtd_Devolvida"]
  tabela["Status"] = tabela.apply(
    lambda x: "✅ Devolvido" if x["Saldo"] == 0
      else ("🟡 Parcial" if x["Qtd_Devolvida"] > 0 else "⚠️ Pendente"), axis=1
  )

  # Filtros rápidos
  col1, col2, col3 = st.columns(3)
  with col1:
    status_filter = st.multiselect(
      "Status", options=["✅ Devolvido", "🟡 Parcial", "⚠️ Pendente"],
      default=["✅ Devolvido", "🟡 Parcial", "⚠️ Pendente"]
    )
  with col2:
    fornecedor_filter = st.multiselect(
      "Fornecedor", options=sorted(tabela["Fornecedor"].unique()),
      default=sorted(tabela["Fornecedor"].unique())
    )
  with col3:
    tipo_filter = st.multiselect(
      "Tipo de Palete", options=sorted(tabela["Tipo_Palete"].unique()),
      default=sorted(tabela["Tipo_Palete"].unique())
    )
  filtrado = tabela[
    (tabela["Status"].isin(status_filter)) &
    (tabela["Fornecedor"].isin(fornecedor_filter)) & (tabela["Tipo_Palete"].isin(tipo_filter))
  ]
  st.markdown(f"**{len(filtrado)}** registros encontrados")
  st.dataframe(
    filtrado[[
      "NF_Entrada", "Fornecedor", "Data_Entrada", "NF_Devolucao_Ref",
      "Tipo_Palete", "Qtd_Recebida", "Qtd_Devolvida", "Saldo", "Status"
    ]].rename(columns={
      "NF_Entrada": "NF Entrada",
      "Data_Entrada": "Data Entrada",
      "NF_Devolucao_Ref": "NFs Devolução",
      "Tipo_Palete": "Tipo",
      "Qtd_Recebida": "Recebido",
      "Qtd_Devolvida": "Devolvido",
      "Saldo": "Saldo",
      "Status": "Status"
    })
  , use_container_width=True, hide_index=True)