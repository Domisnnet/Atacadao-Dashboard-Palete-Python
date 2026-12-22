import streamlit as st

def render_operational_filters(df) -> dict:
  """Renderiza Período, Fornecedor e Tipo na barra do Header."""
  periodos = ["Últimos 30 dias", "Últimos 60 dias", "Últimos 90 dias", "Todo o período"]
  fornecedores = sorted(df["Fornecedor"].dropna().unique().tolist())
  tipos = sorted(df["Tipo_Palete"].dropna().unique().tolist())
  col_periodo, col_fornecedor, col_tipo = st.columns([1.15, 1.3, 0.95], gap="small")

  with col_periodo:
    with st.container(key="pi-filter-periodo"):
      rotulo_html = ""
      rotulo_html += '<div class="pi-filter-label">Período:</div>'
      st.markdown(rotulo_html, unsafe_allow_html=True)
      periodo = st.selectbox("Período", periodos, key="pi_periodo", label_visibility="collapsed")

  with col_fornecedor:
    with st.container(key="pi-filter-fornecedor"):
      fornecedor = st.selectbox(
        "Fornecedor", ["Todos Fornecedores"] + fornecedores, key="pi_fornecedor", label_visibility="collapsed"
      )

  with col_tipo:
    with st.container(key="pi-filter-tipo"):
      tipo = st.selectbox("Tipo", ["PBR + CHEP"] + tipos, key="pi_tipo", label_visibility="collapsed")

  return {
    "periodo": periodo,
    "fornecedores": fornecedores if fornecedor == "Todos Fornecedores" else [fornecedor],
    "tipos_palete": tipos if tipo == "PBR + CHEP" else [tipo]
  }
