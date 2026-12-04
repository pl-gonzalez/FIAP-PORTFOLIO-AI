
from datetime import datetime
from pathlib import Path
import sys

import pandas as pd
import streamlit as st
from services.auth import exigir_autenticacao


ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT))

from services.ocorrencias import (
    TIPOS_OCORRENCIA,
    GRAVIDADES,
    listar_talhoes,
    listar_ocorrencias,
    cadastrar_ocorrencia,
    atualizar_ocorrencia
)


# --------------------------------------------------
# 1. CONFIGURACAO DA PAGINA
# --------------------------------------------------

st.set_page_config(
    page_title="Ocorrencias Agricolas",
    page_icon="🌱",
    layout="wide"
)

exigir_autenticacao()

st.title("Ocorrências agrícolas")

st.caption(
    "Registro e acompanhamento das ocorrências "
    "identificadas nos talhões."
)


# --------------------------------------------------
# 2. CARREGAMENTO DOS DADOS
# --------------------------------------------------

try:

    df_talhoes = listar_talhoes()
    df_ocorrencias = listar_ocorrencias()

except Exception:

    st.error("Não foi possível consultar o banco Oracle.")
    st.stop()


if df_talhoes.empty:

    st.warning("Nenhum talhão cadastrado.")
    st.stop()


talhoes = {
    int(linha["id_talhao"]): linha["nome"]
    for _, linha in df_talhoes.iterrows()
}


# --------------------------------------------------
# 3. INDICADORES
# --------------------------------------------------

total_ocorrencias = len(df_ocorrencias)

total_criticas = len(
    df_ocorrencias[
        df_ocorrencias["gravidade"] == "CRITICA"
    ]
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total de ocorrências",
    total_ocorrencias
)

col2.metric(
    "Ocorrências críticas",
    total_criticas
)

col3.metric(
    "Talhões cadastrados",
    len(df_talhoes)
)

st.divider()


# Mensagem apos cadastro ou atualizacao

if "mensagem_ocorrencia" in st.session_state:

    st.success(
        st.session_state.pop("mensagem_ocorrencia")
    )


# --------------------------------------------------
# 4. ABAS
# --------------------------------------------------

aba_cadastro, aba_consulta, aba_edicao = st.tabs([
    "Cadastrar ocorrência",
    "Consultar ocorrências",
    "Editar ocorrência"
])


# --------------------------------------------------
# 5. CADASTRO
# --------------------------------------------------

with aba_cadastro:

    st.subheader("Nova ocorrência")

    with st.form(
        "form_cadastro",
        clear_on_submit=True
    ):

        id_talhao = st.selectbox(
            "Talhão",
            options=list(talhoes.keys()),
            format_func=lambda x: talhoes[x]
        )

        col1, col2 = st.columns(2)

        data = col1.date_input(
            "Data da ocorrência",
            value=datetime.now().date()
        )

        hora = col2.time_input(
            "Hora da ocorrência",
            value=datetime.now().time()
        )

        col3, col4 = st.columns(2)

        tipo = col3.selectbox(
            "Tipo de ocorrência",
            TIPOS_OCORRENCIA
        )

        gravidade = col4.selectbox(
            "Gravidade",
            GRAVIDADES
        )

        observacao = st.text_area(
            "Observação",
            max_chars=1000,
            placeholder="Descreva a ocorrência..."
        )

        enviar = st.form_submit_button(
            "Cadastrar ocorrência",
            type="primary"
        )

        if enviar:

            try:

                cadastrar_ocorrencia(
                    id_talhao=id_talhao,
                    data_hora=datetime.combine(data, hora),
                    tipo=tipo,
                    gravidade=gravidade,
                    observacao=observacao
                )

                st.session_state["mensagem_ocorrencia"] = (
                    "Ocorrência cadastrada com sucesso!"
                )

                st.rerun()

            except ValueError as erro:

                st.error(str(erro))

            except Exception:

                st.error(
                    "Não foi possível cadastrar a ocorrência."
                )


# --------------------------------------------------
# 6. CONSULTA
# --------------------------------------------------

with aba_consulta:

    st.subheader("Histórico de ocorrências")

    col1, col2 = st.columns(2)

    filtro_talhao = col1.selectbox(
        "Filtrar por talhão",
        options=[None] + list(talhoes.keys()),
        format_func=lambda x: (
            "Todos" if x is None else talhoes[x]
        )
    )

    filtro_tipo = col2.selectbox(
        "Filtrar por tipo",
        options=[None] + TIPOS_OCORRENCIA,
        format_func=lambda x: (
            "Todos" if x is None else x
        )
    )

    col3, col4 = st.columns(2)

    data_inicio = col3.date_input(
        "Data inicial",
        value=None
    )

    data_fim = col4.date_input(
        "Data final",
        value=None
    )

    periodo_valido = not (
        data_inicio is not None
        and data_fim is not None
        and data_inicio > data_fim
    )

    if not periodo_valido:

        st.warning("O período informado é inválido.")

    else:

        try:

            df_filtrado = listar_ocorrencias(
                id_talhao=filtro_talhao,
                tipo=filtro_tipo,
                data_inicio=data_inicio,
                data_fim=data_fim
            )

            st.caption(
                f"{len(df_filtrado)} ocorrência(s) encontrada(s)"
            )

            if df_filtrado.empty:

                st.info(
                    "Nenhuma ocorrência encontrada."
                )

            else:

                st.dataframe(
                    df_filtrado.drop(
                        columns=["id_talhao"]
                    ),
                    use_container_width=True,
                    hide_index=True
                )

                col5, col6 = st.columns(2)

                with col5:

                    st.markdown("**Ocorrências por tipo**")

                    st.bar_chart(
                        df_filtrado["tipo"].value_counts()
                    )

                with col6:

                    st.markdown("**Ocorrências por gravidade**")

                    st.bar_chart(
                        df_filtrado["gravidade"].value_counts()
                    )

        except Exception:

            st.error(
                "Não foi possível consultar as ocorrências."
            )


# --------------------------------------------------
# 7. EDICAO
# --------------------------------------------------

with aba_edicao:

    st.subheader("Editar ocorrência existente")

    if df_ocorrencias.empty:

        st.info("Nenhuma ocorrência disponível para edição.")

    else:

        ocorrencias = {
            int(linha["id_ocorrencia"]): (
                f'#{linha["id_ocorrencia"]} - '
                f'{linha["tipo"]} - '
                f'{linha["talhao"]}'
            )
            for _, linha in df_ocorrencias.iterrows()
        }

        id_edicao = st.selectbox(
            "Selecione a ocorrência",
            options=list(ocorrencias.keys()),
            format_func=lambda x: ocorrencias[x]
        )

        registro = df_ocorrencias[
            df_ocorrencias["id_ocorrencia"] == id_edicao
        ].iloc[0]

        data_hora_original = pd.to_datetime(
            registro["data_hora"]
        ).to_pydatetime()

        with st.form(f"form_edicao_{id_edicao}"):

            talhao_edicao = st.selectbox(
                "Talhão",
                options=list(talhoes.keys()),
                index=list(talhoes.keys()).index(
                    int(registro["id_talhao"])
                ),
                format_func=lambda x: talhoes[x]
            )

            col1, col2 = st.columns(2)

            data_edicao = col1.date_input(
                "Data da ocorrência",
                value=data_hora_original.date()
            )

            hora_edicao = col2.time_input(
                "Hora da ocorrência",
                value=data_hora_original.time()
            )

            col3, col4 = st.columns(2)

            tipo_edicao = col3.selectbox(
                "Tipo de ocorrência",
                TIPOS_OCORRENCIA,
                index=TIPOS_OCORRENCIA.index(
                    registro["tipo"]
                )
            )

            gravidade_edicao = col4.selectbox(
                "Gravidade",
                GRAVIDADES,
                index=GRAVIDADES.index(
                    registro["gravidade"]
                )
            )

            observacao_edicao = st.text_area(
                "Observação",
                value=(
                    str(registro["observacao"])
                    if pd.notna(registro["observacao"])
                    else ""
                ),
                max_chars=1000
            )

            salvar = st.form_submit_button(
                "Salvar alterações",
                type="primary"
            )

            if salvar:

                try:

                    atualizar_ocorrencia(
                        id_ocorrencia=id_edicao,
                        id_talhao=talhao_edicao,
                        data_hora=datetime.combine(
                            data_edicao,
                            hora_edicao
                        ),
                        tipo=tipo_edicao,
                        gravidade=gravidade_edicao,
                        observacao=observacao_edicao
                    )

                    st.session_state["mensagem_ocorrencia"] = (
                        "Ocorrência atualizada com sucesso!"
                    )

                    st.rerun()

                except ValueError as erro:

                    st.error(str(erro))

                except Exception:

                    st.error(
                        "Não foi possível atualizar a ocorrência."
                    )
