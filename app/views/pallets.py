import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def render(df: pd.DataFrame):
  if df.empty:
    st.warning("Nenhum dado encontrado com os filtros atuais.")
    return
  st.markdown("### 🔄 Comparativo PBR x CHEP")
  st.caption("Análise de volume, devolução e retenção por tipo de palete")

  # ==================== RESUMO ====================
  resumo = df.groupby("Tipo_Palete").agg(
    { "Qtd_Recebida": "sum", "Qtd_Devolvida": "sum", "NF_Entrada": "nunique" }
  ).reset_index()
  resumo["Saldo"] = resumo["Qtd_Recebida"] - resumo["Qtd_Devolvida"]
  resumo["Taxa_Devolucao"] = (resumo["Qtd_Devolvida"] / resumo["Qtd_Recebida"] * 100).round(1)
  col1, col2, col3, col4 = st.columns(4)
  for i, row in resumo.iterrows():
    with col1 if i == 0 else col2:
      st.metric(f"{row['Tipo_Palete']} - Recebido", f"{int(row['Qtd_Recebida']):,}")
    with col3 if i == 0 else col4:
      st.metric(f"{row['Tipo_Palete']} - Saldo", f"{int(row['Saldo']):,}")
  st.markdown("---")

  # ==================== GRÁFICOS ====================
  col_a, col_b = st.columns(2)
  with col_a:
    with st.container(border=True):
      st.markdown("#### 📊 Volume por Tipo de Palete")
      fig = go.Figure()
      fig.add_trace(go.Bar(
        name="Recebido",
        x=resumo["Tipo_Palete"],
        y=resumo["Qtd_Recebida"],
        marker_color="#19A7FF",
        text=resumo["Qtd_Recebida"],
        textposition="auto"
      ))
      fig.add_trace(go.Bar(
        name="Devolvido",
        x=resumo["Tipo_Palete"],
        y=resumo["Qtd_Devolvida"],
        marker_color="#FF8500",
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
      st.markdown("#### 🥧 Participação no Volume Total")
      fig = px.pie(
        resumo,
        values="Qtd_Recebida",
        names="Tipo_Palete",
        hole=0.55,
        color_discrete_sequence=["#19A7FF", "#FF8500"]
      )
      fig.update_layout(
        template="plotly_dark",
        height=340,
        margin=dict(l=10, r=10, t=30, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        showlegend=True
      )
      st.plotly_chart(fig, use_container_width=True)

  # ==================== TABELA ====================
  st.markdown("<br>", unsafe_allow_html=True)
  with st.container(border=True):
    st.markdown("#### 📋 Resumo PBR x CHEP")
    st.dataframe(
      resumo.rename(columns={
        "Tipo_Palete": "Tipo de Palete",
        "Qtd_Recebida": "Recebido",
        "Qtd_Devolvida": "Devolvido",
        "Saldo": "Saldo Retido",
        "Taxa_Devolucao": "Taxa Devolução (%)",
        "NF_Entrada": "Qtd NFs"
      })
    , use_container_width=True, hide_index=True)