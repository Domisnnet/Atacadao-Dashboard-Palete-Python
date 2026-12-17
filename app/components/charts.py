import plotly.express as px
import streamlit as st

# 🎨 PALETTE — Cores estáveis por fornecedor e categoria
CORES_FORNECEDORES = {
    "Ambev": "#FF8500",
    "Coca-Cola": "#19A7FF",
    "Nestle": "#8A48F5",
    "Nestlé": "#8A48F5",
    "Unilever": "#27D978",
}
CORES_TIPOS = {"PBR": "#19A7FF", "CHEP": "#FF8500"}


def _aplicar_layout(fig, altura: int = 280):
    """Aplica o padrão visual comum aos gráficos Plotly."""
    fig.update_layout(
        template="plotly_dark",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#EAF2FF", size=12),
        margin=dict(t=18, b=12, l=12, r=12),
        height=altura,
        legend_title_text="",
        xaxis=dict(showgrid=False, zeroline=False, title=""),
        yaxis=dict(showgrid=False, zeroline=False, title=""),
    )
    return fig


def render_saldo_por_fornecedor(df_filtrado, altura: int = 280) -> None:
    """Renderiza o saldo retido por fornecedor sem interromper o fluxo."""
    st.markdown("### Saldo Retido por Fornecedor")
    df_grafico = (
        df_filtrado.groupby("Fornecedor", dropna=False)["Saldo_Retido"]
        .sum().reset_index()
    )
    df_grafico = df_grafico[df_grafico["Saldo_Retido"] > 0]
    if df_grafico.empty:
        st.info("Não há saldo retido para os filtros selecionados.")
        return

    fig = px.pie(
        df_grafico,
        values="Saldo_Retido",
        names="Fornecedor",
        hole=0.58,
        color="Fornecedor",
        color_discrete_map=CORES_FORNECEDORES,
    )
    fig.update_traces(
        textposition="inside",
        textinfo="label+value",
        texttemplate="%{label}<br><b>%{value} un</b>",
        marker=dict(line=dict(color="#061426", width=2)),
    )
    _aplicar_layout(fig, altura)
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, width="stretch", config={"displaylogo": False})


def render_comparativo_paletes(df_filtrado, altura: int = 280) -> None:
    """Compara quantidades recebidas e devolvidas por tipo de palete."""
    df_grafico = (
        df_filtrado.groupby("Tipo_Palete", dropna=False)
        .agg(Recebidos=("Qtd_Recebida", "sum"), Devolvidos=("Qtd_Devolvida", "sum"))
        .reset_index()
    )
    if df_grafico.empty:
        st.info("Não há movimentações para os filtros selecionados.")
        return
    fig = px.bar(
        df_grafico,
        x="Tipo_Palete",
        y=["Recebidos", "Devolvidos"],
        barmode="group",
        color_discrete_map={"Recebidos": "#19A7FF", "Devolvidos": "#FF8500"},
    )
    _aplicar_layout(fig, altura)
    st.plotly_chart(fig, width="stretch", config={"displaylogo": False})


def render_movimentacao(df_filtrado, altura: int = 280) -> None:
    """Exibe a evolução temporal de entradas e devoluções."""
    df_grafico = (
        df_filtrado.groupby("Data_Entrada")
        .agg(Entradas=("Qtd_Recebida", "sum"), Devolucoes=("Qtd_Devolvida", "sum"))
        .reset_index().sort_values("Data_Entrada")
    )
    if df_grafico.empty:
        st.info("Não há movimentações com data válida para o período filtrado.")
        return
    fig = px.line(
        df_grafico,
        x="Data_Entrada",
        y=["Entradas", "Devolucoes"],
        markers=True,
        color_discrete_map={"Entradas": "#19A7FF", "Devolucoes": "#27D978"},
    )
    _aplicar_layout(fig, altura)
    st.plotly_chart(fig, width="stretch", config={"displaylogo": False})


def render_aging(df_filtrado, altura: int = 220) -> None:
    """Distribui o saldo pendente pelas faixas de aging."""
    ordem = ["0-7 dias", "8-15 dias", "16-30 dias", "30+ dias", "Data não informada"]
    df_grafico = (
        df_filtrado[df_filtrado["Saldo_Retido"] > 0]
        .groupby("Faixa_Aging")["Saldo_Retido"].sum().reindex(ordem, fill_value=0)
        .rename_axis("Faixa_Aging").reset_index()
    )
    if df_grafico["Saldo_Retido"].sum() <= 0:
        st.info("Não há pendências em aberto para os filtros selecionados.")
        return
    fig = px.bar(
        df_grafico,
        x="Saldo_Retido",
        y="Faixa_Aging",
        orientation="h",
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
    _aplicar_layout(fig, altura)
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, width="stretch", config={"displaylogo": False})
