import streamlit as st
import base64
from pathlib import Path
from typing import Optional

# 🧭 SIDEBAR
def render_sidebar(
  fornecedores: Optional[list] = None,
  tipos_palete: Optional[list] = None
) -> dict:
  """Renderiza a Barra Lateral
  Args:
    fornecedores: Lista de Fornecedores Disponíveis.
    tipos_palete: Lista de Tipos de Paletes Disponíveis.
  Returns:
    dict: Página e Filtros Selecionados pelo Usuário.
  """

  # 🏷️ BRAND — Logotipo e Identidade Visual
  caminho_logo = (Path(__file__).resolve().parents[2] / "assets" / "images" / "atacadao-logo.svg")
  if caminho_logo.exists():
    logo_svg = base64.b64encode(caminho_logo.read_bytes()).decode("utf-8")
    st.sidebar.markdown(
      f"""
      <div class="pi-sidebar-brand">
        <img
          class="pi-sidebar-logo"
          src="data:image/svg+xml;base64,{logo_svg}"
          alt="Atacadão"
        />
        <div class="pi-sidebar-title">
          PALLET INTELLIGENCE
        </div>
        <div class="pi-sidebar-caption">
          BUSINESS INTELLIGENCE
          <br/>
          GESTÃO INTELIGENTE DE PALETES
        </div>
      </div>
      """
      , unsafe_allow_html=True
    )
  else: st.sidebar.error("Logotipo Atacadão não Encontrado.")

  # 🧭 NAVIGATION — Navegação Principal
  st.sidebar.markdown('<div class="pi-sidebar-section">NAVEGAÇÃO</div>', unsafe_allow_html=True)
  paginas = {
    "Visão Executiva": "▦",
    "Fornecedores": "♟",
    "PBR x CHEP": "⇄",
    "Rastreabilidade": "⌕",
    "Aging de Pendências": "◷",
    "Financeiro": "▤",
    "Acuracidade": "◎",
    "Auditoria": "▣"
  }

  pagina = st.sidebar.radio(
    "Navegação",
    options=list(paginas.keys()),
    format_func=lambda item: f"{paginas[item]}{item}",
    label_visibility="collapsed",
    key="pi_navigation"
  )
  st.sidebar.markdown("---")

  # 🎛️ FILTERS — Filtros Operacionais
  st.sidebar.markdown(
    '<div class="pi-sidebar-section">FILTROS OPERACIONAIS</div>', unsafe_allow_html=True
  )
  fornecedores_disponiveis = fornecedores or []
  tipos_disponiveis = tipos_palete or []
  fornecedores_selecionados = st.sidebar.multiselect(
    "Fornecedores",
    options=fornecedores_disponiveis,
    default=fornecedores_disponiveis,
    placeholder="Todos os fornecedores",
    key="pi_filter_suppliers"
  )

  tipos_selecionados = st.sidebar.multiselect(
    "Tipo de Palete",
    options=tipos_disponiveis,
    default=tipos_disponiveis,
    placeholder="Todos os tipos",
    key="pi_filter_pallets"
  )
  st.sidebar.markdown("---")

  # 📊 STATUS — Monitoramento Operacional
  st.sidebar.markdown(f"""
    <div class="pi-sidebar-info">
      <span class="pi-status-dot"></span>
      <span>SISTEMA OPERACIONAL</span>
    </div>"""
  , unsafe_allow_html=True)

  # 🧰 FOOTER — Tecnologias e Assinatura
  st.sidebar.markdown(f"""
    <div class="pi-sidebar-footer">
      <div class="pi-sidebar-tech">
        <span class="pi-sidebar-python">🐍</span>
        <div>
          <strong>POWERED BY</strong>
          <div>Python • Pandas • Plotly • Streamlit</div>
        </div>
      </div>
      <div class="pi-sidebar-slogan">
        Mais inteligência.<br/>
        Mais controle.<br/>
        <strong>Mais resultados.</strong>
      </div>
    </div>
    """
  , unsafe_allow_html=True)

  # 📤 OUTPUT — Retorno dos Filtros
  return {
    "pagina": pagina, "fornecedores": fornecedores_selecionados, "tipos_palete": tipos_selecionados
  }
