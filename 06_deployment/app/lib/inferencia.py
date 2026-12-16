"""Inferência ao vivo na app (simulador, ficha) com os modelos congelados."""
from __future__ import annotations

import re

import streamlit as st

from etl.modelos import ModeloInfo, carregar_modelos
from etl.run_etl import MODELOS
from etl.score import prever_um


@st.cache_resource(show_spinner="A carregar os modelos…")
def modelos() -> dict[str, ModeloInfo]:
    return carregar_modelos(MODELOS)


def prever_tudo(mods: dict[str, ModeloInfo], x_ep: dict, x_24h: dict | None) -> dict[str, dict]:
    """Previsões de todos os modelos cujo grão está disponível."""
    res = {}
    for mid, m in mods.items():
        x = x_24h if m.grao == "24h" else x_ep
        if x is not None:
            res[mid] = prever_um(m, x)
    return res


_COND = re.compile(r"^\s*(\w+)\s*(≤|>)\s*([-\d.]+)\s*$")


def regra_aplicavel(regras: list[dict], x: dict) -> dict | None:
    """Primeira regra da árvore (texto 'feat ≤ v E feat > v') satisfeita por x."""
    for r in regras:
        ok = True
        for cond in r["regra"].split(" E "):
            m = _COND.match(cond)
            if not m:
                ok = False
                break
            f, op, v = m.group(1), m.group(2), float(m.group(3))
            ok = float(x[f]) <= v if op == "≤" else float(x[f]) > v
            if not ok:
                break
        if ok:
            return r
    return None
