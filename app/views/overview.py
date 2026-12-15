import streamlit as st
import plotly.express as px
from app.components.kpi_cards import render_kpi_cards
from app.components.tables import render_tabela_rastreamento

# 📊 PAGE — Visão Executiva
def render(df_filtrado) -> None:
  """Renderiza a Visão Executiva"""
  render_kpi_cards(df_filtrado)
  col1, col2, col3 = st.columns([2, 1.2, 1.2])  # 📈 LINHA 1 — Movimentação + Ranking + PBR x CHEP
  
  with col1:
    st.markdown('<div class="pi-card">', unsafe_allow_html=True)
    st.markdown("### 📈 Movimentação de Paletes")
    st.caption("Entradas x Devoluções ao longo do período")
    df_mov = (
      df_filtrado.groupby("Data_Entrada")
      .agg(Entradas=("Qtd_Recebida", "sum"), Devolucoes=("Qtd_Devolvida", "sum"))
      .reset_index()
    )
    
    if not df_mov.empty:
      fig_mov = px.line(
        df_mov, x="Data_Entrada", y=["Entradas", "Devolucoes"],
        markers=True,
        color_discrete_map={"Entradas": "#19A7FF", "Devolucoes": "#27D978"}
      )
      fig_mov.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#FAFAFA"), showlegend=True,
        margin=dict(t=10, b=10, l=10, r=10), height=280
      )
      st.plotly_chart(fig_mov, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)

  with col2:
    st.markdown('<div class="pi-card">', unsafe_allow_html=True)
    st.markdown("### 🏆 Ranking de Retenção")
    st.caption("Fornecedores com maior saldo retido")
    df_rank = (
      df_filtrado.groupby("Fornecedor")["Saldo_Retido"]
      .sum().reset_index().sort_values("Saldo_Retido", ascending=True)
    )
    
    if not df_rank.empty:
      fig_rank = px.bar(
        df_rank, x="Saldo_Retido", y="Fornecedor", orientation="h",
        color="Fornecedor",
        color_discrete_map={
          "【entity-Ambev¦canonical_name=Ambev】": "#FF8500", "【entity-Coca-Cola¦canonical_name=Coca-Cola】": "#19A7FF",
          "【entity-Nestle¦canonical_name=Nestle】": "#8A48F5", "【entity-Unilever¦canonical_name=Unilever】": "#27D978"
        }
      )
      
      fig_rank.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#FAFAFA"), showlegend=False,
        margin=dict(t=10, b=10, l=10, r=10), height=280
      )
      st.plotly_chart(fig_rank, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)

  with col3:
    st.markdown('<div class="pi-card">', unsafe_allow_html=True)
    st.markdown("### ⇄ PBR x CHEP")
    st.caption("Comparativo de movimentações")
    df_pbr = (
      df_filtrado.groupby("Tipo_Palete")
      .agg(Recebidos=("Qtd_Recebida", "sum"), Devolvidos=("Qtd_Devolvida", "sum"))
      .reset_index()
    )
    if not df_pbr.empty:
      fig_pbr = px.bar(
        df_pbr, x="Tipo_Palete", y=["Recebidos", "Devolvidos"], barmode="group",
        color_discrete_map={"Recebidos": "#19A7FF", "Devolvidos": "#FF8500"}
      )
      fig_pbr.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#FAFAFA"),
        margin=dict(t=10, b=10, l=10, r=10), height=280
      )
      st.plotly_chart(fig_pbr, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)

  col4, col5, col6, col7 = st.columns(4)  # 📦 LINHA 2 — Composição + Aging + Financeiro + Acuracidade

  with col4:
    st.markdown('<div class="pi-card">', unsafe_allow_html=True)
    st.markdown("### 🍩 Composição do Estoque")
    df_comp = (
      df_filtrado.groupby("Tipo_Palete")["Saldo_Retido"].sum().reset_index()
    )
    df_comp = df_comp[df_comp["Saldo_Retido"] > 0]
    if not df_comp.empty:
      fig_comp = px.pie(
        df_comp, values="Saldo_Retido", names="Tipo_Palete", hole=0.6,
        color_discrete_map={"PBR": "#19A7FF", "CHEP": "#FF8500"}
      )
      fig_comp.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#FAFAFA"), showlegend=True,
        margin=dict(t=10, b=10, l=10, r=10), height=220
      )
      st.plotly_chart(fig_comp, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)

  with col5:
    st.markdown('<div class="pi-card">', unsafe_allow_html=True)
    st.markdown("### ⏳ Aging de Pendências")
    df_aging = (
      df_filtrado[df_filtrado["Saldo_Retido"] > 0]
      .groupby("Faixa_Aging")["Saldo_Retido"].sum().reset_index()
    )
    if not df_aging.empty:
      fig_aging = px.bar(
        df_aging, x="Saldo_Retido", y="Faixa_Aging", orientation="h",
        color="Faixa_Aging",
        color_discrete_map={
          "0-7 dias": "#27D978", "8-15 dias": "#19A7FF",
          "16-30 dias": "#FF8500", "30+ dias": "#EF4444"
        }
      )
      fig_aging.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#FAFAFA"), showlegend=False,
        margin=dict(t=10, b=10, l=10, r=10), height=220
      )
      st.plotly_chart(fig_aging, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)

  with col6:
    st.markdown('<div class="pi-card">', unsafe_allow_html=True)
    st.markdown("### 💰 Exposição Financeira")
    st.caption("Valor estimado de pendências")
    valor_total = df_filtrado["Valor_Retido"].sum() if "Valor_Retido" in df_filtrado.columns else 0
    st.markdown(f'<div class="pi-big-number">R$ {valor_total:,.2f}</div>', unsafe_allow_html=True)
    df_fin = (
      df_filtrado.groupby("Data_Entrada")["Valor_Retido"].sum().reset_index()
      if "Valor_Retido" in df_filtrado.columns else None
    )
    if df_fin is not None and not df_fin.empty:
      fig_fin = px.area(df_fin, x="Data_Entrada", y="Valor_Retido")
      fig_fin.update_traces(line_color="#19A7FF", fillcolor="rgba(25,167,255,0.2)")
      fig_fin.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#FAFAFA"), showlegend=False,
        margin=dict(t=10, b=10, l=10, r=10), height=150
      )
      st.plotly_chart(fig_fin, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)

  with col7:
    st.markdown('<div class="pi-card">', unsafe_allow_html=True)
    st.markdown("### 🎯 Acuracidade")
    st.caption("Físico x Sistêmico")
    total_rec = df_filtrado["Qtd_Recebida"].sum()
    total_dev = df_filtrado["Qtd_Devolvida"].sum()
    taxa = (total_dev / total_rec * 100) if total_rec > 0 else 0
    st.markdown(f'<div class="pi-big-number">{taxa:.1f}%</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="pi-card-sub">Diferença: {100 - taxa:.1f}%</div>', unsafe_allow_html=True)
    st.success("Dentro do padrão" if taxa >= 80 else "Atenção — abaixo do padrão")
    st.markdown("</div>", unsafe_allow_html=True)

  st.markdown('<div class="pi-card">', unsafe_allow_html=True)  # 📋 LINHA 3 — Rastreabilidade
  render_tabela_rastreamento(df_filtrado)
  st.markdown("</div>", unsafe_allow_html=True)
