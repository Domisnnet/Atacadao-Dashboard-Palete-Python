import streamlit as st

# 📊 KPI — Cards no estilo do Conceito
def render_kpi_cards(df_filtrado) -> None:
  """Renderiza os 4 KPI's"""
  total_recebido = int(df_filtrado["Qtd_Recebida"].sum())
  total_devolvido = int(df_filtrado["Qtd_Devolvida"].sum())
  saldo_retido = int(df_filtrado["Saldo_Retido"].sum())
  taxa = (total_devolvido / total_recebido * 100) if total_recebido > 0 else 0

  kpi_html = ""
  kpi_html += '<div class="pi-kpi-grid">'
  kpi_html += '<div class="pi-kpi-card pi-kpi-blue">'  # 📦 RECEBIDO — Azul
  kpi_html += '<div class="pi-kpi-top">'
  kpi_html += '<div class="pi-kpi-icon pi-kpi-icon-blue">📦</div>'
  kpi_html += '<div>'
  kpi_html += '<div class="pi-kpi-label">Total Recebido</div>'
  kpi_html += f'<div class="pi-kpi-value">{total_recebido:,}</div>'
  kpi_html += '<div class="pi-kpi-sub">Paletes de Entrada</div>'
  kpi_html += "</div>"
  kpi_html += "</div>"
  kpi_html += "</div>"
  kpi_html += '<div class="pi-kpi-card pi-kpi-green">'  # ✅ DEVOLVIDO — Verde
  kpi_html += '<div class="pi-kpi-top">'
  kpi_html += '<div class="pi-kpi-icon pi-kpi-icon-green">✅</div>'
  kpi_html += '<div>'
  kpi_html += '<div class="pi-kpi-label">Total Devolvido</div>'
  kpi_html += f'<div class="pi-kpi-value">{total_devolvido:,}</div>'
  kpi_html += '<div class="pi-kpi-sub">Paletes Devolvidos</div>'
  kpi_html += "</div>"
  kpi_html += "</div>"
  kpi_html += "</div>"
  kpi_html += '<div class="pi-kpi-card pi-kpi-orange">'  # ⚠ RETIDO — Laranja
  kpi_html += '<div class="pi-kpi-top">'
  kpi_html += '<div class="pi-kpi-icon pi-kpi-icon-orange">⚠</div>'
  kpi_html += '<div>'
  kpi_html += '<div class="pi-kpi-label">Saldo Retido</div>'
  kpi_html += f'<div class="pi-kpi-value">{saldo_retido:,}</div>'
  kpi_html += '<div class="pi-kpi-sub">Paletes Pendentes</div>'
  kpi_html += "</div>"
  kpi_html += "</div>"
  kpi_html += "</div>"
  kpi_html += '<div class="pi-kpi-card pi-kpi-purple">'  # 🎯 TAXA — Roxo
  kpi_html += '<div class="pi-kpi-top">'
  kpi_html += '<div class="pi-kpi-icon pi-kpi-icon-purple">%</div>'
  kpi_html += '<div>'
  kpi_html += '<div class="pi-kpi-label">Taxa de Devolução</div>'
  kpi_html += f'<div class="pi-kpi-value">{taxa:.1f}%</div>'
  kpi_html += '<div class="pi-kpi-sub">Eficiência Operacional</div>'
  kpi_html += "</div>"
  kpi_html += "</div>"
  kpi_html += "</div>"
  kpi_html += "</div>"
  st.markdown(kpi_html, unsafe_allow_html=True)
