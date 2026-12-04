
import pandas as pd
import streamlit as st
from services.auth import exigir_autenticacao

from services.monitoramento import (
    obter_indicadores,
    obter_periodo_historico,
    ocorrencias_por_tipo,
    obter_desempenho_modelo
)


# --------------------------------------------------
# 1. CONFIGURACAO
# --------------------------------------------------

st.set_page_config(
    page_title="FarmTech Solutions",
    page_icon="🌱",
    layout="wide"
)

exigir_autenticacao()


# --------------------------------------------------
# 2. CABECALHO
# --------------------------------------------------

st.title("🌱 FarmTech Solutions")

st.subheader(
    "Monitoramento agrícola inteligente"
)

st.caption(
    "FIAP | Inteligência Artificial | Fase 4"
)

st.divider()


# --------------------------------------------------
# 3. CARREGAMENTO DOS DADOS
# --------------------------------------------------

try:

    indicadores = obter_indicadores()

    periodo = obter_periodo_historico()

    df_ocorrencias = ocorrencias_por_tipo()

    df_modelos = obter_desempenho_modelo()

except Exception:

    st.error(
        "Não foi possível consultar o banco Oracle."
    )

    st.stop()


# --------------------------------------------------
# 4. PERIODO MONITORADO
# --------------------------------------------------

if pd.notna(periodo["data_inicio"]):

    inicio = pd.to_datetime(
        periodo["data_inicio"]
    ).strftime("%d/%m/%Y")

    fim = pd.to_datetime(
        periodo["data_fim"]
    ).strftime("%d/%m/%Y")

    st.caption(
        f"Histórico disponível: {inicio} a {fim}"
    )


# --------------------------------------------------
# 5. INDICADORES GERAIS
# --------------------------------------------------

st.header("Visão geral")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Talhões cadastrados",
    int(indicadores["total_talhoes"])
)

col2.metric(
    "Sensores ativos",
    int(indicadores["total_sensores"])
)

col3.metric(
    "Leituras armazenadas",
    int(indicadores["total_leituras"])
)


col4, col5, col6 = st.columns(3)

col4.metric(
    "Acionamentos da irrigação",
    int(indicadores["total_irrigacoes"])
)

col5.metric(
    "Ocorrências agrícolas",
    int(indicadores["total_ocorrencias"])
)

col6.metric(
    "Previsões armazenadas",
    int(indicadores["total_previsoes"])
)

st.divider()


# --------------------------------------------------
# 6. INDICADORES AGRICOLAS
# --------------------------------------------------

st.header("Indicadores agrícolas")

col1, col2, col3 = st.columns(3)

umidade = indicadores["umidade_media"]

temperatura = indicadores["temperatura_media"]

volume = indicadores["volume_total"]

col1.metric(
    "Umidade média",
    f"{umidade:.2f}%" if umidade is not None else "N/D"
)

col2.metric(
    "Temperatura média",
    f"{temperatura:.2f} °C"
    if temperatura is not None else "N/D"
)

col3.metric(
    "Volume estimado de água",
    f"{volume:.2f} L"
)

st.caption(
    "Indicadores calculados sobre o histórico simulado."
)

st.divider()


# --------------------------------------------------
# 7. OCORRENCIAS
# --------------------------------------------------

st.header("Ocorrências agrícolas")

if df_ocorrencias.empty:

    st.info("Nenhuma ocorrência registrada.")

else:

    col1, col2 = st.columns([2, 1])

    with col1:

        st.bar_chart(
            df_ocorrencias.set_index("tipo")["total"]
        )

    with col2:

        st.dataframe(
            df_ocorrencias,
            hide_index=True,
            use_container_width=True
        )

st.divider()


# --------------------------------------------------
# 8. MACHINE LEARNING
# --------------------------------------------------

st.header("Desempenho do Machine Learning")

if df_modelos.empty:

    st.info("Nenhuma previsão armazenada.")

else:

    for _, modelo in df_modelos.iterrows():

        st.markdown(
            f'**Modelo:** {modelo["modelo"]} | '
            f'**Versão:** {modelo["versao"]}'
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Previsões avaliadas",
            int(modelo["total_previsoes"])
        )

        col2.metric(
            "Previsões corretas",
            int(modelo["acertos"])
        )

        col3.metric(
            "Acurácia",
            f'{modelo["acuracia"]:.2f}%'
        )

    st.caption(
        "Resultados obtidos sobre dados simulados. "
        "A acurácia representa a concordância com "
        "os estados históricos da bomba e não "
        "comprova a eficácia agronômica em campo."
    )

st.divider()


# --------------------------------------------------
# 9. SOBRE O PROJETO
# --------------------------------------------------

st.header("Sobre o projeto")

st.markdown("""
A FarmTech Solutions integra tecnologias de:

- Internet das Coisas (IoT).
- Banco de dados Oracle.
- Análise e processamento de dados.
- Machine Learning com Scikit-learn.
- Visualização de dados com Streamlit.
- Registro de ocorrências agrícolas.

A plataforma permite acompanhar as condições
ambientais, analisar o histórico de irrigação
e apresentar recomendações baseadas em
Machine Learning.
""")

st.caption(
    "FarmTech Solutions — Projeto acadêmico FIAP"
)
