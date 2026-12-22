import streamlit as st
from src.metrics import calcular_kpis

def _formatar_inteiro(valor: int) -> str:
  """Formata inteiro com ponto como separador de milhar."""
  return f"{valor:,}".replace(",", ".")

def _serie_diaria(df, coluna: str, ultimos: int = 14) -> list:
  """Soma diária da coluna, últimos dias com movimentação."""
  if "Data_Entrada" not in df.columns:
    return []
  serie = (
    df.dropna(subset=["Data_Entrada"])
    .groupby("Data_Entrada")[coluna] .sum() .sort_index() .tail(ultimos)
  )
  return [float(valor) for valor in serie.tolist()]

def _delta_periodo(df, coluna: str):
  """Variação percentual da segunda metade do período contra a primeira."""
  if "Data_Entrada" not in df.columns:
    return None
  df_data = df.dropna(subset=["Data_Entrada"]).sort_values("Data_Entrada")
  if df_data.empty:
    return None
  meio = df_data["Data_Entrada"].min() + (
    df_data["Data_Entrada"].max() - df_data["Data_Entrada"].min()
  ) / 2
  primeira = float(df_data[df_data["Data_Entrada"] <= meio][coluna].sum())
  segunda = float(df_data[df_data["Data_Entrada"] > meio][coluna].sum())
  if primeira <= 0:
    return None
  return (segunda - primeira) / primeira * 100

def _spark_barras(valores: list, cor: str) -> str:
  """Mini gráfico de barras do card, como no Conceito."""
  if not valores:
    return ""
  maior = max(valores) or 1
  spark_html = ""
  spark_html += '<div class="pi-kpi-spark">'
  for valor in valores:
    altura = max(12, valor / maior * 100)
    spark_html += '<span style="height: ' + f"{altura:.0f}" + "%; background: " + cor + ';"></span>'
  spark_html += "</div>"
  return spark_html

def _delta_html(delta, inverter: bool = False) -> str:
  """Delta com seta e cor semântica. Saldo subindo é ruim, inverte."""
  if delta is None:
    return ""
  subiu = delta >= 0
  bom = (not subiu) if inverter else subiu
  classe = "pi-delta-up" if bom else "pi-delta-down"
  seta = "↑" if subiu else "↓"
  texto = f"{abs(delta):.1f}%".replace(".", ",")
  return '<span class="pi-kpi-delta ' + classe + '">' + seta + " " + texto + "</span>"

def render_kpi_cards(df_filtrado) -> None:
  """Renderiza os quatro KPIs principais da visão executiva."""
  kpis = calcular_kpis(df_filtrado)
  cards = [
    {
      "classe": "pi-kpi-blue", "icone_classe": "pi-kpi-icon-blue",
      "icone": "📦", "rotulo": "Total Recebido",
      "valor": _formatar_inteiro(kpis["total_recebido"]),
      "descricao": "Paletes de entrada",
      "serie": _serie_diaria(df_filtrado, "Qtd_Recebida"),
      "cor": "#19A7FF",
      "delta": _delta_html(_delta_periodo(df_filtrado, "Qtd_Recebida"))
    },
    {
      "classe": "pi-kpi-green", "icone_classe": "pi-kpi-icon-green",
      "icone": "✓", "rotulo": "Total Devolvido",
      "valor": _formatar_inteiro(kpis["total_devolvido"]),
      "descricao": "Paletes devolvidos",
      "serie": _serie_diaria(df_filtrado, "Qtd_Devolvida"),
      "cor": "#27D978",
      "delta": _delta_html(_delta_periodo(df_filtrado, "Qtd_Devolvida"))
    },
    {
      "classe": "pi-kpi-orange", "icone_classe": "pi-kpi-icon-orange",
      "icone": "⚠", "rotulo": "Saldo Retido",
      "valor": _formatar_inteiro(kpis["saldo_retido"]),
      "descricao": "Paletes pendentes",
      "serie": _serie_diaria(df_filtrado, "Saldo_Retido"),
      "cor": "#FF8500",
      "delta": _delta_html(_delta_periodo(df_filtrado, "Saldo_Retido"), inverter=True)
    },
    {
      "classe": "pi-kpi-purple", "icone_classe": "pi-kpi-icon-purple",
      "icone": "%", "rotulo": "Taxa de Devolução",
      "valor": f'{kpis["taxa_devolucao"]:.1f}%'.replace(".", ","),
      "descricao": "Devolvido ÷ recebido",
      "serie": _serie_diaria(df_filtrado, "Qtd_Devolvida"),
      "cor": "#8A48F5",
      "delta": ""
    }
  ]

  kpi_html = ""
  kpi_html += '<div class="pi-kpi-grid">'
  for card in cards:
    kpi_html += '<div class="pi-kpi-card ' + card["classe"] + '">'
    kpi_html += '<div class="pi-kpi-top">'
    kpi_html += '<div class="pi-kpi-icon ' + card["icone_classe"] + '">' + card["icone"] + "</div>"
    kpi_html += '<div class="pi-kpi-copy">'
    kpi_html += '<div class="pi-kpi-label">' + card["rotulo"] + "</div>"
    kpi_html += '<div class="pi-kpi-value-row">'
    kpi_html += '<span class="pi-kpi-value">' + card["valor"] + "</span>"
    kpi_html += card["delta"]
    kpi_html += "</div>"
    kpi_html += '<div class="pi-kpi-sub">' + card["descricao"] + "</div>"
    kpi_html += "</div>"
    kpi_html += _spark_barras(card["serie"], card["cor"])
    kpi_html += "</div>"
    kpi_html += "</div>"
  kpi_html += "</div>"

  st.markdown(kpi_html, unsafe_allow_html=True)
