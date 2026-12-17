import streamlit as st
from src.metrics import calcular_kpis

def _formatar_inteiro(valor: int) -> str: return f"{valor:,}".replace(",", ".")

def render_kpi_cards(df_filtrado) -> None:
  """Renderiza os quatro KPIs principais da visão executiva."""
  kpis = calcular_kpis(df_filtrado)
  cards = [
    (
      "pi-kpi-blue", "pi-kpi-icon-blue", "📦", "Total Recebido",
      _formatar_inteiro(kpis["total_recebido"]), "Paletes de entrada"
    ),
    (
      "pi-kpi-green", "pi-kpi-icon-green", "✓", "Total Devolvido", 
      _formatar_inteiro(kpis           ["total_devolvido"]), "Paletes devolvidos"
    ),
    (
      "pi-kpi-orange", "pi-kpi-icon-orange", "⚠", "Saldo Retido", 
      _formatar_inteiro(kpis            ["saldo_retido"]), "Paletes pendentes"
    ),
    (
      "pi-kpi-purple", "pi-kpi-icon-purple", "%", "Taxa de Devolução", 
      f'{kpis["taxa_devolucao"]:.1f}%'.replace(".", ","), "Devolvido ÷ recebido"
    )
  ]

  # 📊 KPI — Cards alinhados à identidade visual do conceito
  html = ['<div class="pi-kpi-grid">']
  for card_class, icon_class, icon, label, value, description in cards:
    html.append(
      f'<div class="pi-kpi-card {card_class}">'
      f'<div class="pi-kpi-top"><div class="pi-kpi-icon {icon_class}">{icon}</div>'
      f'<div class="pi-kpi-copy"><div class="pi-kpi-label">{label}</div>'
      f'<div class="pi-kpi-value">{value}</div>'
      f'<div class="pi-kpi-sub">{description}</div></div></div></div>'
    )
  html.append("</div>")
  st.markdown("".join(html), unsafe_allow_html=True)
