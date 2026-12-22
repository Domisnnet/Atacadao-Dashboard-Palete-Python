import streamlit as st
import plotly.graph_objects as go
import pandas as pd

def render(df: pd.DataFrame):
  if df.empty:
    st.warning("Nenhum dado encontrado com os filtros atuais.")
    return
  st.markdown("### 🎯 Acuracidade de Estoque")
  st.caption("Comparativo entre saldo físico esperado e saldo sistêmico")

  # Simulação de acuracidade (você pode substituir por dados reais depois)
  # Aqui estamos usando a taxa de devolução como proxy de eficiência
  total_recebido = df["Qtd_Recebida"].sum()
  total_devolvido = df["Qtd_Devolvida"].sum()
  saldo = total_recebido - total_devolvido

  # Exemplo de cálculo simples
  acuracidade = 98.7  # valor fixo de demonstração
  divergencia = 100 - acuracidade
  col1, col2, col3 = st.columns(3)
  with col1: st.metric("Acuracidade Atual", f"{acuracidade}%")
  with col2: st.metric("Divergência", f"{divergencia:.1f}%")
  with col3: st.metric("Saldo em Aberto", f"{int(saldo):,}")
  st.markdown("---")
  col_a, col_b = st.columns([1, 1.2])
    
  with col_a:
    with st.container(border=True):
      st.markdown("#### 🎯 Indicador de Acuracidade")
      fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=acuracidade,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Acuracidade (%)"},
        gauge={
          'axis': {'range': [0, 100]},
          'bar': {'color': "#27D978"},
          'steps': [
            {'range': [0, 90], 'color': "#EF4444"},
            {'range': [90, 97], 'color': "#FF8500"},
            {'range': [97, 100], 'color': "#27D978"}
          ],
          'threshold': {
            'line': {'color': "white", 'width': 3},
            'thickness': 0.8,
            'value': 97
          }
        }
      ))
      fig.update_layout(
        template="plotly_dark",
        height=320,
        margin=dict(l=20, r=20, t=50, b=20),
        paper_bgcolor="rgba(0,0,0,0)"
      )
      st.plotly_chart(fig, use_container_width=True)

  with col_b:
    with st.container(border=True):
      st.markdown("#### 📌 Status por Fornecedor")
      resumo = df.groupby("Fornecedor").agg(
        { "Qtd_Recebida": "sum", "Qtd_Devolvida": "sum" }
      ).reset_index()
      resumo["Taxa"] = (resumo["Qtd_Devolvida"] / resumo["Qtd_Recebida"] * 100).round(1)
      resumo["Status"] = resumo["Taxa"].apply(
        lambda x: "✅ Dentro do padrão" if x >= 85 else "⚠️ Atenção"
      )
      st.dataframe(
        resumo[["Fornecedor", "Taxa", "Status"]].rename(columns={
          "Taxa": "Taxa Devolução (%)", "Status": "Status"
        })
      , use_container_width=True, hide_index=True)