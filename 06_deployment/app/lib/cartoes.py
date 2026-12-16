"""Cartões de previsão (ficha e simulador): previsão, contexto e aviso do modelo.

Todos os cartões têm a mesma estrutura (nome · id · valor · contexto · selo no fundo) e a mesma
altura na linha (`height="stretch"`); `grelha` dispõe-nos em linhas de 4.
"""
from __future__ import annotations

import math
from typing import Callable, Iterable

import streamlit as st

from app.lib.ui import nome_modelo, pt, rodape, selo


def formatar(modelo_id: str, r: dict | None) -> str:
    if r is None:
        return "—"
    if modelo_id == "reg_los_rf":
        return pt(f"{r['valor_num']:.1f} dias")
    if modelo_id == "reg_ridge_log1p":
        return pt(f"{r['valor_num']:.1f}")
    if modelo_id == "reg_hurdle_parte1_logreg":
        return f"{r['valor_previsto']} · " + pt(f"p = {r['score']:.2f}")
    return r["valor_previsto"]


def _tem(v) -> bool:
    return v is not None and not (isinstance(v, float) and math.isnan(v))


def linhas_contexto(modelo_id: str, atual: dict, oof: dict | None, real, in_sample: bool,
                    rotulo_atual: str) -> list[str]:
    linhas = [f"{rotulo_atual}" + (" · *em treino*" if in_sample else "")]
    if _tem(atual.get("score")) and modelo_id != "reg_hurdle_parte1_logreg":
        linhas.append(pt(f"confiança {atual['score']:.2f}"))
    if oof is not None:
        linhas.append(f"Validação cruzada (OOF): **{formatar(modelo_id, oof)}**")
    if _tem(real):
        linhas.append(f"Real: **{pt(f'{real:.1f} dias') if isinstance(real, float) else real}**")
    return linhas


def cartao(modelo_id: str, atual: dict | None, *, oof: dict | None = None, real=None,
           in_sample: bool = False, motivo: str | None = None, rotulo_atual: str = "Modelo guardado"):
    with st.container(border=True, height="stretch"):
        st.markdown(f"**{nome_modelo(modelo_id)}**")
        st.caption(f"`{modelo_id}`")
        if atual is None:
            st.markdown("##### Sem previsão")
            st.caption(motivo or "Critério de elegibilidade não cumprido.")
        else:
            st.markdown(f"##### {formatar(modelo_id, atual)}")
            st.caption("  \n".join(linhas_contexto(modelo_id, atual, oof, real, in_sample, rotulo_atual)))
        rodape()
        selo(modelo_id)


def grelha(ids: Iterable[str], desenhar: Callable[[str], None], n: int = 4):
    """Cartões em linhas de `n` colunas: cada linha alinha as alturas dos seus cartões."""
    ids = list(ids)
    for i in range(0, len(ids), n):
        for col, mid in zip(st.columns(n), ids[i:i + n]):
            with col:
                desenhar(mid)
