import pandas as pd
import streamlit as st

# 🎨 STATUS — Classe da pílula por status de devolução
CLASSES_STATUS = {
  "Pendente": "pi-status-pendente",
  "Parcial": "pi-status-parcial",
  "Devolvido": "pi-status-devolvido",
  "Divergência": "pi-status-divergencia",
  "Quantidade inválida": "pi-status-divergencia"
}

def _texto(valor: object, padrao: str = "Não informado") -> str:
  """Texto seguro para exibição, sem NaN vazando para a tela."""
  if valor is None or (isinstance(valor, float) and pd.isna(valor)):
    return padrao
  texto = str(valor).strip()
  return texto if texto else padrao

def render_tabela_rastreamento(df_filtrado, limite: int = 8) -> None:
  """Apresenta a relação de notas fiscais e seus saldos de paletes."""
  if df_filtrado.empty:
    st.info("Nenhum registro encontrado para os filtros selecionados.")
    return

  df_exibicao = (
    df_filtrado.sort_values("Saldo_Retido", ascending=False)
    .head(limite)
    .copy()
  )
  pendencias = int((df_filtrado["Saldo_Retido"] > 0).sum())

  tabela_html = ""
  tabela_html += '<div class="pi-table-head">'
  tabela_html += '<span class="pi-table-head-title">Status de Rastreamento</span>'
  if pendencias:
    tabela_html += '<span class="pi-pendencias-badge">⚠ '
    tabela_html += str(pendencias) + " Pendências em Destaque</span>"
  tabela_html += "</div>"

  tabela_html += '<table class="pi-table"><thead><tr>'
  tabela_html += "<th>NF de Entrada</th><th>Fornecedor</th><th>Tipo de Palete</th>"
  tabela_html += "<th>Saldo Retido</th><th>Status da Devolução</th>"
  tabela_html += "</tr></thead><tbody>"

  for _, linha in df_exibicao.iterrows():
    status = _texto(linha.get("Status_Devolucao"), "—")
    classe = CLASSES_STATUS.get(status, "pi-status-parcial")
    tabela_html += "<tr>"
    tabela_html += "<td>" + _texto(linha.get("NF_Entrada"), "—") + "</td>"
    tabela_html += "<td>" + _texto(linha.get("Fornecedor")) + "</td>"
    tabela_html += "<td>" + _texto(linha.get("Tipo_Palete")) + "</td>"
    tabela_html += "<td><strong>" + str(int(linha.get("Saldo_Retido", 0))) + " un</strong></td>"
    tabela_html += '<td><span class="pi-status ' + classe + '">' + status + "</span></td>"
    tabela_html += "</tr>"

  tabela_html += "</tbody></table>"
  st.markdown(tabela_html, unsafe_allow_html=True)

def render_dataframe(df: pd.DataFrame, mensagem_vazia: str = "Nenhum registro encontrado.") -> None:
  """Renderiza tabelas auxiliares com estado vazio padronizado."""
  if df.empty:
    st.info(mensagem_vazia)
    return
  st.dataframe(df, width="stretch", hide_index=True)
