from html import escape
from typing import Optional
import streamlit as st

from app.components.filters import render_operational_filters

def render_header(df, data_atualizacao: Optional[str] = None) -> dict:
  """Renderiza a barra única do Conceito e devolve os filtros."""
  atualizacao = escape(str(data_atualizacao)) if data_atualizacao else "--"
  col_marca, col_status, col_filtros, col_data = st.columns([3.4, 1.4, 3.6, 1.4])
  with col_marca:
    header_html = ""
    header_html += '<div class="pi-header-brand">'
    header_html += '<div class="pi-header-icon">'
    header_html += '<' + 'svg viewBox="0 0 24 24" fill="none">'
    header_html += '<path d="M4 20V10" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>'
    header_html += '<path d="M10 20V4" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>'
    header_html += '<path d="M16 20v-8" stroke="currentColor"stroke-width="2.4" stroke-linecap="round"/>'
    header_html += '<path d="M2 20h20" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>'
    header_html += '</' + 'svg>'
    header_html += '</div>'
    header_html += '<div class="pi-header-copy">'
    header_html += '<div class="pi-header-title">PALLET INTELLIGENCE — ATACADÃO</div>'
    header_html += '<div class="pi-header-subtitle">'
    header_html += 'Controle, rastreabilidade e inteligência na gestão de paletes'
    header_html += '</div>'
    header_html += '</div>'
    header_html += '</div>'
    st.markdown(header_html, unsafe_allow_html=True)

  with col_status:
    status_html = ""
    status_html += '<div class="pi-system-status">'
    status_html += '<span class="pi-status-dot"></span>SISTEMA ONLINE'
    status_html += '</div>'
    st.markdown(status_html, unsafe_allow_html=True)

  with col_filtros: filtros = render_operational_filters(df)

  with col_data:
    data_html = ""
    data_html += '<div class="pi-header-updated">'
    data_html += '<span>Atualizado em:</span>'
    data_html += '<strong>' + atualizacao + '</strong>'
    data_html += '</div>'
    st.markdown(data_html, unsafe_allow_html=True)
  return filtros
