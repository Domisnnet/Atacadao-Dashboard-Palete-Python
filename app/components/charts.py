import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

CORES_FORNECEDORES = {
  "【entity-Ambev¦canonical_name=Ambev】": "#FF8500",
  "【entity-Coca-Cola¦canonical_name=Coca-Cola】": "#19A7FF",
  "Rancheiro": "#8A48F5",
  "Nestlé": "#8A48F5",
  "【entity-Unilever¦canonical_name=Unilever】": "#27D978",
}

CORES_AGING = {
  "0-7 dias": "#27D978",
  "8-15 dias": "#19A7FF",
  "16-30 dias": "#FF8500",
  "30+ dias": "#EF4444",
}

ORDEM_AGING = ["0-7 dias", "8-15 dias", "16-30 dias", "30+ dias"]
ROTULOS_AGING = {
  "0-7 dias": "0 – 7 dias",
  "8-15 dias": "8 – 15 dias",
  "16-30 dias": "16 – 30 dias",
  "30+ dias": "+ 30 dias",
}

def _aplicar_layout(fig, altura: int = 280):
  fig.update_layout(
    template="plotly_dark",
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#EAF2FF", size=12),
    margin=dict(t=30, b=10, l=10, r=10),
    height=altura,
    legend_title_text="",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5, font=dict(size=11)),
    xaxis=dict(showgrid=False, zeroline=False, title=""),
    yaxis=dict(showgrid=True, gridcolor="rgba(65,139,207,0.18)", zeroline=False, title="")
  )
  return fig

def _formatar_percentual(valor: float) -> str: return f"{valor:.1f}%".replace(".", ",")

def _formatar_inteiro(valor: float) -> str: return f"{int(valor):,}".replace(",", ".")

def render_movimentacao(df_filtrado, altura: int = 200) -> None:
  """Entradas x devoluções, com totais em caixas à direita, como no Conceito."""
  df_grafico = (
    df_filtrado.dropna(subset=["Data_Entrada"])
    .groupby("Data_Entrada")
    .agg(Entradas=("Qtd_Recebida", "sum"), Devolucoes=("Qtd_Devolvida", "sum"))
    .reset_index() .sort_values("Data_Entrada")
  )
  if df_grafico.empty:
    st.info("Não há movimentações com data válida para o período filtrado.")
    return
  total_entradas = _formatar_inteiro(df_grafico["Entradas"].sum())
  total_devolucoes = _formatar_inteiro(df_grafico["Devolucoes"].sum())

  fig = go.Figure()

  fig.add_trace(go.Scatter(
    x=df_grafico["Data_Entrada"], y=df_grafico["Entradas"],
    name="Entradas (PBR + CHEP)", mode="lines",
    line=dict(color="#19A7FF", width=2.5),
    fill="tozeroy", fillcolor="rgba(25,167,255,0.18)",
  ))

  fig.add_trace(go.Scatter(
    x=df_grafico["Data_Entrada"], y=df_grafico["Devolucoes"],
    name="Devoluções", mode="lines",
    line=dict(color="#27D978", width=2.5),
    fill="tozeroy", fillcolor="rgba(39,217,120,0.14)",
  ))

  _aplicar_layout(fig, altura)
  fig.update_layout(margin=dict(t=30, b=10, l=10, r=118))
  fig.update_xaxes(
    tickformat="%d/%m", hoverformat="%d/%m/%Y",
    dtick=7 * 24 * 60 * 60 * 1000
  )

  fig.add_annotation(
    xref="paper", yref="paper", x=1.02, y=0.82,
    xanchor="left", yanchor="middle", showarrow=False,
    text="<b>" + total_entradas + "</b><br>Entradas",
    font=dict(color="#19A7FF", size=15),
    bgcolor="rgba(25,167,255,0.10)",
    bordercolor="rgba(25,167,255,0.45)", borderwidth=1, borderpad=8,
  )
  
  fig.add_annotation(
    xref="paper", yref="paper", x=1.02, y=0.38,
    xanchor="left", yanchor="middle", showarrow=False,
    text="<b>" + total_devolucoes + "</b><br>Devoluções",
    font=dict(color="#27D978", size=15),
    bgcolor="rgba(39,217,120,0.10)",
    bordercolor="rgba(39,217,120,0.45)", borderwidth=1, borderpad=8,
  )
  st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

def render_ranking_retencao(df_filtrado, altura: int = 200) -> None:
  """Ranking de retenção com maior saldo no topo."""
  df_rank = (df_filtrado.groupby("Fornecedor", dropna=False)["Saldo_Retido"] .sum() .reset_index())
  df_rank = df_rank[df_rank["Saldo_Retido"] > 0]
  if df_rank.empty:
    st.info("Não há saldo retido para os filtros selecionados.")
    return
  df_rank = df_rank.nlargest(4, "Saldo_Retido")
  total = df_rank["Saldo_Retido"].sum()
  df_rank["Percentual"] = df_rank["Saldo_Retido"] / total * 100
  df_rank = df_rank.sort_values("Saldo_Retido", ascending=True)
  
  fig = px.bar(
    df_rank,
    x="Saldo_Retido",
    y="Fornecedor",
    orientation="h",
    color="Fornecedor",
    color_discrete_map=CORES_FORNECEDORES,
    text=df_rank["Percentual"].map(_formatar_percentual),
  )
  
  fig.update_traces(textposition="outside", textfont_color="#EAF2FF", cliponaxis=False,)
  _aplicar_layout(fig, altura)
  
  fig.update_layout(
    showlegend=False,
    margin=dict(t=6, b=6, l=6, r=6),
    xaxis=dict(showgrid=False, showticklabels=False, zeroline=False, title=""),
    yaxis=dict(showgrid=False, zeroline=False, title="")
  )
  
  fig.update_xaxes(range=[0, float(df_rank["Saldo_Retido"].max()) * 1.32])
  st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

def render_comparativo_paletes(df_filtrado, altura: int = 200) -> None:
  """PBR x CHEP agrupado por Recebidos/Devolvidos, como no Conceito."""
  df_grafico = (
    df_filtrado.groupby("Tipo_Palete", dropna=False)
    .agg(Recebidos=("Qtd_Recebida", "sum"), Devolvidos=("Qtd_Devolvida", "sum"))
    .reset_index()
  )
  if df_grafico.empty:
    st.info("Não há movimentações para os filtros selecionados.")
    return
  cores = {"PBR": "#19A7FF", "CHEP": "#FF8500"}
  
  fig = go.Figure()
  for _, linha in df_grafico.iterrows():
    tipo = str(linha["Tipo_Palete"])
    valores = [linha["Recebidos"], linha["Devolvidos"]]
    fig.add_trace(go.Bar(
      name=tipo,
      x=["Recebidos", "Devolvidos"],
      y=valores,
      marker_color=cores.get(tipo, "#8A48F5"),
      text=[_formatar_inteiro(valor) for valor in valores],
      textposition="outside",
      textfont_color="#EAF2FF",
      cliponaxis=False,
    ))
    
  _aplicar_layout(fig, altura)
  maior = float(max(df_grafico["Recebidos"].max(), df_grafico["Devolvidos"].max()))
  fig.update_layout(barmode="group", bargap=0.35, bargroupgap=0.12)
  fig.update_yaxes(range=[0, maior * 1.20])
  st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

def render_composicao_estoque(df_filtrado, altura: int = 150) -> None:
  """Donut PBR x CHEP com percentual dominante no centro."""
  df_grafico = (df_filtrado.groupby("Tipo_Palete", dropna=False)["Qtd_Recebida"] .sum().reset_index())
  total = df_grafico["Qtd_Recebida"].sum()
  if total <= 0:
    st.info("Não há estoque para os filtros selecionados.")
    return
  
  df_grafico["Percentual"] = df_grafico["Qtd_Recebida"] / total * 100
  dominante = df_grafico.loc[df_grafico["Percentual"].idxmax()]
  cores = {"PBR": "#19A7FF", "CHEP": "#FF8500"}

  fig = go.Figure(go.Pie(
    labels=df_grafico["Tipo_Palete"],
    values=df_grafico["Qtd_Recebida"],
    hole=0.68,
    marker=dict(
      colors=[cores.get(str(tipo), "#8A48F5") for tipo in df_grafico["Tipo_Palete"]],
      line=dict(color="#061426", width=2),
    ), textinfo="none", sort=False
  ))
  
  _aplicar_layout(fig, altura)
  fig.update_layout(
    showlegend=True,
    margin=dict(t=6, b=6, l=6, r=6),
    legend=dict(orientation="v", y=0.5, x=1.02, font=dict(size=12)),
    annotations=[dict(
      text="<b>" + _formatar_percentual(float(dominante["Percentual"])) + "</b><br>"
      + str(dominante["Tipo_Palete"]),
      x=0.38, y=0.5, showarrow=False,
      font=dict(color="#EAF2FF", size=15),
    )]
  )
  st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

def render_aging(df_filtrado, altura: int = 220) -> None:
  """Aging em 4 faixas, barra de progresso e percentual, como no Conceito."""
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

def render_exposicao(df_filtrado, altura: int = 64) -> None:
  """Sparkline da exposição financeira ao longo do período."""
  df_grafico = (
    df_filtrado.dropna(subset=["Data_Entrada"])
    .groupby("Data_Entrada")["Saldo_Retido"]
    .sum().reset_index().sort_values("Data_Entrada")
  )
  if df_grafico.empty:
    return
  fig = go.Figure(go.Scatter(
    x=df_grafico["Data_Entrada"],
    y=df_grafico["Saldo_Retido"] * 45,
    mode="lines",
    line=dict(color="#FF8500", width=2.5),
    fill="tozeroy",
    fillcolor="rgba(255,133,0,0.16)",
  ))
  
  fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    height=altura,
    margin=dict(t=4, b=4, l=4, r=4),
    showlegend=False,
    xaxis=dict(visible=False),
    yaxis=dict(visible=False),
  )
  st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

def render_acuracidade(percentual: float = 98.7, altura: int = 150) -> None:
  """Anel de acuracidade com percentual no centro, como no Conceito."""
  fig = go.Figure(go.Pie(
    values=[percentual, 100 - percentual],
    hole=0.74,
    marker=dict(colors=["#27D978", "rgba(65,139,207,0.22)"]),
    textinfo="none",
    sort=False,
    hoverinfo="skip",
  ))
  
  fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    height=altura,
    margin=dict(t=6, b=6, l=6, r=6),
    showlegend=False,
    annotations=[dict(
      text="<b>" + _formatar_percentual(percentual) + "</b>",
      x=0.5, y=0.5, showarrow=False, font=dict(color="#27D978", size=20)
    )]
  )
  st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

def render_saldo_por_fornecedor(df_filtrado, altura: int = 280) -> None:
  """Saldo retido por fornecedor, usado nas páginas internas."""
  df_grafico = (df_filtrado.groupby("Fornecedor", dropna=False)["Saldo_Retido"] .sum().reset_index())
  df_grafico = df_grafico[df_grafico["Saldo_Retido"] > 0]
  if df_grafico.empty:
    st.info("Não há saldo retido para os filtros selecionados.")
    return

  fig = px.pie(
    df_grafico, values="Saldo_Retido", names="Fornecedor",
    hole=0.58, color="Fornecedor",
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
