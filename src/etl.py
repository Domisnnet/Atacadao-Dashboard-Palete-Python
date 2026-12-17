from pathlib import Path
from typing import Union

import pandas as pd

# 💰 FINANCIAL — Valores unitários de referência para estimativa
VALORES_UNITARIOS = {
    "PBR": 35.00,
    "CHEP": 85.00,
}

# 📋 SCHEMA — Colunas obrigatórias do arquivo de origem
COLUNAS_OBRIGATORIAS = [
    "Data_Entrada",
    "NF_Entrada",
    "Fornecedor",
    "Tipo_Palete",
    "Qtd_Recebida",
    "Qtd_Devolvida",
    "NF_Devolucao_Ref",
]


def processar_dados(caminho_csv: Union[str, Path]) -> pd.DataFrame:
    """Lê o CSV, valida sua estrutura e acrescenta campos operacionais."""
    caminho = Path(caminho_csv)
    if not caminho.is_file():
        raise FileNotFoundError(f"Arquivo de dados não encontrado: {caminho}")

    # 📥 EXTRACT — Leitura preservando zeros à esquerda nas notas fiscais
    df = pd.read_csv(
        caminho,
        dtype={"NF_Entrada": "string", "NF_Devolucao_Ref": "string"},
    )

    # 🛡️ VALIDATION — Verificação do contrato de dados
    colunas_ausentes = [coluna for coluna in COLUNAS_OBRIGATORIAS if coluna not in df.columns]
    if colunas_ausentes:
        faltantes = ", ".join(colunas_ausentes)
        raise ValueError(f"CSV fora do padrão. Colunas ausentes: {faltantes}")

    # 🧹 TRANSFORM — Normalização de tipos e textos
    df = df.copy()
    df["Data_Entrada"] = pd.to_datetime(df["Data_Entrada"], errors="coerce")
    for coluna in ("Qtd_Recebida", "Qtd_Devolvida"):
        df[coluna] = pd.to_numeric(df[coluna], errors="coerce").fillna(0).astype("int64")

    for coluna in ("NF_Entrada", "NF_Devolucao_Ref", "Fornecedor", "Tipo_Palete"):
        df[coluna] = df[coluna].astype("string").str.strip()
        df[coluna] = df[coluna].replace("", pd.NA)

    # 📊 DERIVED — Saldo operacional e divergências de quantidade
    diferenca = df["Qtd_Recebida"] - df["Qtd_Devolvida"]
    df["Saldo_Retido"] = diferenca.clip(lower=0).astype("int64")
    df["Qtd_Excedente"] = (-diferenca).clip(lower=0).astype("int64")
    df["Status_Devolucao"] = df.apply(_classificar_status, axis=1)

    # ⏳ AGING — Idade das pendências em dias
    hoje = pd.Timestamp.now().normalize()
    dias = (hoje - df["Data_Entrada"]).dt.days
    df["Dias_Retido"] = dias.fillna(0).clip(lower=0).astype("int64")
    df["Faixa_Aging"] = df.apply(_classificar_aging_linha, axis=1)

    # 💰 FINANCIAL — Exposição estimada somente sobre saldo positivo
    tipos_normalizados = df["Tipo_Palete"].str.upper()
    df["Valor_Unitario"] = tipos_normalizados.map(VALORES_UNITARIOS).fillna(0.0)
    df["Valor_Retido"] = df["Saldo_Retido"] * df["Valor_Unitario"]

    return df


def _classificar_status(linha: pd.Series) -> str:
    """Classifica a devolução sem ocultar quantidade devolvida em excesso."""
    recebida = int(linha["Qtd_Recebida"])
    devolvida = int(linha["Qtd_Devolvida"])

    if recebida < 0 or devolvida < 0:
        return "Quantidade inválida"
    if devolvida > recebida:
        return "Divergência"
    if devolvida == 0:
        return "Pendente"
    if devolvida < recebida:
        return "Parcial"
    return "Devolvido"


def _classificar_aging(dias: int) -> str:
    """Converte a idade de uma pendência em uma faixa operacional."""
    if dias <= 7:
        return "0-7 dias"
    if dias <= 15:
        return "8-15 dias"
    if dias <= 30:
        return "16-30 dias"
    return "30+ dias"


def _classificar_aging_linha(linha: pd.Series) -> str:
    if int(linha["Saldo_Retido"]) <= 0:
        return "Sem pendência"
    if pd.isna(linha["Data_Entrada"]):
        return "Data não informada"
    return _classificar_aging(int(linha["Dias_Retido"]))
