
from pathlib import Path

import numpy as np
import pandas as pd


# 1. CONFIGURACOES

ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "data"

INPUT_FILE = DATA_DIR / "dataset_oracle.csv"

OUTPUT_FILE = DATA_DIR / "dataset_ml.csv"

TRAIN_FILE = DATA_DIR / "dataset_treino.csv"

TEST_FILE = DATA_DIR / "dataset_teste.csv"

CORRELATION_FILE = DATA_DIR / "correlacao_atributos_ml.csv"


ATRIBUTOS = [
    "temperatura",
    "umidade",
    "ph",
    "nitrogenio",
    "fosforo",
    "potassio"
]

TARGET = "estado_bomba"

COLUNAS_NUMERICAS = ATRIBUTOS + [
    "prob_chuva",
    TARGET
]


# 2. CARREGAMENTO

df = pd.read_csv(INPUT_FILE)

total_original = len(df)

print("Preparando dataset...")

print(f"Registros originais: {total_original}")


# 3. CONVERSAO DOS TIPOS

df["data_hora"] = pd.to_datetime(
    df["data_hora"],
    errors="coerce"
)

for coluna in COLUNAS_NUMERICAS:

    df[coluna] = pd.to_numeric(
        df[coluna],
        errors="coerce"
    )

df = df.replace(
    [np.inf, -np.inf],
    np.nan
)


# 4. TRATAMENTO DE VALORES AUSENTES

colunas_obrigatorias = [
    "id_leitura",
    "data_hora"
] + COLUNAS_NUMERICAS

df = df.dropna(
    subset=colunas_obrigatorias
)


# 5. REMOCAO DE DUPLICIDADES

df = df.drop_duplicates(
    subset=["id_leitura"]
)


# 6. VALIDACAO DAS FAIXAS

df = df[
    df["temperatura"].between(-40, 80)
    & df["umidade"].between(0, 100)
    & df["ph"].between(0, 14)
    & df["nitrogenio"].isin([0, 1, 2, 3])
    & df["fosforo"].isin([0, 1, 2, 3])
    & df["potassio"].isin([0, 1, 2, 3])
    & df["prob_chuva"].between(0, 100)
    & df[TARGET].isin([0, 1])
].copy()


# 7. ORDENACAO CRONOLOGICA

df = df.sort_values(
    ["data_hora", "id_leitura"]
).reset_index(drop=True)

if df.empty:

    raise ValueError(
        "Nenhum registro valido encontrado."
    )

df[TARGET] = df[TARGET].astype(int)


# 8. DIVISAO TREINO E TESTE

indice_divisao = int(len(df) * 0.8)

treino = df.iloc[:indice_divisao].copy()

teste = df.iloc[indice_divisao:].copy()

if treino.empty or teste.empty:

    raise ValueError(
        "Dados insuficientes para treino e teste."
    )


# 9. ANALISE DOS ATRIBUTOS

print("\nATRIBUTOS CONSTANTES NO TREINO")
print("-" * 50)

for coluna in COLUNAS_NUMERICAS:

    if treino[coluna].nunique() <= 1:

        print(f"{coluna}: valor constante")


# 10. ANALISE DE CORRELACAO

# Utiliza apenas o conjunto de treinamento
# para evitar influencia dos dados de teste.

correlacao = treino[
    COLUNAS_NUMERICAS
].corr()

correlacao.to_csv(CORRELATION_FILE)

correlacao_target = (
    correlacao[TARGET]
    .drop(TARGET)
    .sort_values(
        key=lambda valores: valores.abs(),
        ascending=False
    )
)

print("\nCORRELACAO COM O ESTADO DA BOMBA")
print("-" * 50)

print(correlacao_target.round(4))


# 11. EXPORTACAO DOS DATASETS

df.to_csv(
    OUTPUT_FILE,
    index=False
)

treino.to_csv(
    TRAIN_FILE,
    index=False
)

teste.to_csv(
    TEST_FILE,
    index=False
)


# 12. RESULTADOS

print("\nPREPARACAO CONCLUIDA")
print("-" * 50)

print(f"Registros originais: {total_original}")
print(f"Registros validos: {len(df)}")
print(f"Registros removidos: {total_original - len(df)}")

print(f"\nRegistros de treinamento: {len(treino)}")
print(f"Registros de teste: {len(teste)}")

print("\nDISTRIBUICAO DAS CLASSES - TREINO")

print(
    treino[TARGET]
    .value_counts()
    .sort_index()
)

print("\nDISTRIBUICAO DAS CLASSES - TESTE")

print(
    teste[TARGET]
    .value_counts()
    .sort_index()
)

print("\nPERIODO DE TREINAMENTO")

print(treino["data_hora"].min())
print(treino["data_hora"].max())

print("\nPERIODO DE TESTE")

print(teste["data_hora"].min())
print(teste["data_hora"].max())

print("\nArquivos gerados:")

for arquivo in [
    OUTPUT_FILE,
    TRAIN_FILE,
    TEST_FILE,
    CORRELATION_FILE
]:

    print(arquivo)
