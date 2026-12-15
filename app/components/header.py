import streamlit as st
from html import escape
from typing import Optional

# 🏢 HEADER
def render_header(data_atualizacao: Optional[str] = None, status: str = "SISTEMA OPERACIONAL") -> None:
  """Renderiza o Cabeçalho
  Args:
    data_atualizacao: Data ou horário da última atualização.
    status: Status operacional apresentado no cabeçalho.
  """
  # 📦 BRAND
  titulo = "PALLET INTELLIGENCE"
  subtitulo = "ATACADÃO | GESTÃO INTELIGENTE DE PALETES"
  # 🕒 METADATA
  atualizacao = (
    f"Última atualização: {escape(str(data_atualizacao))}"
    if data_atualizacao
    else "Monitoramento operacional"
  )

  status_seguro = escape(str(status))
  # 🎨 RENDER — Cabeçalho
  header_html = f"""
    <div class="pi-header">
    <div class="pi-header-brand">
      <div class="pi-header-icon">📦</div>
      <div>
        <div class="pi-header-title">{titulo}</div>
        <div class="pi-header-subtitle">{subtitulo}</div>
        <div style="color: #71869F; font-size: 11px; margin-top: 6px;">{atualizacao}</div>
      </div>
    </div>
    <div class="pi-system-status">
      <span class="pi-status-dot"></span>{status_seguro}
    </div>
    </div>"""
  st.markdown(header_html, unsafe_allow_html=True)
