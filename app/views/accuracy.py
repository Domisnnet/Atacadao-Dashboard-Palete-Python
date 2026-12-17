import streamlit as st

from app.components.tables import render_dataframe


def render(df_filtrado) -> None:
    """Apresenta a relação entre quantidades recebidas e devolvidas."""
    total_recebido = int(df_filtrado["Qtd_Recebida"].sum())
    total_devolvido = int(df_filtrado["Qtd_Devolvida"].sum())
    saldo = int(df_filtrado["Saldo_Retido"].sum())
    taxa = (total_devolvido / total_recebido * 100) if total_recebido > 0 else 0.0

    with st.container(border=True):
        st.subheader("Acuracidade de Devolução")
        st.caption("Indicadores calculados a partir das quantidades recebidas e devolvidas informadas no CSV.")
        col_taxa, col_recebido, col_devolvido, col_saldo = st.columns(4)
        col_taxa.metric("Taxa de Devolução", f"{taxa:.1f}%".replace(".", ","))
        col_recebido.metric("Total Recebido", f"{total_recebido} un")
        col_devolvido.metric("Total Devolvido", f"{total_devolvido} un")
        col_saldo.metric("Saldo Retido", f"{saldo} un")

    with st.container(border=True):
        st.markdown("### Taxa de Devolução por Fornecedor")
        df_acur = (
            df_filtrado.groupby("Fornecedor", dropna=False)
            .agg(Recebido=("Qtd_Recebida", "sum"), Devolvido=("Qtd_Devolvida", "sum"))
            .reset_index()
        )
        denominador = df_acur["Recebido"].where(df_acur["Recebido"] > 0)
        df_acur["Taxa_Devolucao"] = (
            df_acur["Devolvido"].div(denominador).fillna(0).mul(100).round(1)
        )
        df_acur["Taxa_Devolucao"] = df_acur["Taxa_Devolucao"].map(lambda valor: f"{valor:.1f}%".replace(".", ","))
        render_dataframe(df_acur, "Não há dados para calcular a taxa de devolução.")
