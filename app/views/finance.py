import streamlit as st

from app.components.tables import render_dataframe
from src.etl import VALORES_UNITARIOS


def _formatar_moeda(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def render(df_filtrado) -> None:
    """Apresenta a exposição financeira estimada do saldo retido."""
    df = df_filtrado.copy()
    if "Valor_Retido" not in df.columns:
        valores = df["Tipo_Palete"].astype("string").str.upper().map(VALORES_UNITARIOS).fillna(0.0)
        df["Valor_Retido"] = df["Saldo_Retido"] * valores

    total_retido = float(df["Valor_Retido"].sum())
    total_paletes = int(df["Saldo_Retido"].sum())
    ticket_medio = total_retido / total_paletes if total_paletes > 0 else 0.0

    # 💰 KPI — Indicadores da exposição financeira
    with st.container(border=True):
        st.subheader("Exposição Financeira")
        st.caption("Estimativa calculada pelos valores unitários de referência definidos em src/etl.py.")
        col_valor, col_qtd, col_ticket = st.columns(3)
        col_valor.metric("💰 Valor Retido no CD", _formatar_moeda(total_retido))
        col_qtd.metric("📦 Paletes Retidos", f"{total_paletes} un")
        col_ticket.metric("📊 Valor Médio por Palete", _formatar_moeda(ticket_medio))

    # 📋 TABLE — Detalhamento por fornecedor e tipo
    with st.container(border=True):
        st.markdown("### Composição da Exposição")
        df_fin = (
            df.groupby(["Fornecedor", "Tipo_Palete"], dropna=False)
            .agg(Retido=("Saldo_Retido", "sum"), Valor=("Valor_Retido", "sum"))
            .reset_index().sort_values("Valor", ascending=False)
        )
        df_fin["Valor"] = df_fin["Valor"].map(_formatar_moeda)
        render_dataframe(df_fin, "Não há valores retidos para os filtros selecionados.")
