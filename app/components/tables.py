import streamlit as st

# 🎨 TABLE — Coloração por Status
def colorir_status(valor):
  status = str(valor)
  if "Pendente" in status: return "color: #E41E26; font-weight: bold;"
  if "Parcial" in status: return "color: #F2B705; font-weight: bold;"
  if "Devolvido" in status: return "color: #00C853; font-weight: bold;"
  return ""

# 📋 TABLE — Status de Rastreamento
def render_tabela_rastreamento(df_filtrado) -> None:
  """Renderiza a tabela de Status de Rastreamento."""
  st.subheader("Status de Rastreamento")
  df_exibicao = df_filtrado[
    ["NF_Entrada", "Fornecedor", "Tipo_Palete", "Saldo_Retido", "Status_Devolucao"]
  ].copy()
  df_exibicao["NF_Entrada"]= (df_exibicao["NF_Entrada"].astype(str).str.replace(r"\.0$", "", regex=True))
  df_exibicao["Status_Devolucao"] = (
    df_exibicao["Status_Devolucao"].astype(str).str.replace(r"\.0", "", regex=True)
  )
  df_exibicao["Saldo_Retido"] = df_exibicao["Saldo_Retido"].astype(str) + " un"
  styled_df = df_exibicao.style.map(colorir_status, subset=["Status_Devolucao"])
  st.dataframe(
    styled_df,
    width="stretch",
    hide_index=True,
    column_config={
      "NF_Entrada": st.column_config.TextColumn("NF Entrada:", width="small"),
      "Fornecedor": st.column_config.TextColumn("Fornecedor:", width="medium"),
      "Tipo_Palete": st.column_config.TextColumn("Tipo de Palete:", width="small"),
      "Saldo_Retido": st.column_config.TextColumn("Saldo Retido:", width="small"),
      "Status_Devolucao": st.column_config.TextColumn("Status da Devolução:", width="medium")
    }
  )
  