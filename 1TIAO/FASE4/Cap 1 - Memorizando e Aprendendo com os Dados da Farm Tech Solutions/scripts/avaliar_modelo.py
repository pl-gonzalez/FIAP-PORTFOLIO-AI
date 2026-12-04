
from pathlib import Path
import json

import pandas as pd
import joblib
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)


# 1. CONFIGURACOES

ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "data"
MODELS_DIR = ROOT / "models"
GRAFICOS_DIR = ROOT / "graficos"

TEST_FILE = DATA_DIR / "dataset_teste.csv"

MODEL_FILE = MODELS_DIR / "modelo_irrigacao.joblib"

METADATA_FILE = MODELS_DIR / "metadados_modelo.json"


# 2. CARREGAMENTO DO MODELO

modelo = joblib.load(MODEL_FILE)

with open(
    METADATA_FILE,
    "r",
    encoding="utf-8"
) as arquivo:

    metadados = json.load(arquivo)

atributos = metadados["atributos"]

print("Modelo carregado com sucesso!")

print(f"Atributos utilizados: {atributos}")


# 3. CARREGAMENTO DOS DADOS DE TESTE

df = pd.read_csv(TEST_FILE)

X = df[atributos]

y_real = df["estado_bomba"].astype(int)

print(f"Registros de teste: {len(df)}")


# 4. PREVISOES DO MODELO

df["previsao_ml"] = modelo.predict(X)

indice_classe_positiva = list(
    modelo.classes_
).index(1)

df["probabilidade_irrigacao"] = (
    modelo.predict_proba(X)[:, indice_classe_positiva]
)


# 5. REGRA FIXA DA FASE 2

def regra_fixa(linha):

    temperatura = linha["temperatura"]

    umidade = linha["umidade"]

    prob_chuva = linha["prob_chuva"]

    necessidade_irrigacao = (
        umidade < 50
        or (
            temperatura > 35
            and umidade < 70
        )
    )

    if necessidade_irrigacao and prob_chuva < 60:

        return 1

    return 0


df["previsao_regra_fixa"] = df.apply(
    regra_fixa,
    axis=1
)


# 6. BASELINE

df["previsao_baseline"] = 0


# 7. CALCULO DAS METRICAS

def calcular_metricas(nome, y_previsto):

    return {
        "estrategia": nome,

        "accuracy": accuracy_score(
            y_real,
            y_previsto
        ),

        "balanced_accuracy": balanced_accuracy_score(
            y_real,
            y_previsto
        ),

        "precision": precision_score(
            y_real,
            y_previsto,
            zero_division=0
        ),

        "recall": recall_score(
            y_real,
            y_previsto,
            zero_division=0
        ),

        "f1": f1_score(
            y_real,
            y_previsto,
            zero_division=0
        )
    }


resultados = [

    calcular_metricas(
        "Baseline",
        df["previsao_baseline"]
    ),

    calcular_metricas(
        "Regra fixa",
        df["previsao_regra_fixa"]
    ),

    calcular_metricas(
        "Machine Learning",
        df["previsao_ml"]
    )
]

df_metricas = pd.DataFrame(resultados)


# 8. COMPARACAO DAS ESTRATEGIAS

print("\nCOMPARACAO DAS ESTRATEGIAS")
print("-" * 70)

print(
    df_metricas.round(4).to_string(index=False)
)


# 9. MATRIZ DE CONFUSAO

matriz = confusion_matrix(
    y_real,
    df["previsao_ml"],
    labels=[0, 1]
)

print("\nMATRIZ DE CONFUSAO")
print("-" * 50)

print(matriz)

vn, fp, fn, vp = matriz.ravel()

print(f"Verdadeiros negativos: {vn}")
print(f"Falsos positivos: {fp}")
print(f"Falsos negativos: {fn}")
print(f"Verdadeiros positivos: {vp}")


# 10. RELATORIO DE CLASSIFICACAO

print("\nRELATORIO DE CLASSIFICACAO")

print(
    classification_report(
        y_real,
        df["previsao_ml"],
        labels=[0, 1],
        target_names=[
            "Nao irrigar",
            "Irrigar"
        ],
        zero_division=0
    )
)


# 11. CONCORDANCIA COM A REGRA FIXA

df["concordancia_regra_ml"] = (
    df["previsao_ml"]
    == df["previsao_regra_fixa"]
)

concordancia = df[
    "concordancia_regra_ml"
].mean()

print(
    f"\nConcordancia ML e regra fixa: "
    f"{concordancia:.2%}"
)

df["previsao_correta"] = (
    df["previsao_ml"]
    == df["estado_bomba"]
)


# 12. EXPORTACAO DOS RESULTADOS

df.to_csv(
    DATA_DIR / "previsoes_teste.csv",
    index=False
)

df_metricas.to_csv(
    DATA_DIR / "metricas_teste.csv",
    index=False
)

df_divergencias = df[
    ~df["concordancia_regra_ml"]
]

df_divergencias.to_csv(
    DATA_DIR / "divergencias_modelo.csv",
    index=False
)

pd.DataFrame(
    matriz,
    index=["Real 0", "Real 1"],
    columns=["Previsto 0", "Previsto 1"]
).to_csv(
    DATA_DIR / "matriz_confusao.csv"
)


# 13. GRAFICO DA MATRIZ DE CONFUSAO

plt.figure(figsize=(7, 5))

sns.heatmap(
    matriz,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=[
        "Nao irrigar",
        "Irrigar"
    ],
    yticklabels=[
        "Nao irrigar",
        "Irrigar"
    ]
)

plt.title("Matriz de confusao - Modelo de irrigacao")

plt.xlabel("Classe prevista")
plt.ylabel("Classe real")

plt.tight_layout()

plt.savefig(
    GRAFICOS_DIR / "08_matriz_confusao.png",
    dpi=150
)

plt.close()


# 14. GRAFICO DE COMPARACAO

df_metricas.set_index("estrategia")[
    [
        "accuracy",
        "balanced_accuracy",
        "precision",
        "recall",
        "f1"
    ]
].plot(
    kind="bar",
    figsize=(12, 6),
    rot=0
)

plt.title("Comparacao das estrategias de irrigacao")

plt.ylabel("Pontuacao")
plt.xlabel("Estrategia")

plt.ylim(0, 1.1)

plt.legend(loc="lower right")

plt.tight_layout()

plt.savefig(
    GRAFICOS_DIR / "09_comparacao_estrategias.png",
    dpi=150
)

plt.close()


# 15. COMPARACAO TEMPORAL

df["data_hora"] = pd.to_datetime(
    df["data_hora"]
)

plt.figure(figsize=(15, 5))

plt.step(
    df["data_hora"],
    df["estado_bomba"],
    where="mid",
    label="Historico",
    linewidth=2
)

plt.scatter(
    df["data_hora"],
    df["previsao_ml"],
    label="Previsao ML",
    marker="x",
    alpha=0.8
)

plt.title("Estado historico e previsao de irrigacao")

plt.xlabel("Data")

plt.ylabel("Estado da bomba")

plt.yticks(
    [0, 1],
    ["Nao irrigar", "Irrigar"]
)

plt.legend()

plt.xticks(rotation=45)

plt.tight_layout()

plt.savefig(
    GRAFICOS_DIR / "10_previsoes_temporais.png",
    dpi=150
)

plt.close()


# 16. RESULTADO FINAL

print("\nAVALIACAO CONCLUIDA!")

print(f"Total de previsoes: {len(df)}")

print(
    f"Previsoes corretas: "
    f"{df['previsao_correta'].sum()}"
)

print(
    f"Divergencias entre ML e regra fixa: "
    f"{len(df_divergencias)}"
)

print("\nResultados exportados para a pasta data.")

print("Graficos exportados para a pasta graficos.")
