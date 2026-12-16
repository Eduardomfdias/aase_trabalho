"""Entrada da app Streamlit — NeoData · Neonatologia (Projeto 2, sistema de BI).

    cd 06_deployment && ../.venv/bin/streamlit run app/Inicio.py
"""
import sys
from pathlib import Path

DEPLOY = Path(__file__).resolve().parent.parent
if str(DEPLOY) not in sys.path:
    sys.path.insert(0, str(DEPLOY))

import streamlit as st  # noqa: E402

st.set_page_config(page_icon="🩺", layout="wide")  # o título do separador vem de cada st.Page

from app.lib.db import ligacao  # noqa: E402

ligacao()  # garante que o DW existe (constrói-o na primeira execução)

paginas = {
    "Serviço": [
        st.Page("paginas/inicio.py", title="Início", icon=":material/monitoring:", default=True),
        st.Page("paginas/episodios.py", title="Episódios", icon=":material/list:"),
        st.Page("paginas/ficha.py", title="Ficha do episódio", icon=":material/person:"),
        st.Page("paginas/simulador.py", title="Simulador «e se…»", icon=":material/tune:"),
        st.Page("paginas/novo_episodio.py", title="Novo episódio", icon=":material/upload_file:"),
    ],
    "Modelos": [
        st.Page("paginas/model_cards.py", title="Model cards", icon=":material/description:"),
        st.Page("paginas/monitorizacao.py", title="Monitorização", icon=":material/insights:"),
    ],
    "Como foi construído": [
        st.Page("paginas/crisp_dm.py", title="CRISP-DM e resultados", icon=":material/school:"),
        st.Page("paginas/arquitetura.py", title="Arquitetura e DW", icon=":material/database:"),
    ],
}

with st.sidebar:
    st.markdown("### NeoData · Neonatologia")
    st.caption("Sistema de BI — dados de jan–abr 2024, 47 episódios pseudonimizados. "
               "Uso académico: as previsões não são diagnóstico.")

st.navigation(paginas).run()
