import plotly.express as px
import streamlit as st

from app.components.charts import _aplicar_layout
from app.components.tables import render_dataframe


def render(df_filtrado) -> None:
    """Analisa somente registros que ainda possuem saldo retido."""
    df_pendente = df_filtrado[df_filtrado["Saldo_Retido"] > 0].copy()
    st.subheader("Aging de Pendências")
    if df_pendente.empty:
        st.success("Nenhuma pendência em aberto para os filtros selecionados.")
        return

    # ⏳ KPI — Exposição e idade das pendências
    col_total, col_maior, col_critico = st.columns(3)
    col_total.metric("📦 Paletes Retidos", f"{int(df_pendente['Saldo_Retido'].sum())} un")
    col_maior.metric("⏳ Maior Aging", f"{int(df_pendente['Dias_Retido'].max())} dias")
    qtd_critica = int(df_pendente.loc[df_pendente["Dias_Retido"] > 30, "Saldo_Retido"].sum())
    col_critico.metric("⚠ Saldo Crítico (30+ dias)", f"{qtd_critica} un")

    # 📊 CHART — Distribuição das pendências por faixa
    with st.container(border=True):
        ordem = ["0-7 dias", "8-15 dias", "16-30 dias", "30+ dias", "Data não informada"]
        df_aging = (
            df_pendente.groupby("Faixa_Aging")["Saldo_Retido"].sum()
            .reindex(ordem, fill_value=0).rename_axis("Faixa_Aging").reset_index()
        )
        fig = px.bar(
            df_aging,
            x="Faixa_Aging",
            y="Saldo_Retido",
            color="Faixa_Aging",
            category_orders={"Faixa_Aging": ordem},
            color_discrete_map={
                "0-7 dias": "#27D978",
                "8-15 dias": "#19A7FF",
                "16-30 dias": "#FF8500",
                "30+ dias": "#EF4444",
                "Data não informada": "#8A48F5",
            },
        )
        _aplicar_layout(fig, altura=300)
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, width="stretch", config={"displaylogo": False})

    # 📋 TABLE — Pendências mais antigas primeiro
    with st.container(border=True):
        st.markdown("### Pendências por Nota Fiscal")
        colunas = [
            "NF_Entrada", "Fornecedor", "Tipo_Palete", "Saldo_Retido",
            "Dias_Retido", "Faixa_Aging", "Status_Devolucao",
        ]
        df_exibicao = df_pendente[colunas].sort_values("Dias_Retido", ascending=False)
        render_dataframe(df_exibicao, "Não há pendências para exibir.")
