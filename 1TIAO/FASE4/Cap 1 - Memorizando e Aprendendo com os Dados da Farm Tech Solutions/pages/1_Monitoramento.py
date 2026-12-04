
import pandas as pd
import streamlit as st
from services.auth import exigir_autenticacao

from services.monitoramento import (
    listar_leituras,
    obter_periodo_historico
)

from services.ocorrencias import listar_talhoes


# --------------------------------------------------
# 1. CONFIGURACAO DA PAGINA
# --------------------------------------------------

st.set_page_config(
    page_title="Monitoramento Agricola",
    page_icon="📊",
    layout="wide"
)

exigir_autenticacao()

st.title("📊 Monitoramento agrícola")

st.caption(
    "Acompanhamento das condições ambientais, "
    "nutrientes e histórico de irrigação."
)


# --------------------------------------------------
# 2. CARREGAMENTO INICIAL
# --------------------------------------------------

try:

    df_talhoes = listar_talhoes()

    periodo = obter_periodo_historico()

except Exception:

    st.error("Não foi possível consultar o Oracle.")
    st.stop()


if df_talhoes.empty:

    st.warning("Nenhum talhão cadastrado.")
    st.stop()


if pd.isna(periodo["data_inicio"]):

    st.warning("Nenhuma leitura disponível.")
    st.stop()


talhoes = {
    int(linha["id_talhao"]): linha["nome"]
    for _, linha in df_talhoes.iterrows()
}


data_minima = pd.to_datetime(
    periodo["data_inicio"]
).date()

data_maxima = pd.to_datetime(
    periodo["data_fim"]
).date()


# --------------------------------------------------
# 3. FILTROS
# --------------------------------------------------

st.subheader("Filtros de monitoramento")

col1, col2, col3 = st.columns(3)

id_talhao = col1.selectbox(
    "Talhão",
    options=list(talhoes.keys()),
    format_func=lambda x: talhoes[x]
)

data_inicio = col2.date_input(
    "Data inicial",
    value=data_minima,
    min_value=data_minima,
    max_value=data_maxima
)

data_fim = col3.date_input(
    "Data final",
    value=data_maxima,
    min_value=data_minima,
    max_value=data_maxima
)


if data_inicio > data_fim:

    st.warning("O período selecionado é inválido.")
    st.stop()


# --------------------------------------------------
# 4. CONSULTAR LEITURAS
# --------------------------------------------------

try:

    df = listar_leituras(
        id_talhao=id_talhao,
        data_inicio=data_inicio,
        data_fim=data_fim
    )

except Exception:

    st.error("Não foi possível consultar as leituras.")
    st.stop()


if df.empty:

    st.info("Nenhuma leitura encontrada no período.")
    st.stop()


df["data_hora"] = pd.to_datetime(df["data_hora"])

df = df.sort_values("data_hora")

df["data"] = df["data_hora"].dt.date

df["status_bomba"] = df["estado_bomba"].map({
    0: "DESLIGADA",
    1: "LIGADA"
})


# --------------------------------------------------
# 5. INDICADORES
# --------------------------------------------------

st.divider()

st.subheader("Indicadores do período")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total de leituras",
    len(df)
)

col2.metric(
    "Umidade média",
    f'{df["umidade"].mean():.2f}%'
)

col3.metric(
    "Temperatura média",
    f'{df["temperatura"].mean():.2f} °C'
)


col4, col5, col6 = st.columns(3)

col4.metric(
    "pH médio",
    f'{df["ph"].mean():.2f}'
)

col5.metric(
    "Acionamentos da bomba",
    int(df["estado_bomba"].sum())
)

col6.metric(
    "Volume estimado de água",
    f'{df["volume_litros"].sum():.2f} L'
)

st.divider()


# --------------------------------------------------
# 6. ABAS
# --------------------------------------------------

aba_sensores, aba_irrigacao, aba_dados = st.tabs([
    "Sensores",
    "Irrigação",
    "Dados históricos"
])


# --------------------------------------------------
# 7. MONITORAMENTO DOS SENSORES
# --------------------------------------------------

with aba_sensores:

    st.subheader("Variação temporal dos sensores")

    df_temporal = df.set_index("data_hora")

    st.markdown("#### Umidade do solo (%)")

    st.line_chart(
        df_temporal[["umidade"]]
    )

    st.markdown("#### Temperatura (°C)")

    st.line_chart(
        df_temporal[["temperatura"]]
    )

    st.markdown("#### pH do solo")

    st.line_chart(
        df_temporal[["ph"]]
    )

    st.divider()

    st.subheader("Monitoramento de nutrientes")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Nitrogênio médio",
        f'{df["nitrogenio"].mean():.2f}'
    )

    col2.metric(
        "Fósforo médio",
        f'{df["fosforo"].mean():.2f}'
    )

    col3.metric(
        "Potássio médio",
        f'{df["potassio"].mean():.2f}'
    )

    st.line_chart(
        df_temporal[
            [
                "nitrogenio",
                "fosforo",
                "potassio"
            ]
        ]
    )

    st.caption(
        "Os nutrientes são representados por "
        "níveis simulados de 0 a 3."
    )

    st.divider()

    st.subheader("Médias diárias")

    df_diario = df.groupby("data").agg(
        temperatura_media=("temperatura", "mean"),
        umidade_media=("umidade", "mean"),
        ph_medio=("ph", "mean")
    )

    st.dataframe(
        df_diario.round(2),
        use_container_width=True
    )


# --------------------------------------------------
# 8. MONITORAMENTO DA IRRIGACAO
# --------------------------------------------------

with aba_irrigacao:

    st.subheader("Histórico de irrigação")

    total_acionamentos = int(
        df["estado_bomba"].sum()
    )

    tempo_total = df["duracao_segundos"].sum()

    taxa_acionamento = (
        total_acionamentos / len(df)
    ) * 100

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total de acionamentos",
        total_acionamentos
    )

    col2.metric(
        "Tempo acumulado",
        f"{tempo_total:.0f} s"
    )

    col3.metric(
        "Taxa de acionamento",
        f"{taxa_acionamento:.2f}%"
    )

    st.markdown("#### Estado histórico da bomba")

    st.line_chart(
        df.set_index("data_hora")[
            ["estado_bomba"]
        ]
    )

    st.caption(
        "0 = Desligada | 1 = Ligada. "
        "Cada ponto representa uma leitura histórica."
    )

    df_irrigacao_diaria = df.groupby("data").agg(
        acionamentos=("estado_bomba", "sum"),
        volume_litros=("volume_litros", "sum"),
        duracao_segundos=("duracao_segundos", "sum")
    )

    st.markdown("#### Acionamentos por dia")

    st.bar_chart(
        df_irrigacao_diaria["acionamentos"]
    )

    st.markdown("#### Volume estimado por dia (L)")

    st.bar_chart(
        df_irrigacao_diaria["volume_litros"]
    )

    st.caption(
        "Volume estimado considerando "
        "a vazão simulada de 8 L/min."
    )

    st.divider()

    st.subheader("Registros de acionamento")

    df_acionamentos = df[
        df["estado_bomba"] == 1
    ][
        [
            "data_hora",
            "temperatura",
            "umidade",
            "duracao_segundos",
            "volume_litros"
        ]
    ]

    st.dataframe(
        df_acionamentos,
        hide_index=True,
        use_container_width=True
    )


# --------------------------------------------------
# 9. DADOS HISTORICOS
# --------------------------------------------------

with aba_dados:

    st.subheader("Registros armazenados no Oracle")

    st.caption(
        f"{len(df)} registros encontrados."
    )

    colunas = [
        "data_hora",
        "talhao",
        "temperatura",
        "umidade",
        "ph",
        "nitrogenio",
        "fosforo",
        "potassio",
        "prob_chuva",
        "status_bomba",
        "duracao_segundos",
        "volume_litros",
        "origem_dado"
    ]

    df_exibicao = df[colunas]

    st.dataframe(
        df_exibicao,
        hide_index=True,
        use_container_width=True
    )

    csv = df_exibicao.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="Exportar dados em CSV",
        data=csv,
        file_name="farmtech_monitoramento.csv",
        mime="text/csv"
    )


st.divider()

st.caption(
    "FarmTech Solutions | Dados históricos simulados "
    "| Oracle Database"
)
