import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def render(df: pd.DataFrame):
  if df.empty:
    st.warning("Nenhum dado encontrado com os filtros atuais.")
    return
  st.markdown("### 🏭 Análise por Fornecedor")
  st.caption("Desempenho de recebimento, devolução e retenção por fornecedor")

  # ==================== TABELA RESUMO ====================
  resumo = df.groupby("Fornecedor").agg(
    { "Qtd_Recebida": "sum", "Qtd_Devolvida": "sum", "NF_Entrada": "nunique" }
  ).reset_index()
  resumo["Saldo"] = resumo["Qtd_Recebida"] - resumo["Qtd_Devolvida"]
  resumo["Taxa_Devolucao"] = (resumo["Qtd_Devolvida"] / resumo["Qtd_Recebida"] * 100).round(1)
  resumo = resumo.sort_values("Saldo", ascending=False)

  # KPIs rápidos do maior saldo
  maior_saldo = resumo.iloc[0]
  col1, col2, col3, col4 = st.columns(4)
  with col1: st.metric("Fornecedor com Maior Saldo", maior_saldo["Fornecedor"])
  with col2: st.metric("Saldo Retido", f"{int(maior_saldo['Saldo']):,}")
  with col3: st.metric("Taxa de Devolução", f"{maior_saldo['Taxa_Devolucao']}%")
  with col4: st.metric("NFs Processadas", int(maior_saldo["NF_Entrada"]))

  st.markdown("---")

  # ==================== GRÁFICOS ====================
  col_a, col_b = st.columns(2)
  with col_a:
    with st.container(border=True):
      st.markdown("#### 📊 Volume Recebido x Devolvido")
      fig = go.Figure()
      fig.add_trace(go.Bar(
        name="Recebido",
        x=resumo["Fornecedor"],
        y=resumo["Qtd_Recebida"],
        marker_color="#19A7FF",
        text=resumo["Qtd_Recebida"],
        textposition="auto"
      ))
      fig.add_trace(go.Bar(
        name="Devolvido",
        x=resumo["Fornecedor"],
        y=resumo["Qtd_Devolvida"],
        marker_color="#27D978",
        text=resumo["Qtd_Devolvida"],
        textposition="auto"
      ))
      fig.update_layout(
        barmode="group",
        template="plotly_dark",
        height=340,
        margin=dict(l=10, r=10, t=30, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", y=1.12),
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="#1e293b")
      )
      st.plotly_chart(fig, use_container_width=True)

  with col_b:
    with st.container(border=True):
      st.markdown("#### 🏆 Ranking de Saldo Retido")
      fig = px.bar(
        resumo.sort_values("Saldo"),
        x="Saldo",
        y="Fornecedor",
        orientation="h",
        color="Saldo",
        color_continuous_scale=["#FF8500", "#EF4444"],
        text="Saldo"
      )
      fig.update_traces(textposition="outside")
      fig.update_layout(
        template="plotly_dark",
        height=340,
        margin=dict(l=10, r=40, t=30, b=10),
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=False),
        coloraxis_showscale=False
      )
      st.plotly_chart(fig, use_container_width=True)

  # ==================== TABELA DETALHADA ====================
  st.markdown("<br>", unsafe_allow_html=True)
  with st.container(border=True):
    st.markdown("#### 📋 Resumo por Fornecedor")
    st.dataframe( resumo.rename(columns={
      "Fornecedor": "Fornecedor",
      "Qtd_Recebida": "Recebido",
      "Qtd_Devolvida": "Devolvido",
      "Saldo": "Saldo Retido",
      "Taxa_Devolucao": "Taxa Devolução (%)",
      "NF_Entrada": "Qtd NFs"
    })
    , use_container_width=True, hide_index=True)