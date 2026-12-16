"""Acesso ao DW a partir da app (uma ligação partilhada; um cursor por consulta)."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from etl.load import abrir, construir_dw, executar
from etl.run_etl import MODELOS, PATOLOGIAS, SINAIS


def _dw_existe(con) -> bool:
    return bool(executar(con, "SELECT count(*) FROM information_schema.tables "
                              "WHERE table_name = 'fact_predicao'")[0][0])


@st.cache_resource(show_spinner="A preparar o Data Warehouse…")
def ligacao():
    con = abrir()
    if not _dw_existe(con):
        construir_dw(con, SINAIS, PATOLOGIAS, MODELOS)
    return con


def cursor():
    return ligacao().cursor()


def consulta(sql: str, params: list | None = None) -> pd.DataFrame:
    cur = cursor()
    return (cur.execute(sql, params) if params is not None else cur.execute(sql)).df()


def repor_dw():
    construir_dw(cursor(), SINAIS, PATOLOGIAS, MODELOS)
