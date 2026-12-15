import streamlit as st
import base64
from pathlib import Path
from typing import Optional

# 🧭 SIDEBAR
def render_sidebar(fornecedores: Optional[list] = None, tipos_palete: Optional[list] = None) -> dict:
  """Renderiza a Barra Lateral"""
  # 🏷 BRAND — Logotipo e Identidade Visual
  caminho_logo = Path(__file__).resolve().parents[2] / "assets" / "images" / "atacadao-logo.svg"
  if caminho_logo.exists():
    logo_svg = base64.b64encode(caminho_logo.read_bytes()).decode("utf-8")
    sidebar_brand_html = ""
    sidebar_brand_html += '<div class="pi-sidebar-brand">'
    sidebar_brand_html += f'<img class="pi-sidebar-logo" src="data:image/svg+xml;base64,{logo_svg}" alt="Atacadão" />'
    sidebar_brand_html += '<div class="pi-sidebar-title">PALLET INTELLIGENCE</div>'
    sidebar_brand_html += '<div class="pi-sidebar-caption">BUSINESS INTELLIGENCE<br/>GESTÃO INTELIGENTE DE PALETES</div>'
    sidebar_brand_html += "</div>"
    st.sidebar.markdown(sidebar_brand_html, unsafe_allow_html=True)
  else: st.sidebar.error("Logotipo Atacadão não Encontrado.")

  # 🧭 NAVIGATION — Navegação Principal
  st.sidebar.markdown('<div class="pi-sidebar-section">NAVEGAÇÃO</div>', unsafe_allow_html=True)
  paginas = {
    "Visão Executiva": "▦",
    "Fornecedores": "👥",
    "PBR x CHEP": "⇄",
    "Rastreabilidade": "🔍",
    "Aging de Pendências": "⏳",
    "Financeiro": "💰",
    "Acuracidade": "🎯",
    "Auditoria": "📋"
  }
  pagina = st.sidebar.radio(
    "Navegação",
    options=list(paginas.keys()),
    format_func=lambda item: f"{paginas[item]}  {item}",
    label_visibility="collapsed",
    key="pi_navigation"
  )
  st.sidebar.markdown("---")

  # 🎛 FILTERS — Filtros Operacionais
  st.sidebar.markdown('<div class="pi-sidebar-section">FILTROS OPERACIONAIS</div>', unsafe_allow_html=True)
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
  sidebar_info_html = ""
  sidebar_info_html += '<div class="pi-sidebar-info">'
  sidebar_info_html += '<span class="pi-status-dot"></span>'
  sidebar_info_html += "<span>SISTEMA OPERACIONAL</span>"
  sidebar_info_html += "</div>"
  st.sidebar.markdown(sidebar_info_html, unsafe_allow_html=True)

  # 🧰 FOOTER — Tecnologias e Assinatura
  sidebar_footer_html = ""
  sidebar_footer_html += '<div class="pi-sidebar-footer">'
  sidebar_footer_html += '<div class="pi-sidebar-tech">'
  sidebar_footer_html += '<span class="pi-sidebar-python">🐍</span>'
  sidebar_footer_html += "<div>"
  sidebar_footer_html += "<strong>POWERED BY</strong>"
  sidebar_footer_html += "<div>Python • Pandas • Plotly • Streamlit</div>"
  sidebar_footer_html += "</div>"
  sidebar_footer_html += "</div>"
  sidebar_footer_html += '<div class="pi-sidebar-slogan">Mais inteligência.<br/>Mais controle.<br/><strong>Mais resultados.</strong></div>'
  sidebar_footer_html += "</div>"
  st.sidebar.markdown(sidebar_footer_html, unsafe_allow_html=True)

  # 📤 OUTPUT — Retorno dos Filtros
  return {
    "pagina": pagina, "fornecedores": fornecedores_selecionados, "tipos_palete": tipos_selecionados
  }
