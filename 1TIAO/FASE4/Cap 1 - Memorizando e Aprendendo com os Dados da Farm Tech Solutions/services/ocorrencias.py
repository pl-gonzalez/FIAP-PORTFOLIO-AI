
from datetime import datetime, timedelta

import pandas as pd

from services.database import conectar


# --------------------------------------------------
# 1. CONFIGURACOES
# --------------------------------------------------

TIPOS_OCORRENCIA = [
    "PRAGA",
    "DOENCA",
    "GEADA",
    "DEFICIENCIA_NUTRICIONAL",
    "ESTRESSE_HIDRICO",
    "OUTROS"
]

GRAVIDADES = [
    "BAIXA",
    "MEDIA",
    "ALTA",
    "CRITICA"
]


# --------------------------------------------------
# 2. LISTAR TALHOES
# --------------------------------------------------

def listar_talhoes():

    sql = """
        SELECT
            T.ID_TALHAO,
            T.NOME,
            C.NOME_CULTURA
        FROM FT3_TALHOES T
        INNER JOIN FT3_CULTURAS C
            ON T.ID_CULTURA = C.ID_CULTURA
        ORDER BY T.NOME
    """

    with conectar() as conexao:

        with conexao.cursor() as cursor:

            cursor.execute(sql)

            colunas = [
                coluna[0].lower()
                for coluna in cursor.description
            ]

            return pd.DataFrame(
                cursor.fetchall(),
                columns=colunas
            )


# --------------------------------------------------
# 3. VALIDAR OCORRENCIA
# --------------------------------------------------

def validar_ocorrencia(
    id_talhao,
    data_hora,
    tipo,
    gravidade,
    observacao
):

    if id_talhao is None or int(id_talhao) <= 0:
        raise ValueError("Talhao invalido.")

    if not isinstance(data_hora, datetime):
        raise ValueError("Data e hora invalidas.")

    if tipo not in TIPOS_OCORRENCIA:
        raise ValueError("Tipo de ocorrencia invalido.")

    if gravidade not in GRAVIDADES:
        raise ValueError("Gravidade invalida.")

    if observacao and len(observacao) > 1000:
        raise ValueError(
            "A observacao deve ter ate 1000 caracteres."
        )


# --------------------------------------------------
# 4. CADASTRAR OCORRENCIA
# --------------------------------------------------

def cadastrar_ocorrencia(
    id_talhao,
    data_hora,
    tipo,
    gravidade,
    observacao=None
):

    validar_ocorrencia(
        id_talhao,
        data_hora,
        tipo,
        gravidade,
        observacao
    )

    sql = """
        INSERT INTO FT3_OCORRENCIAS (
            ID_TALHAO,
            DATA_HORA,
            TIPO,
            GRAVIDADE,
            OBSERVACAO
        )
        VALUES (
            :id_talhao,
            :data_hora,
            :tipo,
            :gravidade,
            :observacao
        )
    """

    with conectar() as conexao:

        try:

            with conexao.cursor() as cursor:

                cursor.execute(
                    sql,
                    id_talhao=int(id_talhao),
                    data_hora=data_hora,
                    tipo=tipo,
                    gravidade=gravidade,
                    observacao=observacao
                )

            conexao.commit()

        except Exception:

            conexao.rollback()
            raise


# --------------------------------------------------
# 5. LISTAR OCORRENCIAS
# --------------------------------------------------

def listar_ocorrencias(
    id_talhao=None,
    tipo=None,
    data_inicio=None,
    data_fim=None
):

    sql = """
        SELECT
            O.ID_OCORRENCIA,
            O.ID_TALHAO,
            T.NOME AS TALHAO,
            O.DATA_HORA,
            O.TIPO,
            O.GRAVIDADE,
            O.OBSERVACAO

        FROM FT3_OCORRENCIAS O

        INNER JOIN FT3_TALHOES T
            ON O.ID_TALHAO = T.ID_TALHAO

        WHERE 1 = 1
    """

    parametros = {}

    if id_talhao is not None:

        sql += " AND O.ID_TALHAO = :id_talhao"

        parametros["id_talhao"] = int(id_talhao)

    if tipo is not None:

        sql += " AND O.TIPO = :tipo"

        parametros["tipo"] = tipo

    if data_inicio is not None:

        sql += " AND O.DATA_HORA >= :data_inicio"

        parametros["data_inicio"] = datetime.combine(
            data_inicio,
            datetime.min.time()
        )

    if data_fim is not None:

        sql += " AND O.DATA_HORA < :data_fim"

        parametros["data_fim"] = datetime.combine(
            data_fim + timedelta(days=1),
            datetime.min.time()
        )

    sql += " ORDER BY O.DATA_HORA DESC"

    with conectar() as conexao:

        with conexao.cursor() as cursor:

            cursor.execute(sql, parametros)

            colunas = [
                coluna[0].lower()
                for coluna in cursor.description
            ]

            return pd.DataFrame(
                cursor.fetchall(),
                columns=colunas
            )


# --------------------------------------------------
# 6. ATUALIZAR OCORRENCIA
# --------------------------------------------------

def atualizar_ocorrencia(
    id_ocorrencia,
    id_talhao,
    data_hora,
    tipo,
    gravidade,
    observacao=None
):

    validar_ocorrencia(
        id_talhao,
        data_hora,
        tipo,
        gravidade,
        observacao
    )

    sql = """
        UPDATE FT3_OCORRENCIAS

        SET
            ID_TALHAO = :id_talhao,
            DATA_HORA = :data_hora,
            TIPO = :tipo,
            GRAVIDADE = :gravidade,
            OBSERVACAO = :observacao

        WHERE ID_OCORRENCIA = :id_ocorrencia
    """

    with conectar() as conexao:

        try:

            with conexao.cursor() as cursor:

                cursor.execute(
                    sql,
                    id_ocorrencia=int(id_ocorrencia),
                    id_talhao=int(id_talhao),
                    data_hora=data_hora,
                    tipo=tipo,
                    gravidade=gravidade,
                    observacao=observacao
                )

                if cursor.rowcount == 0:

                    raise ValueError(
                        "Ocorrencia nao encontrada."
                    )

            conexao.commit()

        except Exception:

            conexao.rollback()
            raise
