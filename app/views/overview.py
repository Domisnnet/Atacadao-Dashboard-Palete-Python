import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from app.components.charts import (
  CORES_TIPOS,
  _aplicar_layout,
  render_aging,
  render_comparativo_paletes,
  render_movimentacao
)
from app.components.kpi_cards import render_kpi_cards
from app.components.tables import render_tabela_rastreamento

def _formatar_moeda(valor: float) -> str:
  """Formata valor monetário no padrão brasileiro."""
  return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def _titulo_card(icone: str, titulo: str, subtitulo: str = "") -> None:
  """Renderiza o título do card com ícone, no padrão do Conceito."""
  titulo_html = ""
  titulo_html += '<div class="pi-card-title">'
  titulo_html += '<span class="pi-card-title-icon">' + icone + "</span>"
  titulo_html += "<span>" + titulo + "</span>"
  titulo_html += "</div>"
  if subtitulo:
    titulo_html += '<div class="pi-card-sub">' + subtitulo + "</div>"
  st.markdown(titulo_html, unsafe_allow_html=True)

def render(df_filtrado) -> None:
  """Renderiza a visão executiva consolidada do PALLET INTELLIGENCE."""
  # 📊 KPI — Indicadores principais
  render_kpi_cards(df_filtrado)

  # 📈 ROW ONE — Movimentação, ranking e comparativo de paletes
  col_mov, col_rank, col_tipo = st.columns([2, 1.2, 1.2])
  with col_mov:
    with st.container(border=True):
      _titulo_card("📈", "Movimentação de Paletes", "Entradas x devoluções ao longo do período")
      render_movimentacao(df_filtrado, altura=280)

  with col_rank:
    with st.container(border=True):
      _titulo_card("🏆", "Ranking de Retenção", "Fornecedores com maior saldo retido")
      df_rank = (
        df_filtrado.groupby("Fornecedor", dropna=False)["Saldo_Retido"]
        .sum()
        .reset_index()
      )
      df_rank = df_rank[df_rank["Saldo_Retido"] > 0]
      df_rank = df_rank.nlargest(5, "Saldo_Retido").sort_values("Saldo_Retido")
      if df_rank.empty:
        st.info("Não há saldo retido.")
      else:
        fig_rank = px.bar(
          df_rank,
          x="Saldo_Retido",
          y="Fornecedor",
          orientation="h",
          text="Saldo_Retido"
        )
        fig_rank.update_traces(
          marker_color="#FF8500",
          textposition="outside",
          textfont_color="#EAF2FF",
          cliponaxis=False
        )
        _aplicar_layout(fig_rank, altura=280)
        fig_rank.update_layout(showlegend=False, xaxis_title=None, yaxis_title=None)
        fig_rank.update_xaxes(range=[0, float(df_rank["Saldo_Retido"].max()) * 1.22])
        st.plotly_chart(fig_rank, width="stretch", config={"displaylogo": False})

  with col_tipo:
    with st.container(border=True):
      _titulo_card("⚖️", "PBR x CHEP", "Comparativo de movimentações")
      render_comparativo_paletes(df_filtrado, altura=280)

  # 📦 ROW TWO — Composição, aging, financeiro e acuracidade
  col_comp, col_aging, col_fin, col_acur = st.columns(4)

  with col_comp:
    with st.container(border=True):
      _titulo_card("🥧", "Composição do Estoque", "Saldo retido por tipo de palete")
      df_comp = (
        df_filtrado.groupby("Tipo_Palete", dropna=False)["Saldo_Retido"]
        .sum()
        .reset_index()
      )
      df_comp = df_comp[df_comp["Saldo_Retido"] > 0]

      if df_comp.empty:
        st.info("Sem saldo pendente.")
      else:
        fig_comp = px.pie(
          df_comp,
          values="Saldo_Retido",
          names="Tipo_Palete",
          hole=0.60,
          color="Tipo_Palete",
          color_discrete_map=CORES_TIPOS
        )
        fig_comp.update_traces(textinfo="percent", textfont_color="#FFFFFF")
        _aplicar_layout(fig_comp, altura=220)
        fig_comp.update_layout(
          showlegend=True,
          legend=dict(orientation="h", y=-0.08, x=0.5, xanchor="center")
        )
        st.plotly_chart(fig_comp, width="stretch", config={"displaylogo": False})

  with col_aging:
    with st.container(border=True):
      _titulo_card("⏳", "Aging de Pendências", "Tempo de retenção do saldo")
      render_aging(df_filtrado, altura=220)

  with col_fin:
    with st.container(border=True):
      _titulo_card("💰", "Exposição Financeira CHEP", "Estimativa sobre o saldo retido CHEP")
      df_chep = df_filtrado[df_filtrado["Tipo_Palete"] == "CHEP"]
      valor_total = float(df_chep["Valor_Retido"].sum())

      valor_html = ""
      valor_html += '<div class="pi-big-number">' + _formatar_moeda(valor_total) + "</div>"
      st.markdown(valor_html, unsafe_allow_html=True)

      df_fin = (
        df_chep.groupby("Data_Entrada", dropna=True)["Valor_Retido"]
        .sum() .reset_index() .sort_values("Data_Entrada")
      )
      if not df_fin.empty:
        fig_fin = px.area(df_fin, x="Data_Entrada", y="Valor_Retido")
        fig_fin.update_traces(line_color="#19A7FF", fillcolor="rgba(25,167,255,0.2)")
        _aplicar_layout(fig_fin, altura=132)
        fig_fin.update_layout(showlegend=False, xaxis_title=None, yaxis_title=None)
        fig_fin.update_xaxes(tickformat="%d/%m", hoverformat="%d/%m/%Y")
        st.plotly_chart(fig_fin, width="stretch", config={"displaylogo": False})

  with col_acur:
    with st.container(border=True):
      _titulo_card("🎯", "Acuracidade", "Quantidade devolvida ÷ quantidade recebida")
      total_rec = int(df_filtrado["Qtd_Recebida"].sum())
      total_dev = int(df_filtrado["Qtd_Devolvida"].sum())
      taxa = (total_dev / total_rec * 100) if total_rec > 0 else 0.0
      saldo = int(df_filtrado["Saldo_Retido"].sum())
      fig_acur = go.Figure(go.Indicator(
        mode="gauge+number",
        value=taxa,
        number={"suffix": "%", "font": {"size": 30, "color": "#EAF2FF"}},
        gauge={
          "axis": {"range": [0, 100], "tickwidth": 0, "tickfont": {"size": 9, "color": "#71869F"}},
          "bar": {"color": "#27D978", "thickness": 0.72},
          "bgcolor": "rgba(65, 139, 207, 0.18)",
          "borderwidth": 0,
          "steps": [
            {"range": [0, 60], "color": "rgba(239, 68, 68, 0.20)"},
            {"range": [60, 85], "color": "rgba(255, 133, 0, 0.20)"},
            {"range": [85, 100], "color": "rgba(39, 217, 120, 0.20)"}
          ]
        }
      ))
      _aplicar_layout(fig_acur, altura=168)
      st.plotly_chart(fig_acur, width="stretch", config={"displaylogo": False})

      saldo_html = ""
      saldo_html += '<div class="pi-card-sub pi-card-sub-center">'
      saldo_html += "Saldo pendente: <strong>" + str(saldo) + " un</strong>"
      saldo_html += "</div>"
      st.markdown(saldo_html, unsafe_allow_html=True)

  # 📋 ROW THREE — Rastreabilidade resumida
  with st.container(border=True):
    _titulo_card("🔎", "Rastreabilidade", "Últimas movimentações registradas")
    render_tabela_rastreamento(df_filtrado)
