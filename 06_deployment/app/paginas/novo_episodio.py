"""Novo episódio — upload de um CSV, ETL incremental e pontuação ao vivo."""
import io

import pandas as pd
import streamlit as st

from app.lib.db import cursor, repor_dw
from app.lib.inferencia import modelos
from app.lib.ui import cabecalho, metrica, rodape
from app.lib.upload import carregar_ficheiro
from etl.extract import COLUNAS_SINAIS
from etl.incremental import ErroEpisodio, adicionar_episodio
from etl.load import DEPLOY
from etl.run_etl import MODELOS

DEMO = DEPLOY / "dados_demo" / "EPN01.csv"

cabecalho("Novo episódio",
          "Carregue os sinais vitais de um episódio: o ETL limpa-os, calcula as features, pontua com os modelos "
          "e grava tudo no Data Warehouse.")

st.markdown("**Formato esperado** (o mesmo do ficheiro bruto, uma linha por hora, um só episódio):")
exemplo = "episodio,data,hora,sat_o2,puls_rate,perfusion\nEPN02,2024-05-01,8,95.2,142.1,1.21\n"
st.code(exemplo, language="text")
st.download_button("Descarregar modelo de CSV", exemplo, file_name="modelo_episodio.csv", mime="text/csv")


def carregar(acao):
    try:
        st.session_state["ultimo_carregamento"] = acao()
        st.session_state.pop("erro_carregamento", None)
    except ErroEpisodio as e:
        st.session_state["erro_carregamento"] = e.mensagem_pt
        st.session_state.pop("ultimo_carregamento", None)
    except Exception as e:  # nunca mostrar um traceback na demo
        st.session_state["erro_carregamento"] = f"Não foi possível carregar o episódio: {e}"
        st.session_state.pop("ultimo_carregamento", None)


c1, c2 = st.columns(2)
with c1:
    with st.container(border=True, height="stretch"):
        st.markdown("**:material/upload_file: Carregar ficheiro**")
        f_sv = st.file_uploader("Sinais vitais (CSV)", type=["csv"], key="up_sv")
        f_pat = st.file_uploader("Patologias (CSV, opcional)", type=["csv"], key="up_pat")
        if f_sv is not None:
            try:
                prev = pd.read_csv(io.BytesIO(f_sv.getvalue()), sep=None, engine="python", nrows=5)
                st.dataframe(prev, hide_index=True, width="stretch", alt="Primeiras linhas do ficheiro carregado")
            except Exception:
                st.caption("Não foi possível pré-visualizar o ficheiro.")
        if st.button("Carregar e pontuar", type="primary", disabled=f_sv is None, key="carregar"):
            with st.spinner("A executar o ETL incremental…"):
                carregar(lambda: carregar_ficheiro(cursor(), f_sv.getvalue(),
                                                   f_pat.getvalue() if f_pat is not None else None,
                                                   f_sv.name, modelos()))
with c2:
    with st.container(border=True, height="stretch"):
        st.markdown("**:material/science: Episódio de demonstração**")
        st.caption("EPN01: réplica do EP001 com ruído nos sinais e datas deslocadas para maio de 2024 "
                   "(gerado por `dados_demo/gerar_demo.py`). Não é um doente real.")
        rodape()
        if st.button("Usar episódio de demonstração (EPN01)", key="usar_demo"):
            with st.spinner("A executar o ETL incremental…"):
                carregar(lambda: adicionar_episodio(cursor(), DEMO, MODELOS, origem="demo", modelos=modelos()))

if "erro_carregamento" in st.session_state:
    st.error(st.session_state["erro_carregamento"])
if "ultimo_carregamento" in st.session_state:
    r = st.session_state["ultimo_carregamento"]
    st.success(f"Episódio **{r['episodio']}** carregado no Data Warehouse e pontuado.")
    m = st.columns(3)
    metrica(m[0], "Registos", f"{r['n_registos']}")
    metrica(m[1], "Registos válidos", f"{r['n_validos']}")
    metrica(m[2], "Elegível para as 24h", "Sim" if r["elegivel_24h"] else "Não")
    if r["motivo"]:
        st.caption(f"Sem previsões das primeiras 24h: {r['motivo']}.")
    if st.button("Abrir ficha do episódio", key="abrir_ficha"):
        st.session_state["episodio"] = r["episodio"]
        st.switch_page("paginas/ficha.py")

st.divider()
with st.expander("Repor o Data Warehouse"):
    st.caption("Volta a correr o ETL completo a partir dos CSV brutos: remove os episódios carregados na app. "
               "Útil para repetir a demonstração.")
    confirma = st.checkbox("Confirmo que quero remover os episódios carregados", key="confirma_repor")
    if st.button("Repor DW", disabled=not confirma, key="repor"):
        with st.spinner("A reconstruir o Data Warehouse…"):
            repor_dw()
        for k in ("ultimo_carregamento", "erro_carregamento", "episodio"):
            st.session_state.pop(k, None)
        st.success("Data Warehouse reposto (47 episódios do projeto).")
