import base64
from pathlib import Path
from typing import Optional
import streamlit as st

# 🧭 NAVIGATION — Páginas disponíveis no Menu Lateral
PAGINAS = {
  "Visão Executiva": "▦",
  "Fornecedores": "👥",
  "PBR x CHEP": "⇄",
  "Rastreabilidade": "🔍",
  "Aging de Pendências": "⏳",
  "Financeiro": "💰",
  "Acuracidade": "🎯",
  "Auditoria": "📋",
}


# 🖼️ IMAGE ENCODING — Conversão de arquivos para Base64
def _arquivo_base64(caminho: Path) -> str:
  if not caminho.is_file(): return ""
  return base64.b64encode(caminho.read_bytes()).decode("utf-8")

# 🧭 SIDEBAR — Renderização da barra lateral
def render_sidebar(fornecedores: Optional[list] = None , tipos_palete: Optional[list] = None) -> dict:
  # 📁 ASSETS — Localização dos recursos visuais
  diretorio_assets = (Path(__file__).resolve().parents[2] / "assets" / "images")
  # 🖼️ BRAND ASSETS — Carregamento das imagens institucionais
  logo_base64 = _arquivo_base64(diretorio_assets / "atacadao-logo.svg")
  imagem_base64 = _arquivo_base64(diretorio_assets / "atacadao.jpg")
  python_base64 = _arquivo_base64(diretorio_assets / "python-logo.svg")

  # 🏷️ BRAND — Identidade institucional e título do produto
  if logo_base64:
    brand_html = f"""
      <div class="pi-sidebar-brand">
        <img class="pi-sidebar-logo"
          src="data:image/svg+xml;base64,{logo_base64}" alt="Atacadão"
        />
        <div class="pi-sidebar-title">PALLET INTELLIGENCE</div>
        <div class="pi-sidebar-caption">
          Business Intelligence com Python
        </div>
      </div>
    """
  else: st.sidebar.warning("Logotipo Atacadão não Encontrado.")
  st.sidebar.markdown(brand_html , unsafe_allow_html=True)

  # 🧭 NAVIGATION — Menu principal
  pagina = st.sidebar.radio(
    "Navegação",
    options=list(PAGINAS.keys()),
    format_func=lambda item: f"{PAGINAS[item]}   {item}",
    label_visibility="collapsed",
    key="pi_navigation"
  )

  # 🧰 FOOTER — Estrutura institucional
  footer_html = '<div class="pi-sidebar-footer">'
  footer_html += '<div class="pi-sidebar-tech">'

  # 🐍 PYTHON BRAND — Logotipo oficial da linguagem
  if python_base64:
    footer_html += (
      f'<img class="pi-sidebar-python" '
      f'src="data:image/svg+xml;base64,{python_base64}" '
      f'alt="Python"/>'
    )

  # 🧰 TECHNOLOGY STACK — Tecnologias utilizadas
  footer_html += (
    '<div class="pi-sidebar-tech-content">'
    '<strong>POWERED BY</strong>'
    '<span>Python • Pandas<br/>Plotly • Streamlit</span>'
    '</div>'
    '</div>'
  )

  # 🏷️ SLOGAN — Assinatura institucional
  footer_html += (
    '<div class="pi-sidebar-slogan">'
    'Mais Inteligência.<br/>'
    'Mais Controle.<br/>'
    '<strong>Mais Resultados.</strong>'
    '</div>'
  )

  # 🏢 INSTITUTIONAL IMAGE — Fotografia do Atacadão
  if imagem_base64:
    footer_html += (
      '<div class="pi-sidebar-image-wrap">'
      f'<img class="pi-sidebar-image" '
      f'src="data:image/jpeg;base64,{imagem_base64}" '
      f'alt="Unidade Atacadão"/>'
      '<div class="pi-sidebar-image-overlay"></div>'
      '</div>'
    )

  # 🔒 FOOTER CLOSURE — Fechamento do container
  footer_html += '</div>'

  # 🖥️ FOOTER RENDERING — Renderização HTML
  st.sidebar.markdown(footer_html , unsafe_allow_html=True)
  
  # 📤 OUTPUT — Retorno da página selecionada
  return { "pagina": pagina }
