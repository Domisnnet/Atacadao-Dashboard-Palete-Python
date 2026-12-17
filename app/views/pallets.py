import streamlit as st

from app.components.charts import CORES_TIPOS, _aplicar_layout
from app.components.tables import render_dataframe
import plotly.express as px


def render(df_filtrado) -> None:
    """Compara recebimentos, devoluções e retenção entre PBR e CHEP."""
    st.subheader("Comparativo PBR x CHEP")
    col_chart, col_table = st.columns([1.15, 1])

    df_tipo = (
        df_filtrado.groupby("Tipo_Palete", dropna=False)
        .agg(
            Recebido=("Qtd_Recebida", "sum"),
            Devolvido=("Qtd_Devolvida", "sum"),
            Retido=("Saldo_Retido", "sum"),
        )
        .reset_index()
    )

    with col_chart:
        with st.container(border=True):
            st.markdown("### Movimentação por Tipo")
            if df_tipo.empty:
                st.info("Não há movimentações para os filtros selecionados.")
            else:
                fig = px.bar(
                    df_tipo,
                    x="Tipo_Palete",
                    y=["Recebido", "Devolvido", "Retido"],
                    barmode="group",
                    color_discrete_map={
                        "Recebido": "#19A7FF",
                        "Devolvido": "#27D978",
                        "Retido": "#FF8500",
                    },
                )
                _aplicar_layout(fig, altura=340)
                st.plotly_chart(fig, width="stretch", config={"displaylogo": False})

    with col_table:
        with st.container(border=True):
            st.markdown("### Resumo Operacional")
            render_dataframe(df_tipo, "Não há dados para comparar.")
