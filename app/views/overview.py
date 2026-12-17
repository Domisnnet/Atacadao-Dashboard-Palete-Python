import plotly.express as px
import streamlit as st

from app.components.charts import (
    CORES_FORNECEDORES,
    CORES_TIPOS,
    _aplicar_layout,
    render_aging,
    render_comparativo_paletes,
    render_movimentacao,
)
from app.components.kpi_cards import render_kpi_cards
from app.components.tables import render_tabela_rastreamento


def render(df_filtrado) -> None:
    """Renderiza a visão executiva consolidada do PALLET INTELLIGENCE."""
    # 📊 KPI — Indicadores principais
    render_kpi_cards(df_filtrado)

    # 📈 ROW ONE — Movimentação, ranking e comparativo de paletes
    col_mov, col_rank, col_tipo = st.columns([2, 1.2, 1.2])

    with col_mov:
        with st.container(border=True):
            st.markdown("### 📈 Movimentação de Paletes")
            st.caption("Entradas x devoluções ao longo do período")
            render_movimentacao(df_filtrado, altura=280)

    with col_rank:
        with st.container(border=True):
            st.markdown("### 🏆 Ranking de Retenção")
            st.caption("Fornecedores com maior saldo retido")
            df_rank = (
                df_filtrado.groupby("Fornecedor", dropna=False)["Saldo_Retido"]
                .sum().reset_index().sort_values("Saldo_Retido", ascending=True)
            )
            df_rank = df_rank[df_rank["Saldo_Retido"] > 0]
            if df_rank.empty:
                st.info("Não há saldo retido.")
            else:
                fig_rank = px.bar(
                    df_rank,
                    x="Saldo_Retido",
                    y="Fornecedor",
                    orientation="h",
                    color="Fornecedor",
                    color_discrete_map=CORES_FORNECEDORES,
                )
                _aplicar_layout(fig_rank, altura=280)
                fig_rank.update_layout(showlegend=False)
                st.plotly_chart(fig_rank, width="stretch", config={"displaylogo": False})

    with col_tipo:
        with st.container(border=True):
            st.markdown("### ⇄ PBR x CHEP")
            st.caption("Comparativo de movimentações")
            render_comparativo_paletes(df_filtrado, altura=280)

    # 📦 ROW TWO — Composição, aging, financeiro e taxa de devolução
    col_comp, col_aging, col_fin, col_taxa = st.columns(4)

    with col_comp:
        with st.container(border=True):
            st.markdown("### 🍩 Composição do Estoque")
            df_comp = (
                df_filtrado.groupby("Tipo_Palete", dropna=False)["Saldo_Retido"]
                .sum().reset_index()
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
                    color_discrete_map=CORES_TIPOS,
                )
                _aplicar_layout(fig_comp, altura=220)
                fig_comp.update_layout(showlegend=True, legend=dict(orientation="h", y=-0.12))
                st.plotly_chart(fig_comp, width="stretch", config={"displaylogo": False})

    with col_aging:
        with st.container(border=True):
            st.markdown("### ⏳ Aging de Pendências")
            render_aging(df_filtrado, altura=220)

    with col_fin:
        with st.container(border=True):
            st.markdown("### 💰 Exposição Financeira")
            st.caption("Estimativa sobre o saldo retido")
            valor_total = float(df_filtrado["Valor_Retido"].sum())
            valor_formatado = f"R$ {valor_total:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            st.markdown(f'<div class="pi-big-number">{valor_formatado}</div>', unsafe_allow_html=True)
            df_fin = (
                df_filtrado.groupby("Data_Entrada", dropna=True)["Valor_Retido"]
                .sum().reset_index().sort_values("Data_Entrada")
            )
            if not df_fin.empty:
                fig_fin = px.area(df_fin, x="Data_Entrada", y="Valor_Retido")
                fig_fin.update_traces(line_color="#19A7FF", fillcolor="rgba(25,167,255,0.2)")
                _aplicar_layout(fig_fin, altura=150)
                st.plotly_chart(fig_fin, width="stretch", config={"displaylogo": False})

    with col_taxa:
        with st.container(border=True):
            st.markdown("### 🎯 Taxa de Devolução")
            st.caption("Quantidade devolvida ÷ quantidade recebida")
            total_rec = int(df_filtrado["Qtd_Recebida"].sum())
            total_dev = int(df_filtrado["Qtd_Devolvida"].sum())
            taxa = (total_dev / total_rec * 100) if total_rec > 0 else 0.0
            st.markdown(f'<div class="pi-big-number">{taxa:.1f}%</div>'.replace(".", ","), unsafe_allow_html=True)
            st.markdown(
                f'<div class="pi-card-sub">Saldo pendente: {int(df_filtrado["Saldo_Retido"].sum())} un</div>',
                unsafe_allow_html=True,
            )

    # 📋 ROW THREE — Rastreabilidade resumida
    with st.container(border=True):
        render_tabela_rastreamento(df_filtrado)
