import streamlit as st
from html import escape
from typing import Optional

# 🧭 SIDEBAR
def render_sidebar(fornecedores: Optional[list] = None, tipos_palete: Optional[list] = None) -> dict:
  """Renderiza a Barra Lateral
  Args:
    fornecedores: Lista de Fornecedores Disponíveis.
    tipos_palete: Lista de Tipos de Paletes Disponíveis.
  Returns: dict: Filtros Selecionados pelo Usuário.
  """
  # 🏷️ BRAND
  st.sidebar.markdown("""
    <div class="pi-sidebar-brand">
      <div class="pi-sidebar-icon">📦</div>
      <div>
        <div class="pi-sidebar-title">PALLET</div>
        <div class="pi-sidebar-subtitle">INTELLIGENCE</div>
      </div>
    </div>"""
  , unsafe_allow_html=True)
  st.sidebar.markdown("---")

  # 🧭 NAVIGATION
  st.sidebar.markdown("### NAVEGAÇÃO")
  pagina = st.sidebar.radio(
    "Selecione uma Página",
    options=["Visão Geral", "Fornecedores", "Tipos de Paletes", "Rastreabilidade", "Análises"],
    label_visibility="collapsed"
  )
  st.sidebar.markdown("---")

  # 🎛️ FILTERS
  st.sidebar.markdown("### FILTROS OPERACIONAIS")
  fornecedores_disponiveis = fornecedores or []
  tipos_disponiveis = tipos_palete or []
  fornecedores_selecionados = st.sidebar.multiselect(
    "Fornecedores",
    options=fornecedores_disponiveis,
    default=fornecedores_disponiveis,
    placeholder="Selecione os Fornecedores"
  )

  tipos_selecionados = st.sidebar.multiselect(
    "Tipo de Palete",
    options=tipos_disponiveis,
    default=tipos_disponiveis,
    placeholder="Selecione os Tipos"
  )
  st.sidebar.markdown("---")

  # 📊 SUMMARY
  st.sidebar.markdown("### STATUS DO MONITORAMENTO")
  st.sidebar.markdown("""
    <div class="pi-sidebar-info">
      <span class="pi-status-dot"></span>
      <span>Sistema Operacional</span>
    </div>"""
  , unsafe_allow_html=True)

  # 📤 OUTPUT
  return {
    "pagina": pagina,
    "fornecedores": fornecedores_selecionados,
    "tipos_palete": tipos_selecionados
  }
