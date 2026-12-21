import streamlit as st

def render_operational_filters(df):
  """Renderiza Período, Fornecedor e Tipo na barra do Header."""
  periodos = ["Últimos 30 dias", "Últimos 60 dias", "Últimos 90 dias", "Todo o período"]
  fornecedores = sorted(df["Fornecedor"].dropna().unique().tolist())
  tipos = sorted(df["Tipo_Palete"].dropna().unique().tolist())
  col_periodo, col_fornecedor, col_tipo = st.columns([1.15, 1.25, 1])
  with col_periodo: periodo = st.selectbox("Período", periodos, key="pi_periodo")
  with col_fornecedor:
    fornecedor = st.selectbox("Fornecedor", ["Todos Fornecedores"] + fornecedores, key="pi_fornecedor")
  with col_tipo: tipo = st.selectbox("Tipo", ["PBR + CHEP"] + tipos, key="pi_tipo")

  return {
    "periodo": periodo,
    "fornecedores": fornecedores if fornecedor == "Todos Fornecedores" else [fornecedor],
    "tipos_palete": tipos if tipo == "PBR + CHEP" else [tipo],
  }
  