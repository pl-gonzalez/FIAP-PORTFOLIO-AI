
from pathlib import Path
import sys

import pandas as pd


# 1. CONFIGURACOES

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT))

from services.database import conectar


OUTPUT_DIR = ROOT / "data"
OUTPUT_FILE = OUTPUT_DIR / "dataset_oracle.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# 2. CONSULTA SQL

SQL = """
    SELECT
        l.ID_LEITURA,
        c.NOME_CULTURA,
        l.DATA_HORA,
        l.TEMPERATURA,
        l.UMIDADE,
        l.PH,
        l.NITROGENIO,
        l.FOSFORO,
        l.POTASSIO,
        l.PROB_CHUVA,
        l.ESTADO_BOMBA,
        l.ORIGEM_DADO
    FROM FT3_LEITURAS l
    JOIN FT3_CULTURAS c
        ON l.ID_CULTURA = c.ID_CULTURA
    ORDER BY l.DATA_HORA, l.ID_LEITURA
"""


# 3. EXTRACAO DOS DADOS

def extrair_dados():

    print("Conectando ao Oracle...")

    with conectar() as conexao:

        print("Conexao realizada!")

        with conexao.cursor() as cursor:

            print("Consultando historico da Fase 3...")

            cursor.execute(SQL)

            colunas = [
                coluna[0].lower()
                for coluna in cursor.description
            ]

            registros = cursor.fetchall()

    df = pd.DataFrame(
        registros,
        columns=colunas
    )

    return df


# 4. EXECUCAO

def main():

    df = extrair_dados()

    if df.empty:
        raise ValueError(
            "Nenhum registro encontrado no Oracle."
        )

    df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8"
    )

    print("\nEXTRACAO CONCLUIDA")
    print("-" * 50)

    print(f"Total de registros: {len(df)}")
    print(f"Total de colunas: {len(df.columns)}")

    print(f"Data inicial: {df['data_hora'].min()}")
    print(f"Data final: {df['data_hora'].max()}")

    print("\nDistribuicao do estado da bomba:")

    print(
        df["estado_bomba"]
        .value_counts()
        .sort_index()
    )

    print("\nOrigem dos dados:")

    print(
        df["origem_dado"].value_counts()
    )

    print("\nValores ausentes por coluna:")

    print(df.isna().sum())

    print(f"\nArquivo gerado: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
