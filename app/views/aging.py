from datetime import datetime
import pandas as pd
import plotly.express as px
import streamlit as st

FAIXAS = ["0-7 dias", "8-15 dias", "16-30 dias", "+30 dias"]
CORES_FAIXAS = {
  "0-7 dias": "#27D978",
  "8-15 dias": "#19A7FF",
  "16-30 dias": "#FF8500",
  "+30 dias": "#EF4444"
}

def render(df: pd.DataFrame) -> None:
  """Renderiza a página de aging das pendências de paletes."""
  if df.empty:
    st.warning("Nenhum dado encontrado com os filtros atuais.")
    return
  st.markdown("### Aging de Pendências")
  st.caption("Tempo de retenção dos paletes ainda não devolvidos")
  df_aging = df[df["Qtd_Recebida"] > df["Qtd_Devolvida"]].copy()
  if df_aging.empty:
    st.success("Nenhuma pendência encontrada no período filtrado.")
    return
  df_aging["Data_Entrada"] = pd.to_datetime(df_aging["Data_Entrada"])
  df_aging["Dias"] = (datetime.now() - df_aging["Data_Entrada"]).dt.days
  df_aging["Saldo"] = df_aging["Qtd_Recebida"] - df_aging["Qtd_Devolvida"]
  df_aging["Faixa"] = pd.cut(df_aging["Dias"], bins=[-1, 7, 15, 30, float("inf")], labels=FAIXAS)

  col1, col2, col3, col4 = st.columns(4)
  with col1:
    st.metric("Total Pendente", f"{int(df_aging['Saldo'].sum()):,}")
  with col2:
    st.metric("NFs com Pendência", df_aging["NF_Entrada"].nunique())
  with col3:
    st.metric("Média de Dias", f"{df_aging['Dias'].mean():.0f} dias")
  with col4:
    critico = df_aging.loc[df_aging["Faixa"] == "+30 dias", "Saldo"].sum()
    st.metric("Crítico (+30 dias)", f"{int(critico):,}")
  st.markdown("---")

  col_a, col_b = st.columns(2)
  with col_a:
    with st.container(border=True):
      st.markdown("#### Distribuição por Faixa de Aging")
      aging_resumo = (
        df_aging.groupby("Faixa", observed=True)["Saldo"]
        .sum() .reindex(FAIXAS, fill_value=0) .reset_index()
      )
      fig = px.bar(
        aging_resumo,
        x="Faixa",
        y="Saldo",
        color="Faixa",
        color_discrete_map=CORES_FAIXAS,
        text="Saldo"
      )
      fig.update_traces(textposition="outside")
      fig.update_layout(
        template="plotly_dark",
        height=300,
        margin=dict(l=10, r=10, t=30, b=10),
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="#1e293b")
      )
      st.plotly_chart(fig, use_container_width=True)

  with col_b:
    with st.container(border=True):
      st.markdown("#### Pendências por Fornecedor")
      forn = (
        df_aging.groupby("Fornecedor")["Saldo"]
        .sum() .sort_values(ascending=True) .reset_index()
      )
      fig = px.bar(
        forn,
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
        height=300,
        margin=dict(l=10, r=40, t=30, b=10),
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        coloraxis_showscale=False
      )
      st.plotly_chart(fig, use_container_width=True)

  with st.container(border=True):
    st.markdown("#### Detalhamento das Pendências")
    detalhamento = (
      df_aging[[
        "NF_Entrada",
        "Fornecedor",
        "Data_Entrada",
        "Tipo_Palete",
        "Qtd_Recebida",
        "Qtd_Devolvida",
        "Saldo",
        "Dias",
        "Faixa"
      ]]
      .sort_values("Dias", ascending=False)
      .rename(columns={
        "NF_Entrada": "NF Entrada",
        "Data_Entrada": "Data Entrada",
        "Tipo_Palete": "Tipo",
        "Qtd_Recebida": "Recebido",
        "Qtd_Devolvida": "Devolvido",
        "Saldo": "Saldo",
        "Dias": "Dias em Aberto",
        "Faixa": "Faixa Aging"
      })
    )
    st.dataframe(
      detalhamento,
      use_container_width=True,
      hide_index=True,
      height=260,
      column_config={ "Data Entrada": st.column_config.DateColumn(format="DD/MM/YYYY") }
    )
