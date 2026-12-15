from app.components.tables import render_tabela_rastreamento

# ⌕ PAGE — Rastreabilidade
def render(df_filtrado) -> None:
  """Renderiza a página de Rastreabilidade"""
  render_tabela_rastreamento(df_filtrado)
