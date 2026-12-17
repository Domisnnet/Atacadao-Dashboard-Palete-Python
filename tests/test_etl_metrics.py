import pandas as pd
import pytest

from src.etl import processar_dados
from src.metrics import calcular_kpis, comparativo_tipo_palete, saldo_por_fornecedor


@pytest.fixture
def base_csv(tmp_path):
    caminho = tmp_path / "dados_palete.csv"
    caminho.write_text(
        "Data_Entrada,NF_Entrada,Fornecedor,Tipo_Palete,Qtd_Recebida,Qtd_Devolvida,NF_Devolucao_Ref\n"
        "2026-11-10,00123,Ambev,PBR,50,25,009001\n"
        "2026-11-10,12346,Coca-Cola,CHEP,40,40,9002\n"
        "2026-11-11,12347,Nestle,PBR,20,0,\n"
        "2026-11-12,12348,Unilever,CHEP,100,50,9003\n",
        encoding="utf-8",
    )
    return caminho


def test_processamento_e_kpis(base_csv):
    df = processar_dados(base_csv)

    assert df["NF_Entrada"].iloc[0] == "00123"
    assert df["NF_Devolucao_Ref"].iloc[0] == "009001"
    assert calcular_kpis(df) == {
        "total_recebido": 210,
        "total_devolvido": 115,
        "saldo_retido": 95,
        "taxa_devolucao": 54.76,
    }
    assert float(df["Valor_Retido"].sum()) == 5825.0


def test_agrupamentos_operacionais(base_csv):
    df = processar_dados(base_csv)
    por_fornecedor = saldo_por_fornecedor(df).set_index("Fornecedor")["Saldo_Retido"]
    por_tipo = comparativo_tipo_palete(df).set_index("Tipo_Palete")

    assert por_fornecedor.to_dict() == {
        "Unilever": 50,
        "Ambev": 25,
        "Nestle": 20,
        "Coca-Cola": 0,
    }
    assert por_tipo.loc["CHEP", "Saldo_Retido"] == 50
    assert por_tipo.loc["PBR", "Saldo_Retido"] == 45
    assert por_tipo.loc["CHEP", "Taxa_Devolucao"] == 64.29


def test_excesso_de_devolucao_nao_gera_saldo_negativo(tmp_path):
    caminho = tmp_path / "divergencia.csv"
    caminho.write_text(
        "Data_Entrada,NF_Entrada,Fornecedor,Tipo_Palete,Qtd_Recebida,Qtd_Devolvida,NF_Devolucao_Ref\n"
        "2026-11-10,12345,Fornecedor,PBR,10,13,9001\n",
        encoding="utf-8",
    )
    df = processar_dados(caminho)

    assert df.loc[0, "Saldo_Retido"] == 0
    assert df.loc[0, "Qtd_Excedente"] == 3
    assert df.loc[0, "Status_Devolucao"] == "Divergência"


def test_schema_invalido_apresenta_colunas_ausentes(tmp_path):
    caminho = tmp_path / "invalido.csv"
    caminho.write_text("Data_Entrada,Fornecedor\n2026-11-10,Ambev\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Colunas ausentes"):
        processar_dados(caminho)


def test_taxa_zero_quando_nao_ha_recebimentos():
    df = pd.DataFrame({"Qtd_Recebida": [0, 0], "Qtd_Devolvida": [0, 0]})
    assert calcular_kpis(df)["taxa_devolucao"] == 0


def test_quantidade_negativa_permanece_auditavel(tmp_path):
    caminho = tmp_path / "quantidade_negativa.csv"
    caminho.write_text(
        "Data_Entrada,NF_Entrada,Fornecedor,Tipo_Palete,Qtd_Recebida,Qtd_Devolvida,NF_Devolucao_Ref\n"
        "2026-11-10,12345,Fornecedor,PBR,-2,0,\n",
        encoding="utf-8",
    )
    df = processar_dados(caminho)

    assert df.loc[0, "Qtd_Recebida"] == -2
    assert df.loc[0, "Status_Devolucao"] == "Quantidade inválida"
