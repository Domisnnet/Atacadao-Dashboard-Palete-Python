import pandas as pd
import streamlit as st

# 🎨 STATUS — Estilos semânticos para o rastreamento
CORES_STATUS = {
    "Pendente": "color: #EF7373; font-weight: 700;",
    "Parcial": "color: #F5B942; font-weight: 700;",
    "Devolvido": "color: #27D978; font-weight: 700;",
    "Divergência": "color: #FF8500; font-weight: 800;",
    "Quantidade inválida": "color: #EF4444; font-weight: 800;",
}


def colorir_status(valor: object) -> str:
    status = str(valor)
    return CORES_STATUS.get(status, "")


def render_tabela_rastreamento(df_filtrado) -> None:
    """Apresenta a relação de notas fiscais e seus saldos de paletes."""
    st.subheader("Status de Rastreamento")
    colunas = [
        "NF_Entrada", "Fornecedor", "Tipo_Palete", "Saldo_Retido", "Status_Devolucao"
    ]
    if df_filtrado.empty:
        st.info("Nenhum registro encontrado para os filtros selecionados.")
        return

    df_exibicao = df_filtrado[colunas].copy()
    df_exibicao["NF_Entrada"] = df_exibicao["NF_Entrada"].fillna("—").astype(str)
    df_exibicao["Fornecedor"] = df_exibicao["Fornecedor"].fillna("Não informado").astype(str)
    df_exibicao["Tipo_Palete"] = df_exibicao["Tipo_Palete"].fillna("Não informado").astype(str)
    df_exibicao["Saldo_Retido"] = df_exibicao["Saldo_Retido"].map(lambda valor: f"{int(valor)} un")
    styled_df = df_exibicao.style.map(colorir_status, subset=["Status_Devolucao"])

    # 📋 TABLE — Colunas apresentadas em linguagem operacional
    st.dataframe(
        styled_df,
        width="stretch",
        hide_index=True,
        column_config={
            "NF_Entrada": st.column_config.TextColumn("NF de Entrada", width="small"),
            "Fornecedor": st.column_config.TextColumn("Fornecedor", width="medium"),
            "Tipo_Palete": st.column_config.TextColumn("Tipo de Palete", width="small"),
            "Saldo_Retido": st.column_config.TextColumn("Saldo Retido", width="small"),
            "Status_Devolucao": st.column_config.TextColumn("Status da Devolução", width="medium"),
        },
    )


def render_dataframe(df: pd.DataFrame, mensagem_vazia: str = "Nenhum registro encontrado.") -> None:
    """Renderiza tabelas auxiliares com estado vazio padronizado."""
    if df.empty:
        st.info(mensagem_vazia)
        return
    st.dataframe(df, width="stretch", hide_index=True)
