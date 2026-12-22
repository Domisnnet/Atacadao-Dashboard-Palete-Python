import streamlit as st
import pandas as pd

def render(df: pd.DataFrame):
  if df.empty:
    st.warning("Nenhum dado encontrado com os filtros atuais.")
    return
  st.markdown("### 🧾 Auditoria")
  st.caption("Pontos de atenção e inconsistências detectadas")
  df_audit = df.copy()
  df_audit["Saldo"] = df_audit["Qtd_Recebida"] - df_audit["Qtd_Devolvida"]

  # Regras simples de auditoria
  problemas = []

  # 1. NFs sem devolução e com saldo alto
  alto_saldo = df_audit[df_audit["Saldo"] > 100]
  if not alto_saldo.empty:
    problemas.append(
      { 
       "Tipo": "Saldo Elevado", "Qtd": len(alto_saldo), 
       "Descrição": "NFs com mais de 100 paletes retidos" 
      }
    )

  # 2. Devoluções parciais antigas
  df_audit["Data_Entrada"] = pd.to_datetime(df_audit["Data_Entrada"])
  antigas = df_audit[
    (df_audit["Saldo"] > 0) &
    ((pd.Timestamp.now() - df_audit["Data_Entrada"]).dt.days > 20)
  ]
  if not antigas.empty:
    problemas.append(
      { "Tipo": "Pendência Antiga", "Qtd": len(antigas), "Descrição": "Pendências com mais de 20 dias" }
    )

  # 3. Devolução maior que recebimento (inconsistência)
  inconsistente = df_audit[df_audit["Qtd_Devolvida"] > df_audit["Qtd_Recebida"]]
  if not inconsistente.empty:
    problemas.append(
      { 
       "Tipo": "Inconsistência", "Qtd": len(inconsistente), 
       "Descrição": "Devolução maior que o recebimento" 
      }
    )

  # ==================== RESUMO ====================
  if problemas:
    cols = st.columns(len(problemas))
    for i, p in enumerate(problemas): 
      with cols[i]: st.metric(p["Tipo"], p["Qtd"], help=p["Descrição"])
  else: 
    st.success("Nenhuma inconsistência crítica encontrada.")
  st.markdown("---")

  # ==================== TABELAS DE ALERTA ====================
  if not alto_saldo.empty:
    with st.container(border=True):
      st.markdown("#### ⚠️ NFs com Saldo Elevado (> 100)")
      st.dataframe( alto_saldo[["NF_Entrada", "Fornecedor", "Tipo_Palete", "Saldo", "Data_Entrada"]]
    , use_container_width=True, hide_index=True)
  if not antigas.empty:
    with st.container(border=True):
      st.markdown( "#### ⏳ Pendências com mais de 20 dias")
      st.dataframe( antigas[["NF_Entrada", "Fornecedor", "Tipo_Palete", "Saldo", "Data_Entrada"]]
    , use_container_width=True, hide_index=True)
  if not inconsistente.empty:
    with st.container(border=True):
      st.markdown( "#### 🚨 Inconsistências (Devolvido > Recebido)")
      st.dataframe( inconsistente[["NF_Entrada", "Fornecedor", "Qtd_Recebida", "Qtd_Devolvida"]]
    , use_container_width=True, hide_index=True)