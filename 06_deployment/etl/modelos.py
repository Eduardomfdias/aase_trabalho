"""Registo dos modelos congelados da Fase 4 (04_modeling/modelos/*.joblib + *.json).

Fonte única dos avisos mostrados na app (design_deployment.md §8).
"""
from __future__ import annotations

import ast
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

import joblib

MODELOS_24H = {"reg_los_rf", "reg_hurdle_parte1_logreg", "reg_ridge_log1p"}
APROVADOS = {"clu_kmeans_k2", "cls_C_knn5", "cls_D_rf", "cls_D_arvore"}
RESP = {"Displasia Broncopulmonar", "Doença das Membranas Hialinas"}

AVISO_ASSOC = "Associação retrospetiva; erra em ~1/3 dos episódios"
AVISOS = {
    "clu_kmeans_k2": "Perfil descritivo; não é escala de risco",
    "cls_C_knn5": AVISO_ASSOC,
    "cls_D_rf": AVISO_ASSOC,
    "cls_D_arvore": AVISO_ASSOC,
    "cls_A_knn5": "Desempenho fraco (BAC 0,21); só reconhece bem DMH",
    "reg_los_rf": "Não supera a mediana (MAE 6,3 vs 6,35 dias)",
    "reg_hurdle_parte1_logreg": "Experimental; hipótese a validar",
    "reg_ridge_log1p": "Não aprovado para deployment",
}

NOMES = {
    "clu_kmeans_k2": "Perfil fisiológico",
    "cls_C_knn5": "Grupo de patologia (3 grupos)",
    "cls_D_rf": "Respiratória vs. não respiratória",
    "cls_D_arvore": "Regra da árvore (resp. vs. não resp.)",
    "cls_A_knn5": "Patologia predominante (6 classes)",
    "reg_los_rf": "Duração do internamento (dias)",
    "reg_hurdle_parte1_logreg": "Volta a dessaturar depois das 24h?",
    "reg_ridge_log1p": "Carga de dessaturação futura",
}

OBJETIVOS = {
    "clu_kmeans_k2": "ODM1 → ON1 (estratificar perfis)",
    "cls_C_knn5": "ODM3 → ON3 (apoio ao diagnóstico, formulação C)",
    "cls_D_rf": "ODM3 → ON3 (apoio ao diagnóstico, formulação D)",
    "cls_D_arvore": "ODM3 → ON3 (explicação por regras, formulação D)",
    "cls_A_knn5": "ODM3 → ON3 (6 patologias, formulação A — enunciado)",
    "reg_los_rf": "ODM2 principal → ON2 (length of stay — enunciado)",
    "reg_hurdle_parte1_logreg": "ODM2 complementar → ON2 (ocorrência de dessaturação futura)",
    "reg_ridge_log1p": "ODM2 complementar → ON2 (magnitude da carga futura)",
}


@dataclass
class ModeloInfo:
    id: str
    estimador: object
    meta: dict
    features: list[str]
    grao: Literal["episodio", "24h"]
    aprovado: bool
    aviso: str
    nome: str = ""
    objetivo: str = ""
    classes: list[str] = field(default_factory=list)


def _campo(v):
    """Alguns campos podem vir como texto com uma lista/dicionário Python."""
    if isinstance(v, str) and v[:1] in "[{":
        try:
            return ast.literal_eval(v)
        except (ValueError, SyntaxError):
            return v
    return v


def carregar_modelos(pasta: Path) -> dict[str, ModeloInfo]:
    pasta = Path(pasta)
    modelos = {}
    for js in sorted(pasta.glob("*.json")):
        mid = js.stem
        meta = {k: _campo(v) for k, v in json.loads(js.read_text(encoding="utf-8")).items()}
        modelos[mid] = ModeloInfo(
            id=mid,
            estimador=joblib.load(pasta / f"{mid}.joblib"),
            meta=meta,
            features=list(meta["features"]),
            grao="24h" if mid in MODELOS_24H else "episodio",
            aprovado=mid in APROVADOS,
            aviso=AVISOS[mid],
            nome=NOMES[mid],
            objetivo=OBJETIVOS[mid],
            classes=list(meta.get("classes", [])),
        )
    return modelos


def agrupar(patologia: str | None, formulacao: Literal["A", "C", "D"]) -> str | None:
    if not patologia:
        return None
    if formulacao == "A":
        return patologia
    if formulacao == "D":
        return "Respiratória" if patologia in RESP else "Não respiratória"
    if patologia in RESP:
        return "Respiratória"
    return "Icterícia" if patologia == "Icterícia Neonatal" else "Outras"
