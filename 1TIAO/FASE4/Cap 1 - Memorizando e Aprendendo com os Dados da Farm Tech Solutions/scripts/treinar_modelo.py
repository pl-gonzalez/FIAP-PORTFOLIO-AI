
from pathlib import Path
import json

import pandas as pd
import joblib
import matplotlib.pyplot as plt

from sklearn.tree import DecisionTreeClassifier
from sklearn.tree import plot_tree

from sklearn.model_selection import (
    TimeSeriesSplit,
    cross_validate
)


# 1. CONFIGURACOES

ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "data"
MODELS_DIR = ROOT / "models"
GRAFICOS_DIR = ROOT / "graficos"

TRAIN_FILE = DATA_DIR / "dataset_treino.csv"

MODELS_DIR.mkdir(parents=True, exist_ok=True)
GRAFICOS_DIR.mkdir(parents=True, exist_ok=True)

TARGET = "estado_bomba"

RANDOM_STATE = 42


# 2. CONFIGURACAO DOS MODELOS

CONFIGURACOES = {
    "modelo_completo": [
        "temperatura",
        "umidade",
        "ph",
        "nitrogenio",
        "fosforo",
        "potassio"
    ],

    "modelo_reduzido": [
        "temperatura",
        "umidade"
    ]
}


# 3. CARREGAMENTO DOS DADOS

df = pd.read_csv(TRAIN_FILE)

y = df[TARGET].astype(int)

print("Iniciando treinamento...")
print(f"Registros de treinamento: {len(df)}")


# 4. VALIDACAO CRUZADA TEMPORAL

cv = TimeSeriesSplit(
    n_splits=5
)

metricas = {
    "accuracy": "accuracy",
    "balanced_accuracy": "balanced_accuracy",
    "precision": "precision",
    "recall": "recall",
    "f1": "f1"
}

resultados = []
modelos = {}
resultados_folds = []


# 5. TREINAMENTO DOS MODELOS

for nome, atributos in CONFIGURACOES.items():

    print("\n" + "=" * 50)
    print(f"MODELO: {nome}")
    print("=" * 50)

    X = df[atributos]

    modelo = DecisionTreeClassifier(
        max_depth=4,
        random_state=RANDOM_STATE
    )

    scores = cross_validate(
        modelo,
        X,
        y,
        cv=cv,
        scoring=metricas,
        error_score="raise"
    )

    resultado = {
        "modelo": nome,
        "total_atributos": len(atributos),
        "accuracy": scores["test_accuracy"].mean(),
        "balanced_accuracy": (
            scores["test_balanced_accuracy"].mean()
        ),
        "precision": scores["test_precision"].mean(),
        "recall": scores["test_recall"].mean(),
        "f1": scores["test_f1"].mean(),
        "f1_std": scores["test_f1"].std()
    }

    resultados.append(resultado)

    for fold in range(cv.n_splits):

        resultados_folds.append({
            "modelo": nome,
            "fold": fold + 1,
            "accuracy": scores["test_accuracy"][fold],
            "balanced_accuracy": (
                scores["test_balanced_accuracy"][fold]
            ),
            "precision": scores["test_precision"][fold],
            "recall": scores["test_recall"][fold],
            "f1": scores["test_f1"][fold]
        })

    print(f"Atributos: {atributos}")

    print(
        f"Acuracia media: "
        f"{resultado['accuracy']:.2%}"
    )

    print(
        f"Acuracia balanceada: "
        f"{resultado['balanced_accuracy']:.2%}"
    )

    print(
        f"Precisao media: "
        f"{resultado['precision']:.2%}"
    )

    print(
        f"Recall medio: "
        f"{resultado['recall']:.2%}"
    )

    print(
        f"F1-score medio: "
        f"{resultado['f1']:.2%}"
    )

    # Treinamento com todo o conjunto de treino

    modelo.fit(X, y)

    modelos[nome] = modelo


# 6. COMPARACAO DOS MODELOS

df_resultados = pd.DataFrame(resultados)

df_resultados = df_resultados.sort_values(
    by=["f1", "total_atributos"],
    ascending=[False, True]
).reset_index(drop=True)

df_resultados.to_csv(
    DATA_DIR / "resultados_validacao_cruzada.csv",
    index=False
)

pd.DataFrame(resultados_folds).to_csv(
    DATA_DIR / "resultados_folds.csv",
    index=False
)

print("\nCOMPARACAO DOS MODELOS")
print("-" * 50)

print(
    df_resultados.round(4).to_string(index=False)
)


# 7. SELECAO DO MELHOR MODELO

melhor_nome = df_resultados.iloc[0]["modelo"]

melhor_modelo = modelos[melhor_nome]

melhores_atributos = CONFIGURACOES[melhor_nome]

print("\nMODELO SELECIONADO")
print("-" * 50)

print(f"Modelo: {melhor_nome}")
print(f"Atributos: {melhores_atributos}")


# 8. IMPORTANCIA DOS ATRIBUTOS

importancia = pd.DataFrame({
    "atributo": melhores_atributos,
    "importancia": melhor_modelo.feature_importances_
})

importancia = importancia.sort_values(
    "importancia",
    ascending=False
)

importancia.to_csv(
    DATA_DIR / "importancia_atributos.csv",
    index=False
)

print("\nIMPORTANCIA DOS ATRIBUTOS")

print(importancia.to_string(index=False))


# 9. SALVAMENTO DO MODELO

joblib.dump(
    melhor_modelo,
    MODELS_DIR / "modelo_irrigacao.joblib"
)

metadados = {
    "modelo": melhor_nome,
    "algoritmo": "DecisionTreeClassifier",
    "atributos": melhores_atributos,
    "target": TARGET,
    "max_depth": 4,
    "random_state": RANDOM_STATE,
    "registros_treinamento": len(df),
    "validacao_cruzada": "TimeSeriesSplit",
    "n_splits": 5,
    "criterio_selecao": "f1",
    "probabilidade_chuva_treinamento": 30,
    "origem_dados": "SIMULACAO_PYTHON"
}

with open(
    MODELS_DIR / "metadados_modelo.json",
    "w",
    encoding="utf-8"
) as arquivo:

    json.dump(
        metadados,
        arquivo,
        indent=4,
        ensure_ascii=False
    )


# 10. GRAFICO DE COMPARACAO

df_grafico = df_resultados.set_index("modelo")

df_grafico[
    ["accuracy", "balanced_accuracy", "recall", "f1"]
].plot(
    kind="bar",
    figsize=(10, 5),
    rot=0
)

plt.title("Comparacao dos modelos - Validacao cruzada")
plt.ylabel("Pontuacao")
plt.xlabel("Modelo")
plt.ylim(0, 1.1)
plt.legend(loc="lower right")
plt.tight_layout()

plt.savefig(
    GRAFICOS_DIR / "05_comparacao_modelos.png",
    dpi=150
)

plt.close()


# 11. GRAFICO DE IMPORTANCIA

plt.figure(figsize=(8, 4))

plt.barh(
    importancia["atributo"],
    importancia["importancia"]
)

plt.gca().invert_yaxis()

plt.title("Importancia dos atributos")
plt.xlabel("Importancia relativa")
plt.tight_layout()

plt.savefig(
    GRAFICOS_DIR / "06_importancia_atributos.png",
    dpi=150
)

plt.close()


# 12. VISUALIZACAO DA ARVORE

plt.figure(figsize=(18, 9))

plot_tree(
    melhor_modelo,
    feature_names=melhores_atributos,
    class_names=[
        "Nao irrigar",
        "Irrigar"
    ],
    filled=True,
    rounded=True,
    fontsize=9
)

plt.title("Arvore de decisao - Irrigacao")
plt.tight_layout()

plt.savefig(
    GRAFICOS_DIR / "07_arvore_decisao.png",
    dpi=150
)

plt.close()


print("\nTREINAMENTO CONCLUIDO COM SUCESSO!")
print("\nModelo e metadados salvos na pasta models.")
print("Metricas salvas na pasta data.")
print("Graficos salvos na pasta graficos.")
