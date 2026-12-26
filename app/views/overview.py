import pandas as pd
import streamlit as st
from app.components.charts import (
  render_acuracidade, render_aging, render_comparativo_paletes, render_composicao_estoque, render_exposicao, render_movimentacao, render_ranking_retencao
)
from app.components.kpi_cards import render_kpi_cards

def _titulo(icone: str, texto: str, subtitulo: str = "") -> None:
  html = f"""
    <div class="pi-card-head">
      <div class="pi-card-title">
        <span class="pi-card-title-icon">{icone}</span>{texto}
      </div>
      {f'<div class="pi-card-sub">{subtitulo}</div>' if subtitulo else ''}
    </div>"""
  st.markdown(html, unsafe_allow_html=True)

def _formatar_moeda(valor: float) -> str:
  return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def render(df: pd.DataFrame) -> None:
  if df.empty:
    st.warning("Nenhum dado encontrado com os filtros atuais.")
    return
  # Cálculos auxiliares
  saldo_retido = int(df["Qtd_Recebida"].sum() - df["Qtd_Devolvida"].sum())
  saldo_chep = int(
    df.loc[df["Tipo_Palete"] == "CHEP", "Qtd_Recebida"].sum()
    - df.loc[df["Tipo_Palete"] == "CHEP", "Qtd_Devolvida"].sum()
  )
  # ==================== KPIs ====================
  render_kpi_cards(df)
  # ==================== Linha do meio (3 gráficos) ====================
  col_mov, col_rank, col_tipo = st.columns([1.5, 1.1, 1.1], gap="small")
  with col_mov:
    with st.container(border=True):
      _titulo("📈", "Movimentação de Paletes", "Entradas x Devoluções ao longo do período")
      render_movimentacao(df, altura=220)
  with col_rank:
    with st.container(border=True):
      _titulo("🏆", "Ranking de Retenção", "Fornecedores com maior saldo retido")
      render_ranking_retencao(df, altura=220)
  with col_tipo:
    with st.container(border=True):
      _titulo("🔄", "PBR x CHEP", "Comparativo de movimentações")
      render_comparativo_paletes(df, altura=220)

  # ==================== Linha inferior (4 cards) ====================
  col_comp, col_aging, col_fin, col_acur = st.columns(4, gap="small")
  with col_comp:
    with st.container(border=True):
      _titulo("🧩", "Composição do Estoque")
      render_composicao_estoque(df, altura=160)
  with col_aging:
    with st.container(border=True):
      _titulo("⏳", "Aging de Pendências", "Tempo de retenção dos paletes")
      render_aging(df)
  with col_fin:
    with st.container(border=True):
      _titulo("💰", "Exposição Financeira", "Valor estimado de pendências")
      st.markdown(f"""
        <div class="pi-big-number">{_formatar_moeda(saldo_retido * 45)}</div>
        <div class="pi-big-number-sub">CHEP: {_formatar_moeda(saldo_chep * 45)}</div>"""
      , unsafe_allow_html=True)
      render_exposicao(df, altura=70)
  with col_acur:
    with st.container(border=True):
      _titulo("🎯", "Acuracidade de Estoque")
      col_anel, col_check = st.columns([1.4, 1], gap="small")
      with col_anel:
                render_acuracidade(98.7, altura=140)
      with col_check:
        st.markdown("""
          <div class="pi-check">
            <div class="pi-check-icon">✓</div>
            <div class="pi-check-title">Dentro do<br/>padrão</div>
            <div class="pi-check-sub">Diferença: 1,3%</div>
          </div>"""
        , unsafe_allow_html=True)
