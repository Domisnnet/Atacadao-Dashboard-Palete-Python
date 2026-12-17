from html import escape
from typing import Optional

import streamlit as st


def render_header(
    data_atualizacao: Optional[str] = None,
    status: str = "SISTEMA OPERACIONAL",
) -> None:
    """Renderiza o cabeçalho executivo do PALLET INTELLIGENCE."""
    atualizacao = (
        f"Última atualização dos dados: {escape(str(data_atualizacao))}"
        if data_atualizacao
        else "Monitoramento operacional"
    )

    # 🏢 HEADER — Cabeçalho executivo e situação do sistema
    header_html = f"""
    <div class="pi-header">
        <div class="pi-header-brand">
            <div class="pi-header-icon">📦</div>
            <div class="pi-header-copy">
                <div class="pi-header-title">PALLET INTELLIGENCE</div>
                <div class="pi-header-subtitle">ATACADÃO | GESTÃO INTELIGENTE DE PALETES</div>
                <div class="pi-header-updated">{atualizacao}</div>
            </div>
        </div>
        <div class="pi-system-status">
            <span class="pi-status-dot"></span>
            {escape(str(status))}
        </div>
    </div>
    """
    st.markdown(header_html, unsafe_allow_html=True)
