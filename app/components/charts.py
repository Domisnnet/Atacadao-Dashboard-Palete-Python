import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# 🎨 PALETTE — Cores Padrões
CORES_FORNECEDORES = {
  "【entity-Ambev¦canonical_name=Ambev】": "#FF8500",
  "【entity-Coca-Cola¦canonical_name=Coca-Cola】": "#19A7FF",
  "Rancheiro": "#8A48F5",
  "Nestlé": "#8A48F5",
  "【entity-Unilever¦canonical_name=Unilever】": "#27D978",
}

CORES_TIPOS = {"PBR": "#19A7FF", "CHEP": "#FF8500"}
CORES_AGING = {
  "0-7 dias": "#27D978",
  "8-15 dias": "#19A7FF",
  "16-30 dias": "#FF8500",
  "30+ dias": "#EF4444",
  "Data não informada": "#8A48F5",
}

ORDEM_AGING = ["0-7 dias", "8-15 dias", "16-30 dias", "30+ dias", "Data não informada"]
ROTULOS_AGING = {
  "0-7 dias": "0 – 7 dias",
  "8-15 dias": "8 – 15 dias",
  "16-30 dias": "16 – 30 dias",
  "30+ dias": "+ 30 dias",
  "Data não informada": "Data não Informada"
}

def _aplicar_layout(fig, altura: int = 280):
  """Aplica o padrão visual comum aos gráficos Plotly."""
  fig.update_layout(
    template="plotly_dark",
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#EAF2FF", size=12),
    margin=dict(t=34, b=12, l=12, r=12),
    height=altura,
    legend_title_text="",
    legend=dict(
      orientation="h",
      yanchor="bottom",
      y=1.02,
      xanchor="center",
      x=0.5,
      font=dict(size=11)
    ),
    xaxis=dict(showgrid=False, zeroline=False, title=""),
    yaxis=dict(showgrid=True, gridcolor="rgba(65,139,207,0.18)", zeroline=False, title="")
  )
  return fig

def _formatar_percentual(valor: float) -> str:
  """Formata percentual no padrão brasileiro."""
  return f"{valor:.1f}%".replace(".", ",")

def _formatar_inteiro(valor: float) -> str:
  """Formata inteiro com ponto como separador de milhar."""
  return f"{int(valor):,}".replace(",", ".")

def render_movimentacao(df_filtrado, altura: int = 280) -> None:
  """Entradas x devoluções ao longo do período, como no Conceito."""
  df_grafico = (
    df_filtrado.dropna(subset=["Data_Entrada"])
    .groupby("Data_Entrada")
    .agg(Entradas=("Qtd_Recebida", "sum"), Devolucoes=("Qtd_Devolvida", "sum"))
    .reset_index()
    .sort_values("Data_Entrada")
  )
  if df_grafico.empty:
    st.info("Não há movimentações com data válida para o período filtrado.")
    return

  total_html = ""
  total_html += '<div class="pi-chart-totals">'
  total_html += '<div class="pi-chart-total pi-chart-total-blue">'
  total_html += "<strong>" + _formatar_inteiro(df_grafico["Entradas"].sum()) + "</strong>"
  total_html += "<span>Entradas</span></div>"
  total_html += '<div class="pi-chart-total pi-chart-total-green">'
  total_html += "<strong>" + _formatar_inteiro(df_grafico["Devolucoes"].sum()) + "</strong>"
  total_html += "<span>Devoluções</span></div>"
  total_html += "</div>"
  st.markdown(total_html, unsafe_allow_html=True)

  fig = go.Figure()
  fig.add_trace(go.Scatter(
    x=df_grafico["Data_Entrada"],
    y=df_grafico["Entradas"],
    name="Entradas (PBR + CHEP)",
    mode="lines",
    line=dict(color="#19A7FF", width=2.5),
    fill="tozeroy",
    fillcolor="rgba(25,167,255,0.18)",
  ))
  fig.add_trace(go.Scatter(
    x=df_grafico["Data_Entrada"],
    y=df_grafico["Devolucoes"],
    name="Devoluções",
    mode="lines",
    line=dict(color="#27D978", width=2.5),
    fill="tozeroy",
    fillcolor="rgba(39,217,120,0.14)",
  ))
  _aplicar_layout(fig, altura)
  fig.update_xaxes(
    tickformat="%d/%m",
    hoverformat="%d/%m/%Y",
    dtick=7 * 24 * 60 * 60 * 1000
  )
  st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

def render_ranking_retencao(df_filtrado, altura: int = 280) -> None:
  """Ranking de Retenção por Fornecedor: cor por fornecedor e percentual."""
  df_rank = (
    df_filtrado.groupby("Fornecedor", dropna=False)["Saldo_Retido"]
    .sum()
    .reset_index()
  )
  df_rank = df_rank[df_rank["Saldo_Retido"] > 0]
  if df_rank.empty:
    st.info("Não há saldo retido para os filtros selecionados.")
    return

  df_rank = df_rank.nlargest(4, "Saldo_Retido")
  total = df_rank["Saldo_Retido"].sum()
  df_rank["Percentual"] = df_rank["Saldo_Retido"] / total * 100
  df_rank = df_rank.sort_values("Saldo_Retido")

  fig = px.bar(
    df_rank,
    x="Saldo_Retido",
    y="Fornecedor",
    orientation="h",
    color="Fornecedor",
    color_discrete_map=CORES_FORNECEDORES,
    text=df_rank["Percentual"].map(_formatar_percentual),
  )
  fig.update_traces(
    textposition="outside",
    textfont_color="#EAF2FF",
    cliponaxis=False
  )
  _aplicar_layout(fig, altura)
  fig.update_layout(
    showlegend=False,
    margin=dict(t=8, b=8, l=8, r=8),
    xaxis=dict(showgrid=False, showticklabels=False, zeroline=False, title=""),
    yaxis=dict(showgrid=False, zeroline=False, title=""),
  )
  fig.update_xaxes(range=[0, float(df_rank["Saldo_Retido"].max()) * 1.28])
  st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

def render_comparativo_paletes(df_filtrado, altura: int = 280) -> None:
  """PBR x CHEP: Recebidos x Devolvidos agrupados, valor sobre a barra."""
  df_grafico = (
    df_filtrado.groupby("Tipo_Palete", dropna=False)
    .agg(Recebidos=("Qtd_Recebida", "sum"), Devolvidos=("Qtd_Devolvida", "sum"))
    .reset_index() .sort_values("Tipo_Palete")
  )
  if df_grafico.empty:
    st.info("Não há movimentações para os filtros selecionados.")
    return

  fig = go.Figure()
  fig.add_trace(go.Bar(
    name="Recebidos",
    x=df_grafico["Tipo_Palete"],
    y=df_grafico["Recebidos"],
    marker_color="#19A7FF",
    text=df_grafico["Recebidos"].map(_formatar_inteiro),
    textposition="outside",
    textfont_color="#EAF2FF",
    cliponaxis=False
  ))
  fig.add_trace(go.Bar(
    name="Devolvidos",
    x=df_grafico["Tipo_Palete"],
    y=df_grafico["Devolvidos"],
    marker_color="#27D978",
    text=df_grafico["Devolvidos"].map(_formatar_inteiro),
    textposition="outside",
    textfont_color="#EAF2FF",
    cliponaxis=False
  ))
  _aplicar_layout(fig, altura)
  maior = max(float(df_grafico["Recebidos"].max()), float(df_grafico["Devolvidos"].max()))
  fig.update_layout(barmode="group", bargap=0.35, bargroupgap=0.12)
  fig.update_yaxes(range=[0, maior * 1.18])
  st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

def render_aging(df_filtrado, altura: int = 220) -> None:
  """Aging de Pendências em barra de progresso, faixa e percentual."""
  df_grafico = (
    df_filtrado[df_filtrado["Saldo_Retido"] > 0]
    .groupby("Faixa_Aging")["Saldo_Retido"]
    .sum()
    .reindex(ORDEM_AGING, fill_value=0)
    .rename_axis("Faixa_Aging")
    .reset_index()
  )
  total = df_grafico["Saldo_Retido"].sum()
  if total <= 0:
    st.info("Não há pendências em aberto para os filtros.")
    return

  aging_html = ""
  for _, linha in df_grafico.iterrows():
    faixa = linha["Faixa_Aging"]
    percentual = linha["Saldo_Retido"] / total * 100
    aging_html += '<div class="pi-aging-row">'
    aging_html += '<div class="pi-aging-head">'
    aging_html += "<span>" + ROTULOS_AGING[faixa] + "</span>"
    aging_html += "<strong>" + _formatar_percentual(percentual) + "</strong>"
    aging_html += "</div>"
    aging_html += '<div class="pi-aging-track">'
    aging_html += '<div class="pi-aging-fill" style="width: '
    aging_html += f"{percentual:.1f}%"
    aging_html += "; background: " + CORES_AGING[faixa] + ';"></div>'
    aging_html += "</div>"
    aging_html += "</div>"
  st.markdown(aging_html, unsafe_allow_html=True)

def render_saldo_por_fornecedor(df_filtrado, altura: int = 280) -> None:
  """Renderiza o saldo retido por fornecedor sem interromper o fluxo."""
  st.markdown("### Saldo Retido por Fornecedor")
  df_grafico = (
    df_filtrado.groupby("Fornecedor", dropna=False)["Saldo_Retido"]
    .sum()
    .reset_index()
  )
  df_grafico = df_grafico[df_grafico["Saldo_Retido"] > 0]
  if df_grafico.empty:
    st.info("Não há saldo retido para os filtros selecionados.")
    return

  fig = px.pie(
    df_grafico,
    values="Saldo_Retido",
    names="Fornecedor",
    hole=0.58,
    color="Fornecedor",
    color_discrete_map=CORES_FORNECEDORES,
  )
  fig.update_traces(
    textposition="inside",
    textinfo="label+value",
    texttemplate="%{label}<br><b>%{value} un</b>",
    marker=dict(line=dict(color="#061426", width=2)),
  )
  _aplicar_layout(fig, altura)
  fig.update_layout(showlegend=False)
  st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
