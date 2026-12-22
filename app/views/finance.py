import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def render(df: pd.DataFrame):
  if df.empty:
    st.warning("Nenhum dado encontrado com os filtros atuais.")
    return
  st.markdown("### 💰 Exposição Financeira")
  st.caption("Valor estimado dos paletes retidos (custo médio por tipo)")

  # Custo médio estimado por tipo de palete (você pode ajustar depois)
  CUSTO = { "PBR": 42.00, "CHEP": 58.00 }
  df_fin = df.copy()
  df_fin["Saldo"] = df_fin["Qtd_Recebida"] - df_fin["Qtd_Devolvida"]
  df_fin = df_fin[df_fin["Saldo"] > 0]
  df_fin["Custo_Unitario"] = df_fin["Tipo_Palete"].map(CUSTO)
  df_fin["Valor_Exposto"] = df_fin["Saldo"] * df_fin["Custo_Unitario"]
  total_exposto = df_fin["Valor_Exposto"].sum()
  total_paletes = df_fin["Saldo"].sum()

  # ==================== KPIs ====================
  col1, col2, col3, col4 = st.columns(4)
  with col1:
    st.metric("Valor Total Exposto", f"R$ {total_exposto:,.2f}")
  with col2:
    st.metric("Paletes Retidos", f"{int(total_paletes):,}")
  with col3:
    st.metric("Custo Médio Ponderado", f"R$ {(total_exposto/total_paletes if total_paletes else 0):.2f}")
  with col4:
    chep_exp = df_fin[df_fin["Tipo_Palete"] == "CHEP"]["Valor_Exposto"].sum()
    st.metric("Exposição CHEP", f"R$ {chep_exp:,.2f}")
  st.markdown("---")

  # ==================== GRÁFICOS ====================
  col_a, col_b = st.columns(2)
  with col_a:
    with st.container(border=True):
      st.markdown("#### 💸 Exposição por Fornecedor")
      forn = df_fin.groupby("Fornecedor")["Valor_Exposto"].sum().sort_values(ascending=True).reset_index()
      fig = px.bar(
        forn,
        x="Valor_Exposto",
        y="Fornecedor",
        orientation="h",
        color="Valor_Exposto",
        color_continuous_scale=["#FF8500", "#EF4444"],
        text=forn["Valor_Exposto"].apply(lambda x: f"R$ {x:,.0f}")
      )
      fig.update_traces(textposition="outside")
      fig.update_layout(
        template="plotly_dark",
        height=340,
        margin=dict(l=10, r=60, t=30, b=10),
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        coloraxis_showscale=False
      )
      st.plotly_chart(fig, use_container_width=True)

  with col_b:
    with st.container(border=True):
      st.markdown("#### 🧩 Exposição por Tipo de Palete")
      tipo = df_fin.groupby("Tipo_Palete")["Valor_Exposto"].sum().reset_index()
      fig = px.pie(
        tipo,
        values="Valor_Exposto",
        names="Tipo_Palete",
        hole=0.55,
        color_discrete_sequence=["#19A7FF", "#FF8500"]
      )
      fig.update_layout(
        template="plotly_dark",
        height=340,
        margin=dict(l=10, r=10, t=30, b=10),
        paper_bgcolor="rgba(0,0,0,0)"
      )
      st.plotly_chart(fig, use_container_width=True)

  # ==================== TABELA ====================
  st.markdown("<br>", unsafe_allow_html=True)
  with st.container(border=True):
    st.markdown("#### 📋 Detalhamento Financeiro")
    st.dataframe(
      df_fin[[
        "NF_Entrada", "Fornecedor", "Tipo_Palete", "Saldo",
        "Custo_Unitario", "Valor_Exposto"
      ]].sort_values("Valor_Exposto", ascending=False).rename(columns={
        "NF_Entrada": "NF Entrada",
        "Tipo_Palete": "Tipo",
        "Saldo": "Paletes Retidos",
        "Custo_Unitario": "Custo Unitário",
        "Valor_Exposto": "Valor Exposto (R$)"
      })
    , use_container_width=True, hide_index=True)