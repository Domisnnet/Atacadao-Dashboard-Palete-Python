import streamlit as st

# ▣ PAGE — Auditoria
def render(df_filtrado) -> None:
  """Renderiza as divergências para Auditoria"""
  df_erro_qtd = df_filtrado[df_filtrado["Qtd_Devolvida"] > df_filtrado["Qtd_Recebida"]]
  df_sem_nf = df_filtrado[
    (df_filtrado["Status_Devolucao"] == "Devolvido") &
    (df_filtrado["NF_Devolucao_Ref"].isin(["", "nan", "None", "0"]))
  ]
  df_critico = df_filtrado[
    (df_filtrado["Saldo_Retido"] > 0) &
    (df_filtrado["Dias_Retido"] > 30)
  ]

  with st.container(border=True):
    st.subheader("Auditoria")
    col1, col2, col3 = st.columns(3)
    col1.metric("🚨 Devolveu > Recebeu", f"{len(df_erro_qtd)}")
    col2.metric("🧾 Devolvido sem NF", f"{len(df_sem_nf)}")
    col3.metric("⏳ Pendente 30+ dias", f"{len(df_critico)}")

  with st.container(border=True):
    st.markdown("**🚨 Devolveu mais do que recebeu**")
    st.dataframe(df_erro_qtd, width="stretch", hide_index=True)
  with st.container(border=True):
    st.markdown("**🧾 Devolvido sem NF de Devolução**")
    st.dataframe(df_sem_nf, width="stretch", hide_index=True)
  with st.container(border=True):
    st.markdown("**⏳ Pendente há mais de 30 dias**")
    st.dataframe(df_critico, width="stretch", hide_index=True)
