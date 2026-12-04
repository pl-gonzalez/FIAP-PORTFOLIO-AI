
from pathlib import Path
from datetime import datetime, timezone

import os
import json
import hmac
import hashlib

from dotenv import load_dotenv

from services.database import conectar
from services.monitoramento import consultar


# --------------------------------------------------
# 1. CONFIGURACOES
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

load_dotenv(ROOT / ".env")


EVENTOS_PERMITIDOS = [
    "LOGIN_SUCESSO",
    "LOGIN_FALHA",
    "LOGOUT",
    "OCORRENCIA_CRIADA",
    "OCORRENCIA_ALTERADA"
]


def obter_chave():

    chave = os.getenv("AUDIT_SECRET")

    if not chave:
        raise ValueError(
            "Chave de auditoria nao configurada."
        )

    chave_bytes = bytes.fromhex(chave)

    if len(chave_bytes) != 32:
        raise ValueError(
            "Chave de auditoria invalida."
        )

    return chave_bytes


# --------------------------------------------------
# 2. GERAR CODIGO DE INTEGRIDADE
# --------------------------------------------------

def gerar_hash(
    id_evento,
    data_hora,
    usuario,
    evento,
    detalhes
):

    dados = {
        "id_evento": int(id_evento),
        "data_hora": data_hora.isoformat(
            timespec="microseconds"
        ),
        "usuario": usuario,
        "evento": evento,
        "detalhes": detalhes or ""
    }

    mensagem = json.dumps(
        dados,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":")
    )

    return hmac.new(
        obter_chave(),
        mensagem.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()


# --------------------------------------------------
# 3. INSERIR EVENTO
# --------------------------------------------------

def inserir_evento(
    cursor,
    usuario,
    evento,
    detalhes=None
):

    if evento not in EVENTOS_PERMITIDOS:

        raise ValueError(
            "Tipo de evento invalido."
        )

    usuario = str(
        usuario or "DESCONHECIDO"
    )[:100]

    detalhes = str(detalhes or "")[:1000]

    # Horario UTC sem informacao de fuso,
    # compativel com TIMESTAMP do Oracle.

    data_hora = datetime.now(
        timezone.utc
    ).replace(
            tzinfo=None,
            microsecond=0
    )

    id_retorno = cursor.var(int)

    sql = """
        INSERT INTO FT3_AUDITORIA (
            DATA_HORA,
            USUARIO,
            EVENTO,
            DETALHES,
            HASH_INTEGRIDADE
        )
        VALUES (
            :data_hora,
            :usuario,
            :evento,
            :detalhes,
            :hash_integridade
        )
        RETURNING ID_EVENTO INTO :id_retorno
    """

    cursor.execute(
        sql,
        {
            "data_hora": data_hora,
            "usuario": usuario,
            "evento": evento,
            "detalhes": detalhes,
            "hash_integridade": "0" * 64,
            "id_retorno": id_retorno
        }
    )

    id_evento = int(
        id_retorno.getvalue()[0]
    )

    hash_integridade = gerar_hash(
        id_evento,
        data_hora,
        usuario,
        evento,
        detalhes
    )

    cursor.execute(
        """
        UPDATE FT3_AUDITORIA
        SET HASH_INTEGRIDADE = :hash_integridade
        WHERE ID_EVENTO = :id_evento
        """,
        {
            "hash_integridade": hash_integridade,
            "id_evento": id_evento
        }
    )

    return id_evento


# --------------------------------------------------
# 4. REGISTRAR EVENTO COM TRANSACAO PROPRIA
# --------------------------------------------------

def registrar_evento(
    usuario,
    evento,
    detalhes=None
):

    with conectar() as conexao:

        try:

            with conexao.cursor() as cursor:

                id_evento = inserir_evento(
                    cursor,
                    usuario,
                    evento,
                    detalhes
                )

            conexao.commit()

            return id_evento

        except Exception:

            conexao.rollback()

            raise


# --------------------------------------------------
# 5. CONSULTAR EVENTOS
# --------------------------------------------------

def listar_eventos(evento=None):

    sql = """
        SELECT
            ID_EVENTO,
            DATA_HORA,
            USUARIO,
            EVENTO,
            DETALHES,
            HASH_INTEGRIDADE
        FROM FT3_AUDITORIA
        WHERE 1 = 1
    """

    parametros = {}

    if evento is not None:

        sql += " AND EVENTO = :evento"

        parametros["evento"] = evento

    sql += " ORDER BY ID_EVENTO DESC"

    return consultar(sql, parametros)


# --------------------------------------------------
# 6. VERIFICAR INTEGRIDADE
# --------------------------------------------------

def verificar_integridade():

    df = listar_eventos()

    resultados = []

    for _, registro in df.iterrows():

        hash_calculado = gerar_hash(
            registro["id_evento"],
            registro["data_hora"],
            registro["usuario"],
            registro["evento"],
            registro["detalhes"]
        )

        hash_armazenado = str(
            registro["hash_integridade"]
        )

        integro = hmac.compare_digest(
            hash_calculado,
            hash_armazenado
        )

        resultados.append(
            "INTEGRO" if integro else "ALTERADO"
        )

    df["integridade"] = resultados

    return df
