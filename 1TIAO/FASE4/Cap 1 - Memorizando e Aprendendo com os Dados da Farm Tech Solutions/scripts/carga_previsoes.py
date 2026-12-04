
from pathlib import Path
import sys
import json

import pandas as pd


# 1. CONFIGURACOES

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT))

from services.database import conectar


INPUT_FILE = ROOT / "data" / "previsoes_teste.csv"

METADATA_FILE = (
    ROOT / "models" / "metadados_modelo.json"
)

VERSAO_MODELO = "1.0"


# 2. CARREGAMENTO DOS DADOS

df = pd.read_csv(INPUT_FILE)

with open(
    METADATA_FILE,
    "r",
    encoding="utf-8"
) as arquivo:

    metadados = json.load(arquivo)

nome_modelo = metadados["modelo"]

print("Iniciando importacao das previsoes...")

print(f"Modelo: {nome_modelo}")
print(f"Versao: {VERSAO_MODELO}")
print(f"Total de previsoes: {len(df)}")


# 3. PREPARACAO DOS REGISTROS

registros = []

for _, linha in df.iterrows():

    registros.append({
        "id_leitura": int(linha["id_leitura"]),

        "modelo": nome_modelo,

        "versao": VERSAO_MODELO,

        "previsao": int(linha["previsao_ml"]),

        "probabilidade": round(
            float(linha["probabilidade_irrigacao"]),
            4
        )
    })


# 4. SQL DE IMPORTACAO

SQL = """
MERGE INTO FT3_PREVISOES P

USING (
    SELECT
        :id_leitura AS ID_LEITURA,
        :modelo AS MODELO,
        :versao AS VERSAO,
        :previsao AS PREVISAO,
        :probabilidade AS PROBABILIDADE
    FROM DUAL
) D

ON (
    P.ID_LEITURA = D.ID_LEITURA
    AND P.MODELO = D.MODELO
    AND P.VERSAO = D.VERSAO
)

WHEN NOT MATCHED THEN

    INSERT (
        ID_LEITURA,
        MODELO,
        VERSAO,
        PREVISAO,
        PROBABILIDADE
    )

    VALUES (
        D.ID_LEITURA,
        D.MODELO,
        D.VERSAO,
        D.PREVISAO,
        D.PROBABILIDADE
    )
"""


# 5. CONEXAO E IMPORTACAO

with conectar() as conexao:

    print("\nConectado ao Oracle!")

    try:

        with conexao.cursor() as cursor:

            cursor.executemany(
                SQL,
                registros
            )

            total_inserido = cursor.rowcount

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM FT3_PREVISOES
                WHERE MODELO = :modelo
                AND VERSAO = :versao
                """,
                modelo=nome_modelo,
                versao=VERSAO_MODELO
            )

            total_banco = cursor.fetchone()[0]

        conexao.commit()

    except Exception:

        conexao.rollback()

        raise


# 6. RESULTADOS

print("\nIMPORTACAO CONCLUIDA")
print("-" * 50)

print(f"Previsoes processadas: {len(registros)}")

print(f"Novas previsoes inseridas: {total_inserido}")

print(f"Previsoes armazenadas para o modelo: {total_banco}")
