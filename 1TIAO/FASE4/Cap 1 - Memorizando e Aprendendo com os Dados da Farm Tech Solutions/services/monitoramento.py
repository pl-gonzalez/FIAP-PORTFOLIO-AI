
from datetime import datetime, timedelta

import pandas as pd

from services.database import conectar


# --------------------------------------------------
# 1. EXECUTAR CONSULTAS
# --------------------------------------------------

def consultar(sql, parametros=None):

    with conectar() as conexao:

        with conexao.cursor() as cursor:

            cursor.execute(sql, parametros or {})

            colunas = [
                coluna[0].lower()
                for coluna in cursor.description
            ]

            return pd.DataFrame(
                cursor.fetchall(),
                columns=colunas
            )


# --------------------------------------------------
# 2. INDICADORES GERAIS
# --------------------------------------------------

def obter_indicadores():

    sql = """
        SELECT
            (SELECT COUNT(*)
             FROM FT3_CULTURAS) AS total_culturas,

            (SELECT COUNT(*)
             FROM FT3_TALHOES) AS total_talhoes,

            (SELECT COUNT(*)
             FROM FT3_SENSORES
             WHERE ATIVO = 1) AS total_sensores,

            (SELECT COUNT(*)
             FROM FT3_LEITURAS) AS total_leituras,

            (SELECT COUNT(*)
             FROM FT3_IRRIGACAO) AS total_irrigacoes,

            (SELECT COUNT(*)
             FROM FT3_OCORRENCIAS) AS total_ocorrencias,

            (SELECT COUNT(*)
             FROM FT3_PREVISOES) AS total_previsoes,

            (SELECT NVL(SUM(VOLUME_LITROS), 0)
             FROM FT3_IRRIGACAO) AS volume_total,

            (SELECT AVG(UMIDADE)
             FROM FT3_LEITURAS) AS umidade_media,

            (SELECT AVG(TEMPERATURA)
             FROM FT3_LEITURAS) AS temperatura_media

        FROM DUAL
    """

    return consultar(sql).iloc[0].to_dict()


# --------------------------------------------------
# 3. CONSULTAR LEITURAS
# --------------------------------------------------

def listar_leituras(
    id_talhao=None,
    data_inicio=None,
    data_fim=None
):

    sql = """
        SELECT
            L.ID_LEITURA,
            L.ID_TALHAO,
            T.NOME AS TALHAO,
            C.NOME_CULTURA,
            L.DATA_HORA,
            L.TEMPERATURA,
            L.UMIDADE,
            L.PH,
            L.NITROGENIO,
            L.FOSFORO,
            L.POTASSIO,
            L.PROB_CHUVA,
            L.ESTADO_BOMBA,
            L.ORIGEM_DADO,

            NVL(I.DURACAO_SEGUNDOS, 0)
                AS DURACAO_SEGUNDOS,

            NVL(I.VOLUME_LITROS, 0)
                AS VOLUME_LITROS

        FROM FT3_LEITURAS L

        INNER JOIN FT3_TALHOES T
            ON L.ID_TALHAO = T.ID_TALHAO

        INNER JOIN FT3_CULTURAS C
            ON L.ID_CULTURA = C.ID_CULTURA

        LEFT JOIN FT3_IRRIGACAO I
            ON L.ID_LEITURA = I.ID_LEITURA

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
# 4. PERIODO DO HISTORICO
# --------------------------------------------------

def obter_periodo_historico():

    sql = """
        SELECT
            MIN(DATA_HORA) AS data_inicio,
            MAX(DATA_HORA) AS data_fim
        FROM FT3_LEITURAS
    """

    return consultar(sql).iloc[0].to_dict()


# --------------------------------------------------
# 5. OCORRENCIAS POR TIPO
# --------------------------------------------------

def ocorrencias_por_tipo():

    sql = """
        SELECT
            TIPO,
            COUNT(*) AS TOTAL
        FROM FT3_OCORRENCIAS
        GROUP BY TIPO
        ORDER BY TOTAL DESC
    """

    return consultar(sql)


# --------------------------------------------------
# 6. DESEMPENHO DO MACHINE LEARNING
# --------------------------------------------------

def obter_desempenho_modelo():

    sql = """
        SELECT
            P.MODELO,
            P.VERSAO,

            COUNT(*) AS TOTAL_PREVISOES,

            SUM(
                CASE
                    WHEN P.PREVISAO = L.ESTADO_BOMBA
                    THEN 1
                    ELSE 0
                END
            ) AS ACERTOS,

            ROUND(
                AVG(
                    CASE
                        WHEN P.PREVISAO = L.ESTADO_BOMBA
                        THEN 1
                        ELSE 0
                    END
                ) * 100,
                2
            ) AS ACURACIA

        FROM FT3_PREVISOES P

        INNER JOIN FT3_LEITURAS L
            ON P.ID_LEITURA = L.ID_LEITURA

        GROUP BY P.MODELO, P.VERSAO

        ORDER BY P.MODELO, P.VERSAO
    """

    return consultar(sql)
