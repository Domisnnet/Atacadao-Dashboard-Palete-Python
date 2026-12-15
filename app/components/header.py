import streamlit as st
from html import escape
from typing import Optional

# 🏢 HEADER
def render_header(data_atualizacao: Optional[str] = None, status: str = "SISTEMA OPERACIONAL") -> None:
  """Renderiza o Cabeçalho."""
  titulo = "PALLET INTELLIGENCE"
  subtitulo = "ATACADÃO | GESTÃO INTELIGENTE DE PALETES"
  atualizacao = (f"Última atualização: {escape(str(data_atualizacao))}"
    if data_atualizacao
    else "Monitoramento Operacional"
  )
  status_seguro = escape(str(status))

  # 🎨 RENDER — Cabeçalho
  header_html = ""
  header_html += '<div class="pi-header">'
  header_html += '<div class="pi-header-brand">'
  header_html += '<div class="pi-header-icon">📦</div>'
  header_html += "<div>"
  header_html += f'<div class="pi-header-title">{titulo}</div>'
  header_html += f'<div class="pi-header-subtitle">{subtitulo}</div>'
  header_html += f'<div style="color: #71869F; font-size: 11px; margin-top: 6px;">{atualizacao}</div>'
  header_html += "</div>"
  header_html += "</div>"
  header_html += '<div class="pi-system-status">'
  header_html += f'<span class="pi-status-dot"></span>{status_seguro}'
  header_html += "</div>"
  header_html += "</div>"
  st.markdown(header_html, unsafe_allow_html=True)