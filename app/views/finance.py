import streamlit as st

# ⚙ CONFIG — Valores de Referência para Financeiro
VALOR_PBR = 35.00
VALOR_CHEP = 85.00

# 💰 PAGE — Financeiro
def render(df_filtrado) -> None:
  """Renderiza o Financeiro com base no Valor_Retido"""
  df = df_filtrado.copy()
  if "Valor_Retido" not in df.columns:
    df["Valor_Unitario"] = df["Tipo_Palete"].apply(
      lambda tipo: VALOR_CHEP if str(tipo).upper() == "CHEP" else VALOR_PBR
    )
    df["Valor_Retido"] = df["Saldo_Retido"] * df["Valor_Unitario"]

  total_retido = df["Valor_Retido"].sum()
  total_paletes = df["Saldo_Retido"].sum()
  ticket_medio = total_retido / total_paletes if total_paletes > 0 else 0

  with st.container(border=True):
    st.subheader("Financeiro")
    st.caption("Valores estimados a partir de VALOR_PBR / VALOR_CHEP em src/etl.py")
    col1, col2, col3 = st.columns(3)
    col1.metric("💰 Valor Retido no CD", f"R$ {total_retido:,.2f}")
    col2.metric("📦 Paletes Retidos", f"{total_paletes} un")
    col3.metric("📊 Ticket Médio Retido", f"R$ {ticket_medio:,.2f}")

  with st.container(border=True):
    df_fin = (df.groupby(["Fornecedor", "Tipo_Palete"])
      .agg(Retido=("Saldo_Retido", "sum"), Valor=("Valor_Retido", "sum"))
      .reset_index() .sort_values("Valor", ascending=False)
    )
    st.dataframe(df_fin, width="stretch", hide_index=True)
