
from pathlib import Path
import os

import pandas as pd
import oracledb
from dotenv import load_dotenv


# 1. CONFIGURACOES

ROOT = Path(__file__).resolve().parent.parent

load_dotenv(ROOT / ".env")

ARQUIVO = ROOT / "data" / "historico_leituras_tratado.csv"

CULTURA = "Cana-de-acucar"
VAZAO_LITROS_MINUTO = 8


# 2. CARREGAMENTO DO CSV

print("Carregando arquivo CSV...", flush=True)

df = pd.read_csv(
    ARQUIVO,
    parse_dates=["data_hora"]
)

print(f"Registros encontrados: {len(df)}", flush=True)


# 3. CONEXAO COM ORACLE

print("Conectando ao Oracle...", flush=True)

conexao = oracledb.connect(
    user=os.getenv("ORACLE_USER"),
    password=os.getenv("ORACLE_PASSWORD"),
    dsn=os.getenv("ORACLE_DSN")
)

print("Conexao realizada!", flush=True)

cursor = conexao.cursor()


try:

    # 4. CADASTRO DA CULTURA

    print("Cadastrando cultura...", flush=True)

    cursor.execute("""
        MERGE INTO FT3_CULTURAS c
        USING (
            SELECT :nome AS nome FROM dual
        ) origem
        ON (c.NOME_CULTURA = origem.nome)

        WHEN NOT MATCHED THEN
            INSERT (
                NOME_CULTURA,
                UMIDADE_MIN,
                UMIDADE_MAX,
                PH_MIN,
                PH_MAX
            )
            VALUES (
                origem.nome,
                50,
                70,
                5.5,
                6.8
            )
    """, nome=CULTURA)

    cursor.execute("""
        SELECT ID_CULTURA
        FROM FT3_CULTURAS
        WHERE NOME_CULTURA = :nome
    """, nome=CULTURA)

    id_cultura = int(cursor.fetchone()[0])

    print(f"ID da cultura: {id_cultura}", flush=True)


    # 5. PREPARACAO DAS LEITURAS

    leituras = []

    for linha in df.itertuples(index=False):

        leituras.append({
            "id_cultura": id_cultura,
            "data_hora": linha.data_hora.to_pydatetime(),
            "temperatura": float(linha.temperatura),
            "umidade": float(linha.umidade),
            "ph": float(linha.ph),
            "nitrogenio": int(linha.nitrogenio),
            "fosforo": int(linha.fosforo),
            "potassio": int(linha.potassio),
            "prob_chuva": float(linha.prob_chuva),
            "estado_bomba": int(linha.estado_bomba),
            "origem_dado": str(linha.origem_dado)
        })


    # 6. CARGA DAS LEITURAS EM LOTE

    print("Importando leituras...", flush=True)

    sql_leituras = """
        MERGE INTO FT3_LEITURAS l

        USING (
            SELECT
                :id_cultura AS id_cultura,
                :data_hora AS data_hora
            FROM dual
        ) origem

        ON (
            l.ID_CULTURA = origem.id_cultura
            AND l.DATA_HORA = origem.data_hora
        )

        WHEN NOT MATCHED THEN

            INSERT (
                ID_CULTURA,
                DATA_HORA,
                TEMPERATURA,
                UMIDADE,
                PH,
                NITROGENIO,
                FOSFORO,
                POTASSIO,
                PROB_CHUVA,
                ESTADO_BOMBA,
                ORIGEM_DADO
            )

            VALUES (
                origem.id_cultura,
                origem.data_hora,
                :temperatura,
                :umidade,
                :ph,
                :nitrogenio,
                :fosforo,
                :potassio,
                :prob_chuva,
                :estado_bomba,
                :origem_dado
            )
    """

    cursor.setinputsizes(
        data_hora=oracledb.DB_TYPE_TIMESTAMP
    )

    cursor.executemany(sql_leituras, leituras)

    print(
        f"Novas leituras inseridas: {cursor.rowcount}",
        flush=True
    )


    # 7. RECUPERACAO DOS IDS DAS LEITURAS

    cursor.execute("""
        SELECT ID_LEITURA, DATA_HORA
        FROM FT3_LEITURAS
        WHERE ID_CULTURA = :id_cultura
    """, id_cultura=id_cultura)

    ids_leituras = {
        data_hora: int(id_leitura)
        for id_leitura, data_hora in cursor.fetchall()
    }


    # 8. PREPARACAO DOS EVENTOS DE IRRIGACAO

    eventos = []

    for linha in df.itertuples(index=False):

        if linha.estado_bomba == 1:

            data_hora = linha.data_hora.to_pydatetime()

            duracao = float(
                linha.duracao_bomba_segundos
            )

            volume = round(
                duracao / 60 * VAZAO_LITROS_MINUTO,
                4
            )

            eventos.append({
                "id_leitura": ids_leituras[data_hora],
                "duracao": duracao,
                "volume": volume
            })


    # 9. CARGA DOS EVENTOS DE IRRIGACAO

    print("Importando eventos de irrigacao...", flush=True)

    sql_irrigacao = """
        MERGE INTO FT3_IRRIGACAO i

        USING (
            SELECT :id_leitura AS id_leitura
            FROM dual
        ) origem

        ON (i.ID_LEITURA = origem.id_leitura)

        WHEN NOT MATCHED THEN

            INSERT (
                ID_LEITURA,
                DURACAO_SEGUNDOS,
                VOLUME_LITROS
            )

            VALUES (
                origem.id_leitura,
                :duracao,
                :volume
            )
    """

    if eventos:

        cursor.executemany(sql_irrigacao, eventos)

        print(
            f"Novos eventos inseridos: {cursor.rowcount}",
            flush=True
        )


    # 10. CONFIRMACAO DA TRANSACAO

    conexao.commit()

    print("\nCarga concluida com sucesso!", flush=True)


    # 11. VALIDACAO FINAL

    tabelas = [
        "FT3_CULTURAS",
        "FT3_LEITURAS",
        "FT3_IRRIGACAO"
    ]

    print("\nREGISTROS NO ORACLE")
    print("-" * 40)

    for tabela in tabelas:

        cursor.execute(
            f"SELECT COUNT(*) FROM {tabela}"
        )

        total = cursor.fetchone()[0]

        print(f"{tabela}: {total}", flush=True)


except Exception as erro:

    conexao.rollback()

    print(f"Erro durante a carga: {erro}", flush=True)

    raise


finally:

    cursor.close()
    conexao.close()

    print("\nConexao encerrada.", flush=True)
