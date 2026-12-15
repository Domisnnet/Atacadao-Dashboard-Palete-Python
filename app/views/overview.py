from app.components.kpi_cards import render_kpi_cards
from app.components.charts import render_saldo_por_fornecedor
from app.components.tables import render_tabela_rastreamento

# 📊 PAGE — Visão Executiva
def render(df_filtrado) -> None:
  """Renderiza a Visão Executiva Completa"""
  render_kpi_cards(df_filtrado)
  render_saldo_por_fornecedor(df_filtrado)
  render_tabela_rastreamento(df_filtrado)
