import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime

def render(df: pd.DataFrame):
  if df.empty:
    st.warning("Nenhum dado encontrado com os filtros atuais.")
    return
  # ==================== CÁLCULOS ====================
  total_recebido = int(df["Qtd_Recebida"].sum())
  total_devolvido = int(df["Qtd_Devolvida"].sum())
  saldo_retido = total_recebido - total_devolvido
  taxa_devolucao = (total_devolvido / total_recebido * 100) if total_recebido > 0 else 0

  # ==================== 1. KPI CARDS ====================
  st.markdown(f"""
    <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 24px;">
      <div class="pi-kpi-card pi-kpi-blue"><!-- Card 1 -->
        <div class="pi-kpi-top">
          <div class="pi-kpi-icon pi-kpi-icon-blue">📦</div>
          <div>
            <div class="pi-kpi-label">Total Recebido</div>
            <div class="pi-kpi-value">{total_recebido:,}</div>
            <div class="pi-kpi-sub">
              <span style="color:var(--pi-green)">↑ +6,2%</span> · Paletes de Entrada
            </div>
          </div>
        </div>
      </div>
      <div class="pi-kpi-card pi-kpi-green"><!-- Card 2 -->
        <div class="pi-kpi-top">
          <div class="pi-kpi-icon pi-kpi-icon-green">✅</div>
          <div>
            <div class="pi-kpi-label">Total Devolvido</div>
            <div class="pi-kpi-value">{total_devolvido:,}</div>
            <div class="pi-kpi-sub">
              <span style="color:var(--pi-green)">↑ +4,8%</span> · Paletes Devolvidos
            </div>
          </div>
        </div>
      </div>
      <div class="pi-kpi-card pi-kpi-orange"><!-- Card 3 -->
        <div class="pi-kpi-top">
          <div class="pi-kpi-icon pi-kpi-icon-orange">⚠️</div>
          <div>
            <div class="pi-kpi-label">Saldo Retido</div>
            <div class="pi-kpi-value">{saldo_retido:,}</div>
            <div class="pi-kpi-sub">
              <span style="color:var(--pi-red)">↓ -3,1%</span> · Paletes Pendentes
            </div>
          </div>
        </div>
      </div>
      <div class="pi-kpi-card pi-kpi-purple"><!-- Card 4 -->
        <div class="pi-kpi-top">
          <div class="pi-kpi-icon pi-kpi-icon-purple">%</div>
          <div>
            <div class="pi-kpi-label">Taxa de Devolução</div>
            <div class="pi-kpi-value">{taxa_devolucao:.1f}%</div>
            <div class="pi-kpi-sub">
              <span style="color:var(--pi-green)">↑ +1,1%</span> · Eficiência Operacional
            </div>
          </div>
        </div>
      </div>
    </div>"""
  , unsafe_allow_html=True)

  # ==================== 2. LINHA DO MEIO ====================
  col_a, col_b, col_c = st.columns([1.5, 1.1, 1.1])

  with col_a:
    with st.container(border=True):
      st.markdown("#### 📈 Movimentação de Paletes")
      st.caption("Entradas x Devoluções ao longo do período")

      df_mov = df.copy()
      df_mov["Data_Entrada"] = pd.to_datetime(df_mov["Data_Entrada"])
      mov = df_mov.groupby("Data_Entrada").agg(
        { "Qtd_Recebida": "sum", "Qtd_Devolvida": "sum" }
      ).reset_index()
      fig = go.Figure()
      fig.add_trace(go.Scatter(
        x=mov["Data_Entrada"], y=mov["Qtd_Recebida"],
        mode="lines+markers", name="Entradas",
        line=dict(color="#19A7FF", width=3), marker=dict(size=7)
      ))
      fig.add_trace(go.Scatter(
        x=mov["Data_Entrada"], y=mov["Qtd_Devolvida"],
        mode="lines+markers", name="Devoluções",
        line=dict(color="#27D978", width=3), marker=dict(size=7)
      ))
      fig.update_layout(
        template="plotly_dark",
        height=300,
        margin=dict(l=10, r=10, t=30, b=10),
        legend=dict(orientation="h", y=1.12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="#1e293b")
      )
      st.plotly_chart(fig, use_container_width=True)

  with col_b:
    with st.container(border=True):
      st.markdown("#### 🏆 Ranking de Retenção")
      st.caption("Fornecedores com maior saldo retido")

      ranking = df.groupby("Fornecedor").agg(
        { "Qtd_Recebida": "sum", "Qtd_Devolvida": "sum" }
      ).reset_index()
      ranking["Saldo"] = ranking["Qtd_Recebida"] - ranking["Qtd_Devolvida"]
      ranking = ranking.sort_values("Saldo", ascending=True)
      fig = px.bar(
        ranking, x="Saldo", y="Fornecedor", orientation="h",
        color="Saldo", color_continuous_scale=["#FF8500", "#EF4444"],
        text="Saldo"
      )
      fig.update_traces(textposition="outside", textfont_size=12)
      fig.update_layout(
        template="plotly_dark",
        height=300,
        margin=dict(l=10, r=40, t=30, b=10),
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=False),
        coloraxis_showscale=False
      )
      st.plotly_chart(fig, use_container_width=True)

  with col_c:
    with st.container(border=True):
      st.markdown("#### 🔄 PBR x CHEP")
      st.caption("Comparativo de movimentações")
      tipo = df.groupby("Tipo_Palete").agg(
        { "Qtd_Recebida": "sum", "Qtd_Devolvida": "sum" }
      ).reset_index()
      fig = go.Figure()
      fig.add_trace(go.Bar(
        name="Recebidos", x=tipo["Tipo_Palete"], y=tipo["Qtd_Recebida"],
        marker_color="#19A7FF", text=tipo["Qtd_Recebida"], textposition="auto"
      ))
      fig.add_trace(go.Bar(
        name="Devolvidos", x=tipo["Tipo_Palete"], y=tipo["Qtd_Devolvida"],
        marker_color="#FF8500", text=tipo["Qtd_Devolvida"], textposition="auto"
      ))
      fig.update_layout(
        barmode="group",
        template="plotly_dark",
        height=300,
        margin=dict(l=10, r=10, t=30, b=10),
        legend=dict(orientation="h", y=1.12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="#1e293b")
      )
      st.plotly_chart(fig, use_container_width=True)
    st.markdown("<br>", unsafe_allow_html=True)

  # ==================== 3. LINHA INFERIOR ====================
  col1, col2, col3, col4 = st.columns(4)
  with col1:
    with st.container(border=True):
      st.markdown("#### 🧩 Composição do Estoque")
      comp = df.groupby("Tipo_Palete")["Qtd_Recebida"].sum().reset_index()
      fig = px.pie(
        comp, values="Qtd_Recebida", names="Tipo_Palete",
        hole=0.65,
        color_discrete_sequence=["#19A7FF", "#FF8500"]
      )
      fig.update_layout(
        template="plotly_dark",
        height=260,
        margin=dict(l=10, r=10, t=20, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        showlegend=True,
        legend=dict(orientation="h", y=-0.05)
      )
      st.plotly_chart(fig, use_container_width=True)

    with col2:
      with st.container(border=True):
        st.markdown("#### ⏳ Aging de Pendências")
        st.caption("Tempo de retenção dos paletes")
      df_aging = df[df["Qtd_Recebida"] > df["Qtd_Devolvida"]].copy()
      if not df_aging.empty:
        df_aging["Data_Entrada"] = pd.to_datetime(df_aging["Data_Entrada"])
        df_aging["Dias"] = (datetime.now() - df_aging["Data_Entrada"]).dt.days
        bins = [0, 7, 15, 30, 999]
        labels = ["0-7 dias", "8-15 dias", "16-30 dias", "+30 dias"]
        df_aging["Faixa"] = pd.cut(df_aging["Dias"], bins=bins, labels=labels, right=True)
        aging = df_aging["Faixa"].value_counts().reindex(labels, fill_value=0)
        total = aging.sum() or 1
        cores = {
          "0-7 dias": "#27D978",
          "8-15 dias": "#19A7FF",
          "16-30 dias": "#FF8500",
          "+30 dias": "#EF4444"
        }
        for faixa in labels:
          pct = aging[faixa] / total * 100
          st.markdown(f"""
            <div style="margin-bottom:12px;">
              <div style=
                "display:flex; 
                justify-content:space-between; 
                font-size:13px; 
                color:var(--pi-text-secondary);"
              >
                <span>{faixa}</span>
                <span style="color:white; font-weight:600;">{pct:.0f}%</span>
              </div>
              <div style="background:#1e293b; border-radius:6px; height:8px; margin-top:5px;">
                <div style=
                  "background:{cores[faixa]}; 
                  width:{pct}%; 
                  height:8px; 
                  border-radius:6px;"
                >
                </div>
              </div>
            </div>"""
          , unsafe_allow_html=True)
      else:
        st.info("Sem pendências no momento.")

  with col3:
    with st.container(border=True):
      valor_estimado = saldo_retido * 45  # valor médio estimado por palete
      st.markdown("#### 💰 Exposição Financeira")
      st.caption("Valor estimado de pendências")
      st.markdown(f"""
      <div style="margin-top:12px;">
        <div style="font-size:28px; font-weight:800; color:white;">R$ {valor_estimado:,.2f}</div>
        <div style="color:var(--pi-red); font-size:14px; margin-top:6px;">↓ -2,7%</div>
      </div>"""
    , unsafe_allow_html=True)

  with col4:
    with st.container(border=True):
      acuracidade = 98.7
      st.markdown("#### 🎯 Acuracidade de Estoque")
      st.markdown(f"""
        <div style="text-align:center; margin-top:10px;">
          <div style="font-size:42px; font-weight:800; color:var(--pi-green);">{acuracidade}%</div>
          <div style="color:var(--pi-green); margin-top:8px;">✅ Dentro do padrão</div>
          <div style="color:var(--pi-text-muted); font-size:13px; margin-top:4px;">Diferença: 1,3%</div>
        </div>
      """
    , unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    # ==================== 4. TABELA ====================
    with st.container(border=True):
      st.markdown("#### 📋 Rastreabilidade de Notas Fiscais")
      st.caption("Acompanhamento completo de NFs, devoluções e saldo")
      tabela = df.copy()
      tabela["Saldo"] = tabela["Qtd_Recebida"] - tabela["Qtd_Devolvida"]
      tabela["Status"] = tabela.apply(
        lambda x: "✅ Devolvido" if x["Saldo"] == 0 
      else ("🟡 Parcial" if x["Qtd_Devolvida"] > 0 else "⚠️ Pendente"), axis=1)
      st.dataframe(
        tabela[[
          "NF_Entrada", "Fornecedor", "Data_Entrada",
          "NF_Devolucao_Ref", "Tipo_Palete",
          "Qtd_Recebida", "Qtd_Devolvida", "Saldo", "Status"
        ]].rename(columns={
          "NF_Entrada": "NF Entrada",
          "Data_Entrada": "Data Entrada",
          "NF_Devolucao_Ref": "Devoluções Vinculadas",
          "Tipo_Palete": "Tipo de Palete",
          "Qtd_Recebida": "Recebido",
          "Qtd_Devolvida": "Devolvido"
        })
        , use_container_width=True, hide_index=True)
