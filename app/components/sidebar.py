import base64
from pathlib import Path
import streamlit as st

# 🧭 NAVIGATION — Páginas e ícones do Conceito, na ordem do menu
MENU = [
  ("Visão Executiva", ":material/grid_view:"),
  ("Fornecedores", ":material/groups:"),
  ("PBR x CHEP", ":material/pallet:"),
  ("Rastreabilidade", ":material/track_changes:"),
  ("Aging de Pendências", ":material/add_circle:"),
  ("Financeiro", ":material/monetization_on:"),
  ("Acuracidade", ":material/settings:"),
  ("Auditoria", ":material/assignment:")
]

# 🖼 IMAGE ENCODING — Conversão de arquivos para Base64
def _arquivo_base64(caminho: Path) -> str:
  if not caminho.is_file():
    return ""
  return base64.b64encode(caminho.read_bytes()).decode("utf-8")

# 🧭 SIDEBAR — Renderização da barra lateral
def render_sidebar() -> dict:
  """Renderiza a barra lateral do Conceito e devolve a página selecionada."""
  # 📁 ASSETS — Localização dos recursos visuais
  diretorio_assets = Path(__file__).resolve().parents[2] / "assets" / "images"

  # 🖼 BRAND ASSETS — Carregamento das imagens institucionais
  logo_base64 = _arquivo_base64(diretorio_assets / "atacadao-logo.svg")
  imagem_base64 = _arquivo_base64(diretorio_assets / "atacadao.jpg")
  python_base64 = _arquivo_base64(diretorio_assets / "python-logo.svg")

  # 🏷 BRAND — Identidade institucional e título do produto
  brand_html = ""
  brand_html += '<div class="pi-sidebar-brand">'
  if logo_base64:
    brand_html += '<img class="pi-sidebar-logo" '
    brand_html += 'src="data:image/svg+xml;base64,' + logo_base64 + '" '
    brand_html += 'alt="Atacadão"/>'
  brand_html += '<div class="pi-sidebar-title">PALLET<br/>INTELLIGENCE</div>'
  brand_html += '<div class="pi-sidebar-caption">'
  brand_html += "Business Intelligence<br/>com Python"
  brand_html += "</div>"
  brand_html += "</div>"
  st.sidebar.markdown(brand_html, unsafe_allow_html=True)

  # 🧭 NAVIGATION — Menu principal em botões, como no Conceito
  if "pi_pagina" not in st.session_state:
    st.session_state["pi_pagina"] = MENU[0][0]

  for pagina, icone in MENU:
    ativa = st.session_state["pi_pagina"] == pagina
    clicou = st.sidebar.button(
      icone + " " + pagina,
      key="pi_menu_" + pagina,
      type="primary" if ativa else "secondary",
      width="stretch",
    )
    if clicou:
      st.session_state["pi_pagina"] = pagina
      st.rerun()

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
  footer_html += "<strong>Powered by</strong>"
  footer_html += "<span>Python • Pandas<br/>Plotly • Streamlit</span>"
  footer_html += "</div>"
  footer_html += "</div>"

  # 🏷 SLOGAN — Assinatura institucional
  footer_html += '<div class="pi-sidebar-slogan">'
  footer_html += "Mais inteligência.<br/>"
  footer_html += "Mais controle.<br/>"
  footer_html += "<strong>Mais resultados.</strong>"
  footer_html += "</div>"

  # 🏢 INSTITUTIONAL IMAGE — Fotografia do Atacadão
  if imagem_base64:
    footer_html += '<div class="pi-sidebar-image-wrap">'
    footer_html += '<img class="pi-sidebar-image" '
    footer_html += 'src="data:image/jpeg;base64,' + imagem_base64 + '" '
    footer_html += 'alt="Unidade Atacadão"/>'
    footer_html += '<div class="pi-sidebar-image-overlay"></div>'
    footer_html += "</div>"
  footer_html += "</div>"  # 🔒 FOOTER CLOSURE

  # 🖥 FOOTER RENDERING — Renderização HTML
  st.sidebar.markdown(footer_html, unsafe_allow_html=True)

  # 📤 OUTPUT — Retorno da página selecionada
  return {"pagina": st.session_state["pi_pagina"]}
