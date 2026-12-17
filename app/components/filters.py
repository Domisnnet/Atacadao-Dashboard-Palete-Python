import streamlit as st


def render_operational_filters(df) -> dict:
    """Apresenta os filtros operacionais fora do menu lateral."""
    fornecedores = sorted(df["Fornecedor"].dropna().astype(str).unique().tolist())
    tipos_palete = sorted(df["Tipo_Palete"].dropna().astype(str).unique().tolist())

    # 🎛️ FILTERS — Filtros posicionados na área principal do dashboard
    st.markdown('<div class="pi-filter-heading">FILTROS OPERACIONAIS</div>', unsafe_allow_html=True)
    col_fornecedor, col_tipo, col_contexto = st.columns([1.25, 1, 1.5])

    with col_fornecedor:
        fornecedores_selecionados = st.multiselect(
            "Fornecedores",
            options=fornecedores,
            default=fornecedores,
            placeholder="Todos os fornecedores",
            key="pi_filter_suppliers",
        )
    with col_tipo:
        tipos_selecionados = st.multiselect(
            "Tipo de palete",
            options=tipos_palete,
            default=tipos_palete,
            placeholder="Todos os tipos",
            key="pi_filter_pallets",
        )
    with col_contexto:
        st.markdown(
            '<div class="pi-filter-note">Selecione os fornecedores e os tipos de palete para atualizar os indicadores e as análises.</div>',
            unsafe_allow_html=True,
        )

    return {
        "fornecedores": fornecedores_selecionados,
        "tipos_palete": tipos_selecionados,
    }
