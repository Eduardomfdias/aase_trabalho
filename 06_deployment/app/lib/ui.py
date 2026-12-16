"""Componentes de interface reutilizados pelas páginas.

Coerência visual: todos os gráficos vivem num `cartao_grafico` (moldura, título a negrito, nota e
«Ver dados» sempre na mesma posição); as tabelas estáticas usam `tabela` (o texto quebra em vez de
ser cortado); os KPIs são `st.metric` com moldura e altura igual; o aviso de cada modelo é um selo.
"""
from __future__ import annotations

from contextlib import contextmanager

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from etl.modelos import APROVADOS, AVISOS, NOMES

EXPERIMENTAIS = {"reg_los_rf", "cls_A_knn5", "reg_hurdle_parte1_logreg"}
CONFIG_PLOTLY = {"displayModeBar": False, "displaylogo": False}


def cabecalho(titulo: str, subtitulo: str | None = None):
    st.title(titulo, anchor=False)
    if subtitulo:
        st.caption(subtitulo)


def estado_modelo(modelo_id: str) -> str:
    if modelo_id in APROVADOS:
        return "Aprovado (com reservas)"
    if modelo_id in EXPERIMENTAIS:
        return "Experimental / desempenho fraco"
    return "Não aprovado"


def selo(modelo_id: str, mostrar_aviso: bool = True):
    """Aviso do modelo, igual em todo o lado: um selo com o estado e uma nota opcional."""
    if modelo_id in APROVADOS:
        st.badge("Aprovado com reservas", icon=":material/check_circle:", color="green")
    elif modelo_id in EXPERIMENTAIS:
        st.badge("Experimental", icon=":material/warning:", color="orange")
    else:
        st.badge("Não aprovado", icon=":material/block:", color="red")
    if mostrar_aviso:
        st.caption(AVISOS[modelo_id])


def pt(texto: str) -> str:
    """Formato numérico português: vírgula decimal."""
    return texto.replace(".", ",")


def kpi(col, label: str, valor, fmt: str = "{:.1f}", ajuda: str | None = None, delta=None):
    col.metric(label, "—" if valor is None else pt(fmt.format(valor)), delta, help=ajuda,
               border=True, height="stretch", delta_color="off", delta_arrow="off")


def metrica(col, label: str, valor, ajuda: str | None = None, delta=None):
    col.metric(label, valor, delta, help=ajuda, border=True, height="stretch", delta_color="off",
               delta_arrow="off")


@contextmanager
def cartao_grafico(titulo: str, nota: str | None = None):
    """Cartão com moldura e altura igual aos vizinhos da mesma linha. O corpo vai no `with`;
    `rodape()` empurra o que vem a seguir (nota, «Ver dados») para o fundo do cartão."""
    with st.container(border=True, height="stretch"):
        st.markdown(f"**{titulo}**")
        if nota:
            st.caption(nota)
        yield


def rodape():
    st.space("stretch")


def grafico(fig: go.Figure, alt: str, key: str | None = None):
    st.plotly_chart(fig, width="stretch", config=CONFIG_PLOTLY, alt=alt, key=key)


def tabela(df: pd.DataFrame, alt: str | None = None):
    """Tabela estática pequena: o texto quebra em várias linhas em vez de ficar cortado."""
    st.table(df, hide_index=True, border="horizontal", alt=alt)


def ver_dados(df: pd.DataFrame, rotulo: str = "Ver dados"):
    """Vista em tabela de um gráfico (acessibilidade e contraste)."""
    with st.expander(rotulo, icon=":material/table:"):
        st.dataframe(df, hide_index=True, width="stretch", alt="Dados do gráfico acima, em tabela")


def nome_modelo(modelo_id: str) -> str:
    return NOMES.get(modelo_id, modelo_id)


ROTULOS_FEATURES = {
    "sat_o2_mean": "SpO₂ média (%)",
    "sat_o2_min": "SpO₂ mínima (%)",
    "sat_o2_max": "SpO₂ máxima (%)",
    "sat_o2_std": "SpO₂ desvio-padrão (%)",
    "desat_pct": "% horas em dessaturação",
    "desat_count": "N.º horas em dessaturação",
    "carga_desat_janela": "Carga de dessaturação (24h)",
    "carga_dessaturacao": "Carga de dessaturação",
    "puls_rate_mean": "FC média (bpm)",
    "puls_rate_min": "FC mínima (bpm)",
    "puls_rate_max": "FC máxima (bpm)",
    "puls_rate_std": "FC desvio-padrão (bpm)",
    "perfusion_mean": "Perfusão média (IP)",
    "perfusion_min": "Perfusão mínima (IP)",
    "perfusion_max": "Perfusão máxima (IP)",
    "perfusion_std": "Perfusão desvio-padrão (IP)",
    "n_registos_janela": "Registos na janela (24h)",
    "n_spo2_validos": "Registos SpO₂ válidos (24h)",
    "n_all_validos": "Registos completos válidos (24h)",
}


def rotulo_feature(col: str) -> str:
    """Nome legível em português para uma feature (critério CS-N4)."""
    if col.startswith("j24_"):
        base = col.removeprefix("j24_")
        rot = ROTULOS_FEATURES.get(base, base)
        return rot if "(24h)" in rot else f"{rot} (24h)"
    return ROTULOS_FEATURES.get(col, col)
