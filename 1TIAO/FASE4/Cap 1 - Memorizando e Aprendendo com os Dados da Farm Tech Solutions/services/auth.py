
from pathlib import Path
import os
import hmac

import bcrypt
import streamlit as st

from dotenv import load_dotenv

from services.auditoria import registrar_evento


# --------------------------------------------------
# 1. CONFIGURACOES
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

load_dotenv(ROOT / ".env")

APP_USER = os.getenv("APP_USER")

APP_PASSWORD_HASH = os.getenv("APP_PASSWORD_HASH")


# --------------------------------------------------
# 2. VALIDAR CREDENCIAIS
# --------------------------------------------------

def validar_credenciais(usuario, senha):

    if not APP_USER or not APP_PASSWORD_HASH:

        return False

    senha_bytes = senha.encode("utf-8")

    if len(senha_bytes) > 72:

        return False

    try:

        usuario_valido = hmac.compare_digest(
            usuario.encode("utf-8"),
            APP_USER.encode("utf-8")
        )

        senha_valida = bcrypt.checkpw(
            senha_bytes,
            APP_PASSWORD_HASH.encode("utf-8")
        )

        return usuario_valido and senha_valida

    except ValueError:

        return False


# --------------------------------------------------
# 3. INICIALIZAR SESSAO
# --------------------------------------------------

def inicializar_sessao():

    if "autenticado" not in st.session_state:

        st.session_state["autenticado"] = False

    if "usuario" not in st.session_state:

        st.session_state["usuario"] = None


# --------------------------------------------------
# 4. TELA DE LOGIN
# --------------------------------------------------

def exibir_login():

    st.title("🌱 FarmTech Solutions")

    st.subheader("Acesso ao sistema")

    st.caption(
        "Informe suas credenciais para continuar."
    )

    if not APP_USER or not APP_PASSWORD_HASH:

        st.error(
            "Autenticação não configurada."
        )

        st.stop()

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:

        with st.form(
            "form_login",
            clear_on_submit=True
        ):

            usuario = st.text_input("Usuário")

            senha = st.text_input(
                "Senha",
                type="password"
            )

            entrar = st.form_submit_button(
                "Entrar",
                type="primary",
                use_container_width=True
            )

        if entrar:

            credenciais_validas = validar_credenciais(
                usuario,
                senha
            )

            try:

                if credenciais_validas:

                    registrar_evento(
                        usuario=usuario,
                        evento="LOGIN_SUCESSO",
                        detalhes="Autenticacao realizada com sucesso."
                    )

                    st.session_state["autenticado"] = True

                    st.session_state["usuario"] = usuario

                    st.rerun()

                else:

                    registrar_evento(
                        usuario="NAO_AUTENTICADO",
                        evento="LOGIN_FALHA",
                        detalhes="Tentativa com credenciais invalidas."
                    )

                    st.error(
                        "Usuário ou senha inválidos."
                    )

            except Exception:

                st.error(
                    "Não foi possível registrar o evento "
                    "de segurança. Acesso não autorizado."
                )


# --------------------------------------------------
# 5. LOGOUT
# --------------------------------------------------

def logout():

    usuario = st.session_state.get(
        "usuario",
        "DESCONHECIDO"
    )

    try:

        registrar_evento(
            usuario=usuario,
            evento="LOGOUT",
            detalhes="Sessao encerrada pelo usuario."
        )

    except Exception:

        st.session_state.clear()

        st.session_state["aviso_logout"] = True

        st.rerun()

    st.session_state.clear()

    st.rerun()


# --------------------------------------------------
# 6. PROTEGER PAGINAS
# --------------------------------------------------

def exigir_autenticacao():

    inicializar_sessao()

    if st.session_state.pop("aviso_logout", False):

        st.warning(
            "Sessão encerrada, mas não foi possível "
            "registrar o logout na auditoria."
        )

    if not st.session_state["autenticado"]:

        exibir_login()

        st.stop()

    with st.sidebar:

        st.divider()

        st.caption("Sessão autenticada")

        st.write(
            f'Usuário: {st.session_state["usuario"]}'
        )

        if st.button(
            "Sair",
            key="botao_logout",
            use_container_width=True
        ):

            logout()
