import pandas as pd

# 📋 SCHEMA — Campos necessários para as métricas
COLUNAS_METRICAS = ("Qtd_Recebida", "Qtd_Devolvida")


def _preparar_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Normaliza quantidades sem modificar o DataFrame recebido."""
    dados = df.copy()
    for coluna in COLUNAS_METRICAS:
        if coluna not in dados.columns:
            raise ValueError(f"Coluna obrigatória ausente para métricas: {coluna}")
        dados[coluna] = pd.to_numeric(dados[coluna], errors="coerce").fillna(0)

    # 📊 DERIVED — Saldo nunca negativo; excedentes são tratados pela Auditoria
    if "Saldo_Retido" not in dados.columns:
        dados["Saldo_Retido"] = (dados["Qtd_Recebida"] - dados["Qtd_Devolvida"]).clip(lower=0)
    else:
        dados["Saldo_Retido"] = pd.to_numeric(dados["Saldo_Retido"], errors="coerce").fillna(0).clip(lower=0)
    return dados


def calcular_kpis(df: pd.DataFrame) -> dict:
    """Calcula os quatro indicadores consolidados da operação."""
    dados = _preparar_dataframe(df)
    recebido = int(dados["Qtd_Recebida"].sum())
    devolvido = int(dados["Qtd_Devolvida"].sum())
    retido = int(dados["Saldo_Retido"].sum())
    taxa = (devolvido / recebido * 100) if recebido > 0 else 0.0
    return {
        "total_recebido": recebido,
        "total_devolvido": devolvido,
        "saldo_retido": retido,
        "taxa_devolucao": round(taxa, 2),
    }


def saldo_por_fornecedor(df: pd.DataFrame) -> pd.DataFrame:
    """Agrupa o saldo retido por fornecedor em ordem decrescente."""
    dados = _preparar_dataframe(df)
    if "Fornecedor" not in dados.columns:
        raise ValueError("Coluna obrigatória ausente para agrupamento: Fornecedor")
    return (
        dados.groupby("Fornecedor", dropna=False, as_index=False)["Saldo_Retido"]
        .sum()
        .sort_values("Saldo_Retido", ascending=False)
        .reset_index(drop=True)
    )


def comparativo_tipo_palete(df: pd.DataFrame) -> pd.DataFrame:
    """Compara entradas, devoluções, saldo e taxa por tipo de palete."""
    dados = _preparar_dataframe(df)
    if "Tipo_Palete" not in dados.columns:
        raise ValueError("Coluna obrigatória ausente para agrupamento: Tipo_Palete")
    resultado = (
        dados.groupby("Tipo_Palete", dropna=False, as_index=False)
        .agg(
            Qtd_Recebida=("Qtd_Recebida", "sum"),
            Qtd_Devolvida=("Qtd_Devolvida", "sum"),
            Saldo_Retido=("Saldo_Retido", "sum"),
        )
    )
    denominador = resultado["Qtd_Recebida"].where(resultado["Qtd_Recebida"] > 0)
    resultado["Taxa_Devolucao"] = (
        resultado["Qtd_Devolvida"].div(denominador).fillna(0).mul(100).round(2)
    )
    return resultado


def movimentacao_por_data(df: pd.DataFrame) -> pd.DataFrame:
    """Consolida entradas e devoluções por data de entrada."""
    dados = _preparar_dataframe(df)
    if "Data_Entrada" not in dados.columns:
        raise ValueError("Coluna obrigatória ausente para movimentação: Data_Entrada")
    dados["Data_Entrada"] = pd.to_datetime(dados["Data_Entrada"], errors="coerce")
    return (
        dados.dropna(subset=["Data_Entrada"])
        .groupby("Data_Entrada", as_index=False)
        .agg(
            Qtd_Recebida=("Qtd_Recebida", "sum"),
            Qtd_Devolvida=("Qtd_Devolvida", "sum"),
        )
        .sort_values("Data_Entrada")
        .reset_index(drop=True)
    )
