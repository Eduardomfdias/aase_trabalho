"""Extração: leitura dos CSV brutos (sinais vitais por hora e patologias por dia).

Os valores ficam como texto (tal como na Data Preparation); só o código do
episódio é normalizado. Aceita um caminho ou um objeto de ficheiro (upload).
"""
from __future__ import annotations

import csv
import io
from pathlib import Path

from etl.transform import norm_ep

COLUNAS_SINAIS = ["episodio", "data", "hora", "sat_o2", "puls_rate", "perfusion"]
COLUNAS_PATOLOGIAS = ["episodio", "data", "patologia"]
NUMERICAS = ("hora", "sat_o2", "puls_rate", "perfusion")


def _texto(origem) -> str:
    if isinstance(origem, (str, Path)):
        return Path(origem).read_text(encoding="utf-8-sig")
    conteudo = origem.read()
    if isinstance(conteudo, bytes):
        conteudo = conteudo.decode("utf-8-sig")
    return conteudo


def _ler(origem) -> list[dict]:
    texto = _texto(origem)
    primeira = texto.splitlines()[0] if texto else ""
    sep = ";" if primeira.count(";") > primeira.count(",") else ","
    linhas = []
    for r in csv.DictReader(io.StringIO(texto, newline=""), delimiter=sep):
        r = {(k or "").strip(): (v if v is not None else "") for k, v in r.items()}
        if "episodio" in r:
            r["episodio"] = norm_ep(r["episodio"])
        if sep == ";":  # CSV à portuguesa (Excel): vírgula decimal
            for c in NUMERICAS:
                if c in r:
                    r[c] = r[c].replace(",", ".")
        linhas.append(r)
    return linhas


def ler_sinais(origem) -> list[dict]:
    return _ler(origem)


def ler_patologias(origem) -> list[dict]:
    return _ler(origem)
