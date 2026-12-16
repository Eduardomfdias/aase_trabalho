"""Pontuação com os modelos congelados (batch no ETL e ao vivo na app)."""
from __future__ import annotations

import numpy as np

from etl.modelos import ModeloInfo


def _x(m: ModeloInfo, x: dict) -> np.ndarray:
    # ordem das colunas = lista `features` do .json (cls_D_* não guardam nomes)
    return np.array([[float(x[f]) for f in m.features]])


def prever_um(m: ModeloInfo, x: dict) -> dict:
    X = _x(m, x)
    est = m.estimador
    if m.id == "clu_kmeans_k2":
        label = int(est.predict(X)[0])
        return {"valor_previsto": m.meta["mapa_cluster_perfil"][str(label)],
                "valor_num": None, "score": None}
    if m.id == "reg_hurdle_parte1_logreg":
        p = float(est.predict_proba(X)[0, 1])
        return {"valor_previsto": "Sim" if p >= 0.5 else "Não", "valor_num": None, "score": p}
    if m.id in ("reg_los_rf", "reg_ridge_log1p"):
        v = max(float(est.predict(X)[0]), 0.0)
        return {"valor_previsto": f"{v:.1f}", "valor_num": v, "score": None}
    proba = est.predict_proba(X)[0]
    i = int(np.argmax(proba))
    return {"valor_previsto": str(est.classes_[i]), "valor_num": None, "score": float(proba[i])}


def pontuar(modelos: dict[str, ModeloInfo], feats_ep: list[dict], feats_24h: list[dict]) -> list[dict]:
    linhas = []
    for mid, m in modelos.items():
        for x in (feats_24h if m.grao == "24h" else feats_ep):
            linhas.append({"episodio": x["episodio"], "modelo_id": mid, "tipo": "congelado",
                           **prever_um(m, x)})
    return linhas
