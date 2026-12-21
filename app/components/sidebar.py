import base64
from pathlib import Path
import streamlit as st

# 🧭 NAVIGATION — Páginas disponíveis no Menu Lateral
PAGINAS = [
  "Visão Executiva",
  "Fornecedores",
  "PBR x CHEP",
  "Rastreabilidade",
  "Aging de Pendências",
  "Financeiro",
  "Acuracidade",
  "Auditoria",
]

# 🖼 IMAGE ENCODING — Conversão de arquivos para Base64
def _arquivo_base64(caminho: Path) -> str:
  if not caminho.is_file(): return ""
  return base64.b64encode(caminho.read_bytes()).decode("utf-8")

# 🧭 SIDEBAR — Renderização da barra lateral
def render_sidebar() -> dict:
  # 📁 ASSETS — Localização dos recursos visuais
  diretorio_assets = Path(__file__).resolve().parents[2] / "assets" / "images"

  # 🖼 BRAND ASSETS — Carregamento das imagens institucionais
  logo_base64 = _arquivo_base64(diretorio_assets / "atacadao-logo.svg")
  imagem_base64 = _arquivo_base64(diretorio_assets / "atacadao.jpg")
  python_base64 = _arquivo_base64(diretorio_assets / "python-logo.svg")

  # 🏷 BRAND — Identidade institucional e título do produto
  brand_html = ""
  if logo_base64:
    brand_html += '<div class="pi-sidebar-brand">'
    brand_html += '<img class="pi-sidebar-logo" '
    brand_html += 'src="data:image/svg+xml;base64,' + logo_base64 + '" '
    brand_html += 'alt="Atacadão"/>'
    brand_html += '<div class="pi-sidebar-title">PALLET INTELLIGENCE</div>'
    brand_html += '<div class="pi-sidebar-caption">'
    brand_html += 'Business Intelligence com Python'
    brand_html += '</div>'
    brand_html += '</div>'
  else: st.sidebar.warning("Logotipo Atacadão não encontrado.")
  st.sidebar.markdown(brand_html, unsafe_allow_html=True)

  # 🧭 NAVIGATION — Menu principal
  pagina = st.sidebar.radio(
    "Navegação",
    options=PAGINAS,
    label_visibility="collapsed",
    key="pi_navigation",
  )

  # 🧰 FOOTER — Estrutura institucional
  footer_html = ""
  footer_html += '<div class="pi-sidebar-footer">'
  footer_html += '<div class="pi-sidebar-tech">'

  # 🐍 PYTHON BRAND — Logotipo oficial da linguagem
  if python_base64:
    footer_html += '<img class="pi-sidebar-python" '
    footer_html += 'src="data:image/svg+xml;base64,' + python_base64 + '" '
    footer_html += 'alt="Python"/>'

  # 🧰 TECHNOLOGY STACK — Tecnologias utilizadas
  footer_html += '<div class="pi-sidebar-tech-content">'
  footer_html += '<strong>POWERED BY</strong>'
  footer_html += '<span>Python • Pandas<br/>Plotly • Streamlit</span>'
  footer_html += '</div>'
  footer_html += '</div>'

  # 🏷 SLOGAN — Assinatura institucional
  footer_html += '<div class="pi-sidebar-slogan">'
  footer_html += 'Mais inteligência.<br/>'
  footer_html += 'Mais controle.<br/>'
  footer_html += '<strong>Mais resultados.</strong>'
  footer_html += '</div>'

  # 🏢 INSTITUTIONAL IMAGE — Fotografia do Atacadão
  if imagem_base64:
    footer_html += '<div class="pi-sidebar-image-wrap">'
    footer_html += '<img class="pi-sidebar-image" '
    footer_html += 'src="data:image/jpeg;base64,' + imagem_base64 + '" '
    footer_html += 'alt="Unidade Atacadão"/>'
    footer_html += '<div class="pi-sidebar-image-overlay"></div>'
    footer_html += '</div>'

  # 🔒 FOOTER CLOSURE — Fechamento do container
  footer_html += '</div>'

  # 🖥 FOOTER RENDERING — Renderização HTML
  st.sidebar.markdown(footer_html, unsafe_allow_html=True)

  # 📤 OUTPUT — Retorno da página selecionada
  return {"pagina": pagina}
