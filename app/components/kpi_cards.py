import pandas as pd
import streamlit as st
from src.metrics import calcular_kpis

ICONES = {
  "pacote": (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M21 8l-9-5-9 5v8l9 5 9-5V8z"/>'
    '<path d="M3 8l9 5 9-5"/><path d="M12 13v8"/></svg>'
  ),
  "check": (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
    '<circle cx="12" cy="12" r="9"/><path d="M8.5 12.5l2.5 2.5 5-5.5"/></svg>'
  ),
  "alerta": (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M12 3L2 20h20L12 3z"/><path d="M12 10v5"/>'
    '<circle cx="12" cy="17.6" r="0.6" fill="currentColor"/></svg>'
  ),
  "percentual": (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round">'
    '<path d="M19 5L5 19"/><circle cx="7" cy="7" r="2.6"/>'
    '<circle cx="17" cy="17" r="2.6"/></svg>'
  )
}

def _formatar_inteiro(valor: int) -> str: return f"{valor:,}".replace(",", ".")

def _serie_diaria(df, coluna: str, ultimos: int = 14) -> list:
  if "Data_Entrada" not in df.columns or coluna not in df.columns:
    return []
  serie = (
    df.dropna(subset=["Data_Entrada"])
    .groupby("Data_Entrada")[coluna] .sum() .sort_index() .tail(ultimos)
  )
  return [float(v) for v in serie.tolist()]

def _serie_saldo_diario(df, ultimos: int = 14) -> list:
  """Calcula o saldo diário (Recebido - Devolvido) para o sparkline."""
  if "Data_Entrada" not in df.columns:
    return []
  diario = (
    df.dropna(subset=["Data_Entrada"])
    .groupby("Data_Entrada") .agg({"Qtd_Recebida": "sum", "Qtd_Devolvida": "sum"}) 
    .sort_index() .tail(ultimos)
  )
  return (diario["Qtd_Recebida"] - diario["Qtd_Devolvida"]).tolist()

def _delta_periodo(df, coluna: str):
  """Compara os últimos 7 dias com os 7 dias anteriores."""
  if "Data_Entrada" not in df.columns or coluna not in df.columns:
    return None
  df_data = df.dropna(subset=["Data_Entrada"]).copy()
  if df_data.empty:
    return None
  df_data["Data_Entrada"] = pd.to_datetime(df_data["Data_Entrada"])
  data_max = df_data["Data_Entrada"].max()
  # Últimos 7 dias
  inicio_atual = data_max - pd.Timedelta(days=6)
  atual = float(df_data[df_data["Data_Entrada"] >= inicio_atual][coluna].sum())
  # 7 dias anteriores
  inicio_anterior = inicio_atual - pd.Timedelta(days=7)
  anterior = float(df_data[
    (df_data["Data_Entrada"] >= inicio_anterior) & (df_data["Data_Entrada"] < inicio_atual)
  ][coluna].sum())
  if anterior <= 0:
    return None
  return (atual - anterior) / anterior * 100

def _spark_barras(valores: list, cor: str) -> str:
  if not valores:
    return '<div class="pi-kpi-spark"></div>'
  maior = max(valores) or 1
  barras = "".join(
    f'<span style="height:{max(12, v / maior * 100):.0f}%; background:{cor};"></span>' for v in valores
  )
  return f'<div class="pi-kpi-spark">{barras}</div>'

def _delta_html(delta, inverter: bool = False) -> str:
  if delta is None:
    return ""
  subiu = delta >= 0
  bom = (not subiu) if inverter else subiu
  classe = "pi-delta-up" if bom else "pi-delta-down"
  seta = "↑" if subiu else "↓"
  texto = f"{abs(delta):.1f}%".replace(".", ",")
  return f'<span class="pi-kpi-delta {classe}">{seta} {texto}</span>'

def render_kpi_cards(df_filtrado) -> None:
  """Quatro KPIs da Visão Executiva, como no Conceito."""
  kpis = calcular_kpis(df_filtrado)
  cards = [
    {
      "classe": "pi-kpi-blue",
      "icone_classe": "pi-kpi-icon-blue",
      "icone": ICONES["pacote"],
      "rotulo": "Total Recebido",
      "valor": _formatar_inteiro(kpis["total_recebido"]),
      "descricao": "Paletes de entrada",
      "serie": _serie_diaria(df_filtrado, "Qtd_Recebida"),
      "cor": "#19A7FF",
      "delta": _delta_html(_delta_periodo(df_filtrado, "Qtd_Recebida")),
    },
    {
      "classe": "pi-kpi-green",
      "icone_classe": "pi-kpi-icon-green",
      "icone": ICONES["check"],
      "rotulo": "Total Devolvido",
      "valor": _formatar_inteiro(kpis["total_devolvido"]),
      "descricao": "Paletes devolvidos",
      "serie": _serie_diaria(df_filtrado, "Qtd_Devolvida"),
      "cor": "#27D978",
      "delta": _delta_html(_delta_periodo(df_filtrado, "Qtd_Devolvida")),
    },
    {
      "classe": "pi-kpi-orange",
      "icone_classe": "pi-kpi-icon-orange",
      "icone": ICONES["alerta"],
      "rotulo": "Saldo Retido",
      "valor": _formatar_inteiro(kpis["saldo_retido"]),
      "descricao": "Paletes pendentes",
      "serie": _serie_saldo_diario(df_filtrado),  # ← corrigido
      "cor": "#FF8500",
      "delta": _delta_html(_delta_periodo(df_filtrado, "Qtd_Recebida"), inverter=True),
    },
    {
      "classe": "pi-kpi-purple",
      "icone_classe": "pi-kpi-icon-purple",
      "icone": ICONES["percentual"],
      "rotulo": "Taxa de Devolução",
      "valor": f'{kpis["taxa_devolucao"]:.1f}%'.replace(".", ","),
      "descricao": "Devolvido ÷ recebido",
      "serie": _serie_diaria(df_filtrado, "Qtd_Devolvida"),
      "cor": "#8A48F5",
      "delta": _delta_html(_delta_periodo(df_filtrado, "Qtd_Devolvida")),
    }
    ]

  html = ['<div class="pi-kpi-grid">']
  for card in cards:
    html.append(f'''
      <div class="pi-kpi-card {card["classe"]}">
        <div class="pi-kpi-top">
            <div class="pi-kpi-icon {card["icone_classe"]}">{card["icone"]}</div>
            <div class="pi-kpi-copy">
                <div class="pi-kpi-label">{card["rotulo"]}</div>
                <div class="pi-kpi-value-row">
                  <span class="pi-kpi-value">{card["valor"]}</span>{card["delta"]}
                </div>
                <div class="pi-kpi-sub">{card["descricao"]}</div>
            </div>
            {_spark_barras(card["serie"], card["cor"])}
        </div>
      </div>'''
    )
  html.append("</div>")
  st.markdown("".join(html), unsafe_allow_html=True)
