import streamlit as st

def render_operational_filters(df) -> dict:
  """Renderiza Período, Fornecedor e Tipo na barra do Header."""
  periodos = ["Últimos 30 dias", "Últimos 60 dias", "Últimos 90 dias", "Todo o período"]
  fornecedores = sorted(df["Fornecedor"].dropna().unique().tolist())
  tipos = sorted(df["Tipo_Palete"].dropna().unique().tolist())
  icone_periodo = ""
  icone_periodo += '<div class="pi-filter-icon">'
  icone_periodo += '<' + 'svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">'
  icone_periodo += '<rect x="3" y="5" width="18" height="16" rx="2"/>'
  icone_periodo += '<path d="M3 10h18"/>'
  icone_periodo += '<path d="M8 3v4"/>'
  icone_periodo += '<path d="M16 3v4"/>'
  icone_periodo += '</' + 'svg>'
  icone_periodo += "</div>"
  icone_fornecedor = ""
  icone_fornecedor += '<div class="pi-filter-icon">'
  icone_fornecedor += '<' + 'svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
  icone_fornecedor += '<path d="M3 5h18l-7 8v5l-4 2v-7L3 5z"/>'
  icone_fornecedor += '</' + 'svg>'
  icone_fornecedor += "</div>"
  icone_tipo = ""
  icone_tipo += '<div class="pi-filter-icon">'
  icone_tipo += '<' + 'svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">'
  icone_tipo += '<rect x="3" y="3" width="8" height="8" rx="1"/>'
  icone_tipo += '<rect x="13" y="3" width="8" height="8" rx="1"/>'
  icone_tipo += '<rect x="3" y="13" width="8" height="8" rx="1"/>'
  icone_tipo += '<rect x="13" y="13" width="8" height="8" rx="1"/>'
  icone_tipo += '</' + 'svg>'
  icone_tipo += "</div>"
  col_periodo, col_fornecedor, col_tipo = st.columns( [1.15, 1.3, 0.95], gap="small" )

  with col_periodo:
    with st.container(key="pi-filter-periodo"):
      rotulo_html = ""
      rotulo_html += icone_periodo
      rotulo_html += '<div class="pi-filter-label">Período:</div>'
      st.markdown(rotulo_html, unsafe_allow_html=True)
      periodo = st.selectbox("Período", periodos, key="pi_periodo", label_visibility="collapsed")

  with col_fornecedor:
    with st.container(key="pi-filter-fornecedor"):
      st.markdown(icone_fornecedor, unsafe_allow_html=True)
      fornecedor = st.selectbox(
        "Fornecedor", ["Todos Fornecedores"] + fornecedores, key="pi_fornecedor", label_visibility="collapsed"
      )

  with col_tipo:
    with st.container(key="pi-filter-tipo"):
      st.markdown(icone_tipo, unsafe_allow_html=True)
      tipo = st.selectbox("Tipo", ["PBR + CHEP"] + tipos, key="pi_tipo", label_visibility="collapsed")

  return {
    "periodo": periodo,
    "fornecedores": fornecedores if fornecedor == "Todos Fornecedores" else [fornecedor],
    "tipos_palete": tipos if tipo == "PBR + CHEP" else [tipo]
  }
