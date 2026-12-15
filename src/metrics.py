import pandas as pd

def _preparar_dataframe(df: pd.DataFrame) -> pd.DataFrame:  
  """Prepara uma cópia para os cálculos analíticos"""
  dados = df.copy()
  dados["Qtd_Recebida"] = pd.to_numeric(dados["Qtd_Recebida"], errors="coerce").fillna(0)
  dados["Qtd_Devolvida"] = pd.to_numeric(dados["Qtd_Devolvida"], errors="coerce").fillna(0)
  dados["Saldo_Retido"] = (dados["Qtd_Recebida"] - dados["Qtd_Devolvida"])
  return dados

def calcular_kpis(df: pd.DataFrame) -> dict:
  """Calcula os indicadores gerais"""
  dados = _preparar_dataframe(df)
  recebido = int(dados["Qtd_Recebida"].sum())
  devolvido = int(dados["Qtd_Devolvida"].sum())
  retido = int(dados["Saldo_Retido"].sum())
  taxa_devolucao = ((devolvido / recebido) * 100 if recebido > 0 else 0)
  return {
    "total_recebido": recebido,
    "total_devolvido": devolvido,
    "saldo_retido": retido,
    "taxa_devolucao": round(taxa_devolucao, 2)
  }

def saldo_por_fornecedor(df: pd.DataFrame) -> pd.DataFrame:
  """Agrupa o saldo retido por Fornecedor"""
  dados = _preparar_dataframe(df)
  resultado = (
    dados.groupby("Fornecedor", as_index=False)
    ["Saldo_Retido"] .sum() .sort_values("Saldo_Retido", ascending=False)
  )
  return resultado.reset_index(drop=True)

def comparativo_tipo_palete(df: pd.DataFrame) -> pd.DataFrame:
  """Compara recebimentos e devoluções por tipo de palete"""
  dados = _preparar_dataframe(df)
  resultado = (
    dados.groupby("Tipo_Palete", as_index=False)
    .agg(
      Qtd_Recebida=("Qtd_Recebida", "sum"),
      Qtd_Devolvida=("Qtd_Devolvida", "sum"),
      Saldo_Retido=("Saldo_Retido", "sum")
    )
  )
  resultado["Taxa_Devolucao"] = (
    resultado["Qtd_Devolvida"]
    .div(resultado["Qtd_Recebida"].where(resultado["Qtd_Recebida"] > 0))
    .fillna(0) .mul(100) .round(2)
  )
  return resultado

def movimentacao_por_data(df: pd.DataFrame) -> pd.DataFrame:
  """Consolida as movimentações por data de entrada"""
  dados = _preparar_dataframe(df)
  dados["Data_Entrada"] = pd.to_datetime(dados["Data_Entrada"], errors="coerce")
  resultado = (
    dados.dropna(subset=["Data_Entrada"])
    .groupby("Data_Entrada", as_index=False)
    .agg(Qtd_Recebida=("Qtd_Recebida", "sum"), Qtd_Devolvida=("Qtd_Devolvida", "sum"))
    .sort_values("Data_Entrada")
  )
  return resultado.reset_index(drop=True)
