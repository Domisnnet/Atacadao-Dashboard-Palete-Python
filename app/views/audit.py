import pandas as pd
import streamlit as st

from app.components.tables import render_dataframe


def _nf_ausente(serie: pd.Series) -> pd.Series:
    """Identifica referências de NF vazias ou não informadas."""
    texto = serie.astype("string").str.strip().str.lower()
    return texto.isna() | texto.isin(["", "nan", "none", "<na>", "0"])


def render(df_filtrado) -> None:
    """Exibe divergências de quantidade, referência fiscal e aging crítico."""
    df_qtd_invalida = df_filtrado[
        (df_filtrado["Qtd_Recebida"] < 0) | (df_filtrado["Qtd_Devolvida"] < 0)
    ].copy()
    df_erro_qtd = df_filtrado[df_filtrado["Qtd_Devolvida"] > df_filtrado["Qtd_Recebida"]].copy()
    df_sem_nf = df_filtrado[
        (df_filtrado["Qtd_Devolvida"] > 0) & _nf_ausente(df_filtrado["NF_Devolucao_Ref"])
    ].copy()
    df_critico = df_filtrado[
        (df_filtrado["Saldo_Retido"] > 0) & (df_filtrado["Dias_Retido"] > 30)
    ].copy()

    with st.container(border=True):
        st.subheader("Auditoria Operacional")
        col_invalida, col_qtd, col_nf, col_aging = st.columns(4)
        col_invalida.metric("⚠ Quantidade negativa", f"{len(df_qtd_invalida)} registro(s)")
        col_qtd.metric("🚨 Devolução acima do recebido", f"{len(df_erro_qtd)} registro(s)")
        col_nf.metric("🧾 Devolução sem NF de referência", f"{len(df_sem_nf)} registro(s)")
        col_aging.metric("⏳ Pendência acima de 30 dias", f"{len(df_critico)} registro(s)")

    # ⚠️ CHECK — Quantidades negativas na origem
    with st.container(border=True):
        st.markdown("### ⚠ Quantidade negativa no arquivo de origem")
        render_dataframe(
            df_qtd_invalida[["NF_Entrada", "Fornecedor", "Qtd_Recebida", "Qtd_Devolvida"]],
            "Nenhuma quantidade negativa identificada.",
        )

    # 🚨 CHECK — Divergências de quantidade devolvida
    with st.container(border=True):
        st.markdown("### 🚨 Devolveu mais do que recebeu")
        colunas = ["NF_Entrada", "Fornecedor", "Tipo_Palete", "Qtd_Recebida", "Qtd_Devolvida", "Qtd_Excedente"]
        render_dataframe(df_erro_qtd[colunas], "Nenhuma divergência de quantidade identificada.")

    # 🧾 CHECK — Devoluções sem documento fiscal de referência
    with st.container(border=True):
        st.markdown("### 🧾 Devolução sem NF de referência")
        colunas = ["NF_Entrada", "Fornecedor", "Tipo_Palete", "Qtd_Devolvida", "NF_Devolucao_Ref"]
        render_dataframe(df_sem_nf[colunas], "Todas as devoluções possuem referência de NF.")

    # ⏳ CHECK — Pendências com idade crítica
    with st.container(border=True):
        st.markdown("### ⏳ Pendências há mais de 30 dias")
        colunas = ["NF_Entrada", "Fornecedor", "Tipo_Palete", "Saldo_Retido", "Dias_Retido", "Faixa_Aging"]
        render_dataframe(df_critico[colunas], "Nenhuma pendência acima de 30 dias.")
