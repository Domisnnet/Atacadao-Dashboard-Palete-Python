import streamlit as st
import plotly.express as px

# 🎨 CHART — Cores por Marca
CORES_MARCAS = {
  "Ambev": "#F2B705",
  "Coca-Cola": "#E41E26",
  "Nestlé": "#005B9F",
  "Unilever": "#1F3A93"
}

# 📈 CHART — Saldo Retido por Fornecedor
def render_saldo_por_fornecedor(df_filtrado) -> None:
  """Renderiza o donut de Saldo Retido por Fornecedor."""
  st.subheader("Saldo Retido por Fornecedor")
  df_pizza = (df_filtrado.groupby("Fornecedor")["Saldo_Retido"] .sum() .reset_index())
  df_pizza = df_pizza[df_pizza["Saldo_Retido"] > 0]
  if df_pizza.empty: st.warning("Nenhum dado disponível para os filtros selecionados.")
  return

  fig_pizza = px.pie(
    df_pizza, 
    values="Saldo_Retido", 
    names="Fornecedor", 
    hole=0.5, 
    color="Fornecedor", 
    color_discrete_map=CORES_MARCAS
  )

  fig_pizza.update_traces(
    textposition="inside",
    textinfo="label+value",
    texttemplate="%{label}<br><b>%{value} un</b>",
    marker=dict(line=dict(color="#0E1117", width=2))
  )

  fig_pizza.update_layout(
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#FAFAFA", size=14),
    showlegend=False,
    margin=dict(t=30, b=30, l=30, r=30)
  )

  col_pizza1, col_pizza2, col_pizza3 = st.columns([1, 2, 1])
  with col_pizza2: st.plotly_chart(fig_pizza, width="stretch")
