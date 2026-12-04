
from pathlib import Path
from datetime import datetime, timedelta
import json

import joblib
import pandas as pd

from services.monitoramento import consultar


# --------------------------------------------------
# 1. CONFIGURACOES
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

MODEL_FILE = ROOT / "models" / "modelo_irrigacao.joblib"

METADATA_FILE = ROOT / "models" / "metadados_modelo.json"

METRICS_FILE = ROOT / "data" / "metricas_teste.csv"

CV_FILE = ROOT / "data" / "resultados_validacao_cruzada.csv"


# --------------------------------------------------
# 2. CARREGAR MODELO
# --------------------------------------------------

def carregar_modelo():

    modelo = joblib.load(MODEL_FILE)

    with open(
        METADATA_FILE,
        "r",
        encoding="utf-8"
    ) as arquivo:

        metadados = json.load(arquivo)

    return modelo, metadados


# --------------------------------------------------
# 3. EXECUTAR PREVISAO
# --------------------------------------------------

def prever_irrigacao(temperatura, umidade):

    if not -40 <= temperatura <= 80:
        raise ValueError("Temperatura invalida.")

    if not 0 <= umidade <= 100:
        raise ValueError("Umidade invalida.")

    modelo, metadados = carregar_modelo()

    dados = pd.DataFrame([{
        "temperatura": temperatura,
        "umidade": umidade
    }])

    dados = dados[metadados["atributos"]]

    previsao = int(modelo.predict(dados)[0])

    indice_classe = list(modelo.classes_).index(1)

    probabilidade = float(
        modelo.predict_proba(dados)[0][indice_classe]
    )

    return {
        "previsao": previsao,
        "probabilidade": probabilidade,
        "modelo": metadados["modelo"]
    }


# --------------------------------------------------
# 4. REGRA FIXA DA FASE 2
# --------------------------------------------------

def regra_fixa(
    temperatura,
    umidade,
    prob_chuva=30
):

    irrigar = (
        umidade < 50
        or (
            temperatura > 35
            and umidade < 70
        )
    ) and prob_chuva < 60

    return int(irrigar)


# --------------------------------------------------
# 5. CONSULTAR PREVISOES NO ORACLE
# --------------------------------------------------

def listar_previsoes(
    id_talhao=None,
    data_inicio=None,
    data_fim=None
):

    sql = """
        SELECT
            P.ID_PREVISAO,
            P.ID_LEITURA,
            P.MODELO,
            P.VERSAO,
            P.DATA_HORA AS DATA_PREVISAO,
            L.DATA_HORA AS DATA_LEITURA,
            T.NOME AS TALHAO,
            L.TEMPERATURA,
            L.UMIDADE,
            L.PROB_CHUVA,
            L.ESTADO_BOMBA,
            P.PREVISAO,
            P.PROBABILIDADE,

            CASE
                WHEN P.PREVISAO = L.ESTADO_BOMBA
                THEN 1
                ELSE 0
            END AS ACERTO

        FROM FT3_PREVISOES P

        INNER JOIN FT3_LEITURAS L
            ON P.ID_LEITURA = L.ID_LEITURA

        INNER JOIN FT3_TALHOES T
            ON L.ID_TALHAO = T.ID_TALHAO

        WHERE 1 = 1
    """

    parametros = {}

    if id_talhao is not None:

        sql += " AND L.ID_TALHAO = :id_talhao"

        parametros["id_talhao"] = int(id_talhao)

    if data_inicio is not None:

        sql += " AND L.DATA_HORA >= :data_inicio"

        parametros["data_inicio"] = datetime.combine(
            data_inicio,
            datetime.min.time()
        )

    if data_fim is not None:

        sql += " AND L.DATA_HORA < :data_fim"

        parametros["data_fim"] = datetime.combine(
            data_fim + timedelta(days=1),
            datetime.min.time()
        )

    sql += " ORDER BY L.DATA_HORA"

    return consultar(sql, parametros)


# --------------------------------------------------
# 6. METRICAS DO MODELO
# --------------------------------------------------

def carregar_metricas():

    return pd.read_csv(METRICS_FILE)


def carregar_validacao_cruzada():

    return pd.read_csv(CV_FILE)
