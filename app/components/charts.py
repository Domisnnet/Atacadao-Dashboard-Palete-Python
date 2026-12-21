import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# 🎨 PALETTE — Cores Padrões
CORES_FORNECEDORES = {
  "Ambev": "#FF8500",
  "Coca-Cola": "#19A7FF",
  "Rancheiro": "#8A48F5",
  "Nestlé": "#8A48F5",
  "Unilever": "#27D978",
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
    margin=dict(t=30, b=12, l=12, r=12),
    height=altura,
    legend_title_text="",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    xaxis=dict(showgrid=False, zeroline=False, title=""),
    yaxis=dict(showgrid=True, gridcolor="rgba(65,139,207,0.18)", zeroline=False, title="")
  )
  return fig

def _formatar_percentual(valor: float) -> str:
  return f"{valor:.1f}%".replace(".", ",")

def render_movimentacao(df_filtrado, altura: int = 280) -> None:
  """Entradas x devoluções ao longo do período, como no Conceito."""
  df_grafico = (
    df_filtrado.groupby("Data_Entrada")
    .agg(Entradas=("Qtd_Recebida", "sum"), Devolucoes=("Qtd_Devolvida", "sum"))
    .reset_index()
    .sort_values("Data_Entrada")
  )
  if df_grafico.empty:
    st.info("Não há movimentações com data válida para o período filtrado.")
    return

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
  st.plotly_chart(fig, width="stretch", config={"displaylogo": False})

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
  fig.update_traces(textposition="outside", textfont_color="#EAF2FF")
  _aplicar_layout(fig, altura)
  fig.update_layout(
    showlegend=False,
    xaxis=dict(showgrid=False, showticklabels=False, zeroline=False, title=""),
    yaxis=dict(showgrid=False, zeroline=False, title=""),
  )
  st.plotly_chart(fig, width="stretch", config={"displaylogo": False})

def render_comparativo_paletes(df_filtrado, altura: int = 280) -> None:
  """PBR x CHEP: Recebidos x Devolvidos, azul PBR e laranja CHEP."""
  df_grafico = (
    df_filtrado.groupby("Tipo_Palete", dropna=False)
    .agg(Recebidos=("Qtd_Recebida", "sum"), Devolvidos=("Qtd_Devolvida", "sum"))
    .reset_index()
  )
  if df_grafico.empty:
    st.info("Não há movimentações para os filtros selecionados.")
    return

  fig = go.Figure()
  for _, linha in df_grafico.iterrows():
    cor = CORES_TIPOS.get(linha["Tipo_Palete"], "#19A7FF")
    fig.add_trace(go.Bar(
      name=str(linha["Tipo_Palete"]),
      x=["Recebidos", "Devolvidos"],
      y=[linha["Recebidos"], linha["Devolvidos"]],
      marker_color=cor,
      text=[linha["Recebidos"], linha["Devolvidos"]],
      textposition="outside",
      textfont_color="#EAF2FF",
    ))
  _aplicar_layout(fig, altura)
  fig.update_layout(barmode="group")
  st.plotly_chart(fig, width="stretch", config={"displaylogo": False})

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

  html = ""
  for _, linha in df_grafico.iterrows():
    faixa = linha["Faixa_Aging"]
    percentual = linha["Saldo_Retido"] / total * 100
    html += '<div class="pi-aging-row">'
    html += '<div class="pi-aging-head">'
    html += "<span>" + ROTULOS_AGING[faixa] + "</span>"
    html += "<strong>" + _formatar_percentual(percentual) + "</strong>"
    html += "</div>"
    html += '<div class="pi-aging-track">'
    html += '<div class="pi-aging-fill" style="width: '
    html += f"{percentual:.1f}%"
    html += "; background: " + CORES_AGING[faixa] + ';"></div>'
    html += "</div>"
    html += "</div>"
  st.markdown(html, unsafe_allow_html=True)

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
  st.plotly_chart(fig, width="stretch", config={"displaylogo": False})
