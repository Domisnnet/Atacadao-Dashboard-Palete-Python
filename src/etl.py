import pandas as pd
from datetime import datetime

# ⚙ CONFIG — Valores de Referência para Financeiro
VALOR_PBR = 35.00
VALOR_CHEP = 85.00

# 📂 ETL — Processamento dos Dados
def processar_dados(caminho_csv: str) -> pd.DataFrame:
  """Lê o CSV bruto e cria as colunas derivadas do Dashboard"""
  df = pd.read_csv(caminho_csv)

  # 🧹 LIMPEZA — Tipos corretos
  df["Data_Entrada"] = pd.to_datetime(df["Data_Entrada"], errors="coerce")
  df["Qtd_Recebida"] = pd.to_numeric(df["Qtd_Recebida"], errors="coerce").fillna(0).astype(int)
  df["Qtd_Devolvida"] = pd.to_numeric(df["Qtd_Devolvida"], errors="coerce").fillna(0).astype(int)
  df["NF_Entrada"] = df["NF_Entrada"].astype(str)
  df["NF_Devolucao_Ref"] = df["NF_Devolucao_Ref"].astype(str)

  # 📊 DERIVADAS — Saldo e Status
  df["Saldo_Retido"] = df["Qtd_Recebida"] - df["Qtd_Devolvida"]
  df["Status_Devolucao"] = df.apply(_classificar_status, axis=1)

  # ⏳ AGING — Dias retido no CD
  hoje = pd.Timestamp(datetime.now().date())
  df["Dias_Retido"] = (hoje - df["Data_Entrada"]).dt.days.fillna(0).astype(int)
  df["Faixa_Aging"] = df["Dias_Retido"].apply(_classificar_aging)

  # 💰 FINANCEIRO — Valor retido estimado
  # É ESSE TRECHO QUE ESTAVA FALTANDO NO SEU ETL ANTIGO
  df["Valor_Unitario"] = df["Tipo_Palete"].apply(
    lambda tipo: VALOR_CHEP if str(tipo).upper() == "CHEP" else VALOR_PBR
  )
  df["Valor_Retido"] = df["Saldo_Retido"] * df["Valor_Unitario"]
  return df

# 🏷 HELPER — Classificação de Status
def _classificar_status(linha) -> str:
  """Classifica o status a partir de Recebida x Devolvida"""
  recebida = linha["Qtd_Recebida"]
  devolvida = linha["Qtd_Devolvida"]
  if devolvida == 0: return "Pendente"
  if devolvida < recebida: return "Parcial"
  return "Devolvido"

# ⏳ HELPER — Faixa de Aging
def _classificar_aging(dias: int) -> str:
  """Classifica os dias retidos em faixas Operacionais"""
  if dias <= 7: return "0-7 dias"
  if dias <= 15: return "8-15 dias"
  if dias <= 30: return "16-30 dias"
  return "30+ dias"
