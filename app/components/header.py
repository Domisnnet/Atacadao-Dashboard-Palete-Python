from html import escape
from typing import Optional
import streamlit as st
from app.components.filters import render_operational_filters

def render_header(df, data_atualizacao: Optional[str] = None) -> dict:
  """Renderiza a barra única do Conceito e devolve os filtros."""
  atualizacao = escape(str(data_atualizacao)) if data_atualizacao else "--"
  with st.container(key="pi-header-bar"):
    col_marca, col_status, col_filtros, col_data = st.columns(
      [2.45, 1.05, 4.85, 1.2], gap="small", vertical_alignment="center"
    )
    with col_marca:
      header_html = ""
      header_html += '<div class="pi-header-brand">'
      header_html += '<div class="pi-header-icon">'
      header_html += '<' + 'svg viewBox="0 0 24 24" fill="none">'
      header_html += '<path d="M5 20V11" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/>'
      header_html += '<path d="M10 20V5" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/>'
      header_html += '<path d="M15 20v-7" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/>'
      header_html += '<path d="M20 20V8" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/>'
      header_html += '</' + 'svg>'
      header_html += "</div>"
      header_html += '<div class="pi-header-copy">'
      header_html += '<div class="pi-header-title">PALLET INTELLIGENCE</div>'
      header_html += '<div class="pi-header-subtitle">Dashboard Operacional | Atacadão</div>'
      header_html += "</div>"
      header_html += "</div>"
      st.markdown(header_html, unsafe_allow_html=True)
    with col_status:
      status_html = ""
      status_html += '<div class="pi-system-status">'
      status_html += '<span class="pi-status-dot"></span>SISTEMA ONLINE'
      status_html += "</div>"
      st.markdown(status_html, unsafe_allow_html=True)
    with col_filtros: filtros = render_operational_filters(df)
    with col_data:
      data_html = ""
      data_html += '<div class="pi-header-updated">'
      data_html += '<span class="pi-header-updated-icon">'
      data_html += '<' + 'svg viewBox="0 0 24 24" fill="none"stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
      data_html += '<circle cx="12" cy="12" r="9"/>'
      data_html += '<path d="M12 7v5l3 2"/>'
      data_html += '</' + 'svg>'
      data_html += "</span>"
      data_html += '<span class="pi-header-updated-copy">'
      data_html += "<span>Atualizado em:</span>"
      data_html += "<strong>" + atualizacao + "</strong>"
      data_html += "</span>"
      data_html += "</div>"
      st.markdown(data_html, unsafe_allow_html=True)
  return filtros