
from pathlib import Path

import pandas as pd
import streamlit as st
from services.auth import exigir_autenticacao

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

from services.previsoes import (
    prever_irrigacao,
    regra_fixa,
    listar_previsoes,
    carregar_metricas,
    carregar_validacao_cruzada
)

from services.ocorrencias import listar_talhoes


# --------------------------------------------------
# 1. CONFIGURACAO
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

GRAFICOS = ROOT / "graficos"

st.set_page_config(
    page_title="Previsoes de Irrigacao",
    page_icon="🧠",
    layout="wide"
)
exigir_autenticacao()

st.title("🧠 Previsões de irrigação")

st.caption(
    "Recomendações agrícolas e avaliação "
    "do modelo de Machine Learning."
)


# --------------------------------------------------
# 2. CARREGAMENTO DOS DADOS
# --------------------------------------------------

try:

    df_previsoes = listar_previsoes()

    df_talhoes = listar_talhoes()

except Exception:

    st.error("Não foi possível consultar o Oracle.")
    st.stop()


# --------------------------------------------------
# 3. ABAS
# --------------------------------------------------

aba_recomendacoes, aba_validacao, aba_historico = st.tabs([
    "Recomendações",
    "Validação do modelo",
    "Histórico de previsões"
])


# --------------------------------------------------
# 4. SIMULADOR DE RECOMENDACOES
# --------------------------------------------------

with aba_recomendacoes:

    st.subheader("Simulador de irrigação")

    st.write(
        "Informe as condições ambientais para "
        "comparar as recomendações do Machine "
        "Learning com a regra fixa da Fase 2."
    )

    col1, col2, col3 = st.columns(3)

    temperatura = col1.slider(
        "Temperatura (°C)",
        min_value=15.0,
        max_value=40.0,
        value=30.0,
        step=0.5
    )

    umidade = col2.slider(
        "Umidade do solo (%)",
        min_value=20.0,
        max_value=95.0,
        value=35.0,
        step=0.5
    )

    prob_chuva = col3.slider(
        "Probabilidade de chuva (%)",
        min_value=0,
        max_value=100,
        value=30,
        step=5
    )

    st.divider()

    try:

        resultado = prever_irrigacao(
            temperatura,
            umidade
        )

        previsao_ml = resultado["previsao"]

        probabilidade = resultado["probabilidade"]

        previsao_regra = regra_fixa(
            temperatura,
            umidade,
            prob_chuva
        )

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Machine Learning")

            if previsao_ml == 1:

                st.success("Recomendação: IRRIGAR")

            else:

                st.info("Recomendação: NÃO IRRIGAR")

            st.metric(
                "Probabilidade estimada de irrigação",
                f"{probabilidade * 100:.2f}%"
            )

            st.progress(
                float(probabilidade)
            )

            st.caption(
                f'Modelo: {resultado["modelo"]}'
            )

        with col2:

            st.subheader("Regra fixa — Fase 2")

            if previsao_regra == 1:

                st.success("Recomendação: IRRIGAR")

            else:

                st.info("Recomendação: NÃO IRRIGAR")

            st.markdown("""
            **Critérios de acionamento:**

            - Umidade inferior a 50%; ou
            - Temperatura superior a 35 °C e
              umidade inferior a 70%.

            Em ambos os casos, a probabilidade
            de chuva deve ser inferior a 60%.
            """)

        st.divider()

        if previsao_ml == previsao_regra:

            st.success(
                "O modelo e a regra fixa apresentam "
                "a mesma recomendação."
            )

        else:

            st.warning(
                "O modelo e a regra fixa apresentam "
                "recomendações diferentes."
            )

        if prob_chuva != 30:

            st.warning(
                "O modelo foi treinado com probabilidade "
                "de chuva constante em 30%. Portanto, "
                "não considera a influência dessa variável."
            )

    except Exception:

        st.error(
            "Não foi possível executar o modelo."
        )

    st.info(
        "Esta simulação é consultiva. Nenhum equipamento "
        "é acionado e nenhuma previsão de teste é alterada. "
        "As probabilidades do modelo não foram calibradas."
    )


# --------------------------------------------------
# 5. VALIDACAO DO MODELO
# --------------------------------------------------

with aba_validacao:

    st.subheader("Desempenho do Machine Learning")

    # Preservar o conjunto de avaliacao original

    df_teste = df_previsoes[
        (df_previsoes["modelo"] == "modelo_reduzido")
        & (df_previsoes["versao"] == "1.0")
    ].copy()

    if df_teste.empty:

        st.info("Nenhuma previsão de teste disponível.")

    else:

        y_real = df_teste["estado_bomba"].astype(int)

        y_previsto = df_teste["previsao"].astype(int)

        acuracia = accuracy_score(
            y_real,
            y_previsto
        )

        precisao = precision_score(
            y_real,
            y_previsto,
            zero_division=0
        )

        recall = recall_score(
            y_real,
            y_previsto,
            zero_division=0
        )

        f1 = f1_score(
            y_real,
            y_previsto,
            zero_division=0
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Acurácia",
            f"{acuracia * 100:.2f}%"
        )

        col2.metric(
            "Precisão",
            f"{precisao * 100:.2f}%"
        )

        col3.metric(
            "Recall",
            f"{recall * 100:.2f}%"
        )

        col4.metric(
            "F1-score",
            f"{f1 * 100:.2f}%"
        )

        st.caption(
            f"Conjunto de teste: {len(df_teste)} registros."
        )

        st.divider()

        # MATRIZ DE CONFUSAO

        st.subheader("Matriz de confusão")

        matriz = confusion_matrix(
            y_real,
            y_previsto,
            labels=[0, 1]
        )

        df_matriz = pd.DataFrame(
            matriz,
            index=[
                "Real: Desligada",
                "Real: Ligada"
            ],
            columns=[
                "Previsto: Desligada",
                "Previsto: Ligada"
            ]
        )

        col1, col2 = st.columns(2)

        with col1:

            imagem = GRAFICOS / "08_matriz_confusao.png"

            if imagem.exists():

                st.image(
                    str(imagem),
                    use_container_width=True
                )

        with col2:

            st.dataframe(
                df_matriz,
                use_container_width=True
            )

            st.write(
                f"Verdadeiros negativos: {matriz[0, 0]}"
            )

            st.write(
                f"Falsos positivos: {matriz[0, 1]}"
            )

            st.write(
                f"Falsos negativos: {matriz[1, 0]}"
            )

            st.write(
                f"Verdadeiros positivos: {matriz[1, 1]}"
            )

        st.divider()

        # COMPARACAO COM REGRA FIXA

        st.subheader("Comparação entre estratégias")

        try:

            df_metricas = carregar_metricas()

            st.dataframe(
                df_metricas,
                hide_index=True,
                use_container_width=True
            )

            imagem = (
                GRAFICOS / "09_comparacao_estrategias.png"
            )

            if imagem.exists():

                st.image(
                    str(imagem),
                    width=700
                )

        except Exception:

            st.warning(
                "Arquivo de métricas indisponível."
            )

        st.divider()

        # VALIDACAO CRUZADA

        st.subheader("Validação cruzada")

        st.write(
            "Comparação entre o modelo completo e "
            "o modelo reduzido utilizando TimeSeriesSplit "
            "com cinco divisões temporais."
        )

        try:

            df_cv = carregar_validacao_cruzada()

            st.dataframe(
                df_cv,
                hide_index=True,
                use_container_width=True
            )

            imagem = (
                GRAFICOS / "05_comparacao_modelos.png"
            )

            if imagem.exists():

                st.image(
                    str(imagem),
                    width=700
                )

        except Exception:

            st.warning(
                "Resultados da validação cruzada "
                "indisponíveis."
            )

        st.divider()

        # IMPORTANCIA DOS ATRIBUTOS

        st.subheader("Importância dos atributos")

        imagem = (
            GRAFICOS / "06_importancia_atributos.png"
        )

        if imagem.exists():

            st.image(
                str(imagem),
                width=650
            )

        st.write(
            "O modelo reduzido utiliza temperatura "
            "e umidade do solo como atributos de entrada."
        )

        with st.expander("Visualizar árvore de decisão"):

            imagem = GRAFICOS / "07_arvore_decisao.png"

            if imagem.exists():

                st.image(
                    str(imagem),
                    use_container_width=True
                )

        st.divider()

        st.subheader("Limitações do modelo")

        st.markdown("""
        - Os dados utilizados são simulados.
        - Os estados da bomba foram gerados
          utilizando a regra fixa da Fase 2.
        - A probabilidade de chuva permaneceu
          constante durante o treinamento.
        - O modelo classifica as condições atuais,
          não prevê a umidade das próximas horas.
        - A acurácia não comprova a eficácia
          agronômica em condições reais.
        - São necessários dados reais para validar
          a capacidade de generalização.
        """)


# --------------------------------------------------
# 6. HISTORICO DE PREVISOES
# --------------------------------------------------

with aba_historico:

    st.subheader("Previsões armazenadas no Oracle")

    if df_previsoes.empty:

        st.info("Nenhuma previsão cadastrada.")

    else:

        talhoes = {
            int(linha["id_talhao"]): linha["nome"]
            for _, linha in df_talhoes.iterrows()
        }

        datas = pd.to_datetime(
            df_previsoes["data_leitura"]
        )

        data_minima = datas.min().date()

        data_maxima = datas.max().date()

        col1, col2, col3 = st.columns(3)

        filtro_talhao = col1.selectbox(
            "Talhão",
            options=[None] + list(talhoes.keys()),
            format_func=lambda x: (
                "Todos" if x is None else talhoes[x]
            )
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

            st.warning("Período inválido.")

        else:

            try:

                df_filtrado = listar_previsoes(
                    id_talhao=filtro_talhao,
                    data_inicio=data_inicio,
                    data_fim=data_fim
                )

                if df_filtrado.empty:

                    st.info(
                        "Nenhuma previsão encontrada."
                    )

                else:

                    total = len(df_filtrado)

                    acertos = int(
                        df_filtrado["acerto"].sum()
                    )

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Total de previsões",
                        total
                    )

                    col2.metric(
                        "Previsões corretas",
                        acertos
                    )

                    col3.metric(
                        "Acurácia no período",
                        f"{acertos / total * 100:.2f}%"
                    )

                    st.divider()

                    df_filtrado["data_leitura"] = (
                        pd.to_datetime(
                            df_filtrado["data_leitura"]
                        )
                    )

                    st.markdown(
                        "#### Estado real versus previsão"
                    )

                    st.line_chart(
                        df_filtrado.set_index(
                            "data_leitura"
                        )[
                            ["estado_bomba", "previsao"]
                        ]
                    )

                    st.caption(
                        "0 = Não irrigar | 1 = Irrigar. "
                        "As linhas podem se sobrepor "
                        "quando as previsões coincidem."
                    )

                    df_exibicao = df_filtrado.copy()

                    df_exibicao["probabilidade_pct"] = (
                        df_exibicao["probabilidade"] * 100
                    ).round(2)

                    df_exibicao["resultado"] = (
                        df_exibicao["acerto"].map({
                            1: "CORRETO",
                            0: "INCORRETO"
                        })
                    )

                    colunas = [
                        "data_leitura",
                        "talhao",
                        "modelo",
                        "versao",
                        "temperatura",
                        "umidade",
                        "estado_bomba",
                        "previsao",
                        "probabilidade_pct",
                        "resultado"
                    ]

                    st.dataframe(
                        df_exibicao[colunas],
                        hide_index=True,
                        use_container_width=True
                    )

                    st.download_button(
                        "Exportar previsões em CSV",
                        data=df_exibicao[colunas].to_csv(
                            index=False
                        ).encode("utf-8-sig"),
                        file_name="farmtech_previsoes.csv",
                        mime="text/csv"
                    )

            except Exception:

                st.error(
                    "Não foi possível consultar "
                    "o histórico de previsões."
                )


st.divider()

st.caption(
    "FarmTech Solutions | Scikit-learn | Oracle Database"
)
