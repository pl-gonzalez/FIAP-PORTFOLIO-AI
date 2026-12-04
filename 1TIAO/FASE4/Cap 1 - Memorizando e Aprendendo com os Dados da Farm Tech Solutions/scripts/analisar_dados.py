
from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns


# 1. CONFIGURACOES

ROOT = Path(__file__).resolve().parent.parent

DATA = ROOT / "data"
GRAFICOS = ROOT / "graficos"

GRAFICOS.mkdir(exist_ok=True)

ARQUIVO_ENTRADA = DATA / "historico_leituras.csv"
ARQUIVO_SAIDA = DATA / "historico_leituras_tratado.csv"

VAZAO_LITROS_MINUTO = 8

sns.set_theme(style="whitegrid")

print("Iniciando analise dos dados...", flush=True)


# 2. CARREGAMENTO DOS DADOS

df = pd.read_csv(ARQUIVO_ENTRADA)

total_original = len(df)

df.columns = df.columns.str.strip()

df["data_hora"] = pd.to_datetime(
    df["data_hora"],
    errors="coerce"
)

colunas_numericas = [
    "temperatura",
    "umidade",
    "ph",
    "nitrogenio",
    "fosforo",
    "potassio",
    "prob_chuva",
    "estado_bomba",
    "duracao_bomba_segundos"
]

for coluna in colunas_numericas:
    df[coluna] = pd.to_numeric(
        df[coluna],
        errors="coerce"
    )


# 3. TRATAMENTO E VALIDACAO

df = df.replace([np.inf, -np.inf], np.nan)

df = df.dropna(
    subset=["data_hora"] + colunas_numericas
)

df = df.drop_duplicates(
    subset=["data_hora"]
)

df = df[
    df["temperatura"].between(-40, 80)
    & df["umidade"].between(0, 100)
    & df["ph"].between(0, 14)
    & df["nitrogenio"].isin([0, 1, 2, 3])
    & df["fosforo"].isin([0, 1, 2, 3])
    & df["potassio"].isin([0, 1, 2, 3])
    & df["prob_chuva"].between(0, 100)
    & df["estado_bomba"].isin([0, 1])
    & (
        df["duracao_bomba_segundos"]
        == df["estado_bomba"] * 2
    )
].copy()

df = df.sort_values("data_hora")
df = df.reset_index(drop=True)

if df.empty:
    raise ValueError("Nenhum registro valido encontrado.")

total_removido = total_original - len(df)


# 4. MEDIAS MOVEIS
# Seis leituras representam um dia de simulacao.

df["media_movel_umidade"] = (
    df["umidade"]
    .rolling(window=6, min_periods=1)
    .mean()
)

df["media_movel_ph"] = (
    df["ph"]
    .rolling(window=6, min_periods=1)
    .mean()
)


# 5. CONSUMO ESTIMADO DE AGUA

df["volume_agua_litros"] = (
    df["duracao_bomba_segundos"]
    / 60
    * VAZAO_LITROS_MINUTO
)

df["origem_dado"] = "SIMULACAO_PYTHON"


# 6. INDICADORES GERAIS

indicadores = {
    "total_registros": len(df),
    "registros_removidos": total_removido,
    "dias_monitorados": df["data_hora"].dt.date.nunique(),
    "temperatura_media": df["temperatura"].mean(),
    "umidade_media": df["umidade"].mean(),
    "umidade_minima": df["umidade"].min(),
    "umidade_maxima": df["umidade"].max(),
    "ph_medio": df["ph"].mean(),
    "ph_minimo": df["ph"].min(),
    "ph_maximo": df["ph"].max(),
    "total_acionamentos": df["estado_bomba"].sum(),
    "tempo_irrigacao_segundos": df["duracao_bomba_segundos"].sum(),
    "volume_total_litros": df["volume_agua_litros"].sum()
}

pd.DataFrame([indicadores]).to_csv(
    DATA / "indicadores_gerais.csv",
    index=False,
    float_format="%.2f"
)


# 7. INDICADORES DIARIOS

diario = df.groupby(
    df["data_hora"].dt.date
).agg(
    umidade_media=("umidade", "mean"),
    ph_medio=("ph", "mean"),
    acionamentos=("estado_bomba", "sum"),
    tempo_irrigacao_segundos=(
        "duracao_bomba_segundos", "sum"
    ),
    volume_agua_litros=("volume_agua_litros", "sum")
).reset_index()

diario = diario.rename(
    columns={"data_hora": "data"}
)

diario.to_csv(
    DATA / "indicadores_diarios.csv",
    index=False,
    float_format="%.2f"
)


# 8. GRAFICO 1 - SERIES TEMPORAIS

fig, ax = plt.subplots(
    2, 1,
    figsize=(12, 8),
    sharex=True
)

ax[0].plot(
    df["data_hora"],
    df["umidade"],
    alpha=0.35,
    label="Umidade"
)

ax[0].plot(
    df["data_hora"],
    df["media_movel_umidade"],
    label="Media movel"
)

ax[0].set_title("Evolucao da umidade")
ax[0].set_ylabel("Umidade (%)")
ax[0].legend()

ax[1].plot(
    df["data_hora"],
    df["ph"],
    alpha=0.35,
    label="pH"
)

ax[1].plot(
    df["data_hora"],
    df["media_movel_ph"],
    label="Media movel"
)

ax[1].set_title("Evolucao do pH")
ax[1].set_ylabel("pH")
ax[1].set_xlabel("Data")
ax[1].legend()

fig.autofmt_xdate()
plt.tight_layout()

plt.savefig(
    GRAFICOS / "01_series_temporais.png",
    dpi=150
)

plt.close()


# 9. GRAFICO 2 - UMIDADE E IRRIGACAO

plt.figure(figsize=(10, 5))

sns.scatterplot(
    data=df,
    x="temperatura",
    y="umidade",
    hue="estado_bomba",
    palette={0: "steelblue", 1: "orange"}
)

plt.axhline(
    50,
    linestyle="--",
    color="red",
    label="Limite de umidade"
)

plt.title("Temperatura, umidade e acionamento da bomba")
plt.xlabel("Temperatura (C)")
plt.ylabel("Umidade (%)")
plt.legend(title="Estado da bomba")
plt.tight_layout()

plt.savefig(
    GRAFICOS / "02_acionamento_bomba.png",
    dpi=150
)

plt.close()


# 10. GRAFICO 3 - DISTRIBUICAO DOS SENSORES

fig, ax = plt.subplots(
    1, 3,
    figsize=(14, 4)
)

sns.histplot(
    df["temperatura"],
    kde=True,
    ax=ax[0]
)

sns.histplot(
    df["umidade"],
    kde=True,
    ax=ax[1]
)

sns.histplot(
    df["ph"],
    kde=True,
    ax=ax[2]
)

ax[0].set_title("Temperatura")
ax[1].set_title("Umidade")
ax[2].set_title("pH")

plt.tight_layout()

plt.savefig(
    GRAFICOS / "03_distribuicao_sensores.png",
    dpi=150
)

plt.close()


# 11. GRAFICO 4 - MATRIZ DE CORRELACAO

variaveis = [
    "temperatura",
    "umidade",
    "ph",
    "nitrogenio",
    "fosforo",
    "potassio",
    "estado_bomba"
]

correlacao = df[variaveis].corr()

correlacao.to_csv(
    DATA / "matriz_correlacao.csv",
    float_format="%.4f"
)

plt.figure(figsize=(10, 8))

sns.heatmap(
    correlacao,
    annot=True,
    fmt=".2f",
    cmap="coolwarm",
    vmin=-1,
    vmax=1,
    center=0
)

plt.title("Matriz de correlacao dos sensores")
plt.tight_layout()

plt.savefig(
    GRAFICOS / "04_matriz_correlacao.png",
    dpi=150
)

plt.close()


# 12. EXPORTACAO DOS DADOS TRATADOS

df.to_csv(
    ARQUIVO_SAIDA,
    index=False,
    float_format="%.2f"
)


# 13. RESULTADOS NO TERMINAL

print("\nTRATAMENTO CONCLUIDO", flush=True)
print("-" * 45)

print(f"Registros originais: {total_original}")
print(f"Registros removidos: {total_removido}")
print(f"Registros validos: {len(df)}")

print("\nINDICADORES")
print("-" * 45)

for nome, valor in indicadores.items():
    print(f"{nome}: {valor:.2f}")

print("\nCORRELACAO")
print("-" * 45)

print(correlacao.round(2))

print("\nArquivos CSV gerados em:", DATA)
print("Graficos gerados em:", GRAFICOS)
print("\nAnalise finalizada!", flush=True)
