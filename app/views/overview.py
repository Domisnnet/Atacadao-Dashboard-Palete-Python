import plotly.express as px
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
  return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def render(df_filtrado) -> None:
  """Renderiza a visão executiva consolidada do PALLET INTELLIGENCE."""
  # 📊 KPI — Indicadores principais
  render_kpi_cards(df_filtrado)

  # 📈 ROW ONE — Movimentação, ranking e comparativo de paletes
  col_mov, col_rank, col_tipo = st.columns([2, 1.2, 1.2])
  with col_mov:
    with st.container(border=True):
      st.markdown("### Movimentação de Paletes")
      st.caption("Entradas x devoluções ao longo do período")
      render_movimentacao(df_filtrado, altura=280)

  with col_rank:
    with st.container(border=True):
      st.markdown("### Ranking de Retenção")
      st.caption("Fornecedores com maior saldo retido")
      df_rank = (
        df_filtrado.groupby("Fornecedor", dropna=False)["Saldo_Retido"] .sum() .reset_index()
      )
      df_rank = df_rank[df_rank["Saldo_Retido"] > 0]
      df_rank = df_rank.nlargest(5, "Saldo_Retido").sort_values("Saldo_Retido")
      if df_rank.empty: st.info("Não há saldo retido.")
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
          textfont_color="#EAF2FF"
        )
        _aplicar_layout(fig_rank, altura=280)
        fig_rank.update_layout(showlegend=False, xaxis_title=None, yaxis_title=None)
        st.plotly_chart(fig_rank, width="stretch", config={"displaylogo": False})

  with col_tipo:
    with st.container(border=True):
      st.markdown("### PBR x CHEP")
      st.caption("Comparativo de movimentações")
      render_comparativo_paletes(df_filtrado, altura=280)

  # 📦 ROW TWO — Composição, aging, financeiro e acuracidade
  col_comp, col_aging, col_fin, col_acur = st.columns(4)
  with col_comp:
    with st.container(border=True):
      st.markdown("### Composição do Estoque")
      df_comp = (
        df_filtrado.groupby("Tipo_Palete", dropna=False)["Saldo_Retido"] .sum() .reset_index()
      )
      df_comp = df_comp[df_comp["Saldo_Retido"] > 0]
      if df_comp.empty: st.info("Sem saldo pendente.")
      else:
        fig_comp = px.pie(
          df_comp,
          values="Saldo_Retido",
          names="Tipo_Palete",
          hole=0.60,
          color="Tipo_Palete",
          color_discrete_map=CORES_TIPOS
        )
        _aplicar_layout(fig_comp, altura=220)
        fig_comp.update_layout(showlegend=True, legend=dict(orientation="h", y=-0.12))
        st.plotly_chart(fig_comp, width="stretch", config={"displaylogo": False})

  with col_aging:
    with st.container(border=True):
      st.markdown("### Aging de Pendências")
      render_aging(df_filtrado, altura=220)

  with col_fin:
    with st.container(border=True):
      st.markdown("### Exposição Financeira CHEP")
      st.caption("Estimativa sobre o saldo retido CHEP")
      df_chep = df_filtrado[df_filtrado["Tipo_Palete"] == "CHEP"]
      valor_total = float(df_chep["Valor_Retido"].sum())
      st.markdown(
        '<div class="pi-big-number">' + _formatar_moeda(valor_total) + "</div>",
        unsafe_allow_html=True,
      )
      df_fin = (
        df_chep.groupby("Data_Entrada", dropna=True)["Valor_Retido"]
        .sum()
        .reset_index()
        .sort_values("Data_Entrada")
      )
      if not df_fin.empty:
        fig_fin = px.area(df_fin, x="Data_Entrada", y="Valor_Retido")
        fig_fin.update_traces(line_color="#19A7FF", fillcolor="rgba(25,167,255,0.2)")
        _aplicar_layout(fig_fin, altura=150)
        st.plotly_chart(fig_fin, width="stretch", config={"displaylogo": False})

  with col_acur:
    with st.container(border=True):
      st.markdown("### Acuracidade")
      st.caption("Quantidade devolvida ÷ quantidade recebida")
      total_rec = int(df_filtrado["Qtd_Recebida"].sum())
      total_dev = int(df_filtrado["Qtd_Devolvida"].sum())
      taxa = (total_dev / total_rec * 100) if total_rec > 0 else 0.0
      taxa_formatada = f"{taxa:.1f}%".replace(".", ",")
      st.markdown(
        '<div class="pi-big-number">' + taxa_formatada + "</div>" , unsafe_allow_html=True
      )
      saldo = int(df_filtrado["Saldo_Retido"].sum())
      st.markdown(
        '<div class="pi-card-sub">Saldo pendente: ' + str(saldo) + " un</div>" , unsafe_allow_html=True
      )

  # 📋 ROW THREE — Rastreabilidade resumida
  with st.container(border=True): render_tabela_rastreamento(df_filtrado)
