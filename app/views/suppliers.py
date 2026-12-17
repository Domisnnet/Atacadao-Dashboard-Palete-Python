import streamlit as st

from app.components.charts import render_saldo_por_fornecedor
from app.components.tables import render_dataframe


def render(df_filtrado) -> None:
    """Apresenta o desempenho e a retenção agrupados por fornecedor."""
    st.subheader("Análise de Fornecedores")
    col_chart, col_table = st.columns([1, 1.4])

    with col_chart:
        with st.container(border=True):
            render_saldo_por_fornecedor(df_filtrado, altura=320)

    with col_table:
        with st.container(border=True):
            st.markdown("### Resumo por Fornecedor")
            df_resumo = (
                df_filtrado.groupby("Fornecedor", dropna=False)
                .agg(
                    Recebido=("Qtd_Recebida", "sum"),
                    Devolvido=("Qtd_Devolvida", "sum"),
                    Retido=("Saldo_Retido", "sum"),
                )
                .reset_index().sort_values("Retido", ascending=False)
            )
            render_dataframe(df_resumo, "Não há dados para os filtros selecionados.")
