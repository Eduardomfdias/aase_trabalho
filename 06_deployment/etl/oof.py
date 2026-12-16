"""Previsões out-of-fold (OOF): a vista "desempenho real" do DW.

Usa cópias (sklearn.base.clone) dos modelos congelados, com a configuração de
validação da Fase 4 (uma repetição, seed 42). Os modelos congelados não são
tocados. O k-Means não tem OOF (não supervisionado).
"""
from __future__ import annotations

import warnings

import numpy as np
from sklearn.base import clone
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, cohen_kappa_score,
                             mean_absolute_error, r2_score, roc_auc_score)
from sklearn.model_selection import LeaveOneOut, StratifiedKFold, cross_val_predict

from etl.modelos import ModeloInfo, agrupar

SEED = 42
FORMULACAO = {"cls_A_knn5": "A", "cls_C_knn5": "C", "cls_D_rf": "D", "cls_D_arvore": "D"}


def reais_por_episodio(feats_ep: list[dict], feats_24h: list[dict]) -> dict[str, dict]:
    """Valores reais por episódio: patologia predominante, LOS e carga futura."""
    reais = {r["episodio"]: {"pat_predominante": r["pat_predominante"]} for r in feats_ep}
    for r in feats_24h:
        reais.setdefault(r["episodio"], {}).update(
            {"los_dias": r["los_dias"], "carga_dessaturacao_futura": r["carga_dessaturacao_futura"]})
    return reais


def alvo(mid: str, real: dict):
    """Valor real que o modelo `mid` tenta prever (None se não existir)."""
    if mid in FORMULACAO:
        return agrupar(real.get("pat_predominante"), FORMULACAO[mid])
    if mid == "reg_los_rf":
        return real.get("los_dias")
    if mid == "reg_hurdle_parte1_logreg":
        c = real.get("carga_dessaturacao_futura")
        return None if c is None else int(c > 0)
    if mid == "reg_ridge_log1p":
        return real.get("carga_dessaturacao_futura")
    return None


def _skf():
    return StratifiedKFold(5, shuffle=True, random_state=SEED)


def _oof_modelo(m: ModeloInfo, linhas: list[dict], reais: dict) -> list[dict]:
    pares = [(x, alvo(m.id, reais.get(x["episodio"], {}))) for x in linhas]
    pares = [(x, y) for x, y in pares if y is not None]
    if not pares:
        return []
    X = np.array([[float(x[f]) for f in m.features] for x, _ in pares])
    y = np.array([y for _, y in pares])
    est = clone(m.estimador)
    eps = [x["episodio"] for x, _ in pares]

    if m.id in FORMULACAO:
        cv = LeaveOneOut() if m.id == "cls_A_knn5" else _skf()
        with warnings.catch_warnings():
            # formulação A: há classes com 1 episódio, ausentes de alguns folds do LOO (Fase 4)
            warnings.filterwarnings("ignore", message="Number of classes in training fold")
            proba = cross_val_predict(est, X, y, cv=cv, method="predict_proba")
        classes = np.unique(y)
        idx = proba.argmax(axis=1)
        return [{"episodio": e, "valor_previsto": str(classes[i]), "valor_num": None,
                 "score": float(p[i])} for e, i, p in zip(eps, idx, proba)]
    if m.id == "reg_hurdle_parte1_logreg":
        p1 = cross_val_predict(est, X, y, cv=_skf(), method="predict_proba")[:, 1]
        return [{"episodio": e, "valor_previsto": "Sim" if p >= 0.5 else "Não", "valor_num": None,
                 "score": float(p)} for e, p in zip(eps, p1)]
    # regressões: LOS estratificada por tercis; carga estratificada por carga > 0
    estr = (np.digitize(y, np.quantile(y, [1 / 3, 2 / 3])) if m.id == "reg_los_rf"
            else (y > 0).astype(int))
    pred = np.clip(cross_val_predict(est, X, y, cv=_skf().split(X, estr)), 0, None)
    return [{"episodio": e, "valor_previsto": f"{v:.1f}", "valor_num": float(v), "score": None}
            for e, v in zip(eps, pred)]


def previsoes_oof(modelos: dict[str, ModeloInfo], feats_ep: list[dict],
                  feats_24h: list[dict]) -> list[dict]:
    reais = reais_por_episodio(feats_ep, feats_24h)
    saida = []
    for mid, m in modelos.items():
        if mid == "clu_kmeans_k2":
            continue
        for l in _oof_modelo(m, feats_24h if m.grao == "24h" else feats_ep, reais):
            saida.append({**l, "modelo_id": mid, "tipo": "oof"})
    return saida


def metricas_oof(linhas_oof: list[dict], reais: dict[str, dict]) -> dict[str, dict]:
    por_modelo: dict[str, list] = {}
    for l in linhas_oof:
        por_modelo.setdefault(l["modelo_id"], []).append(l)
    res = {}
    for mid, ls in por_modelo.items():
        y = [alvo(mid, reais[l["episodio"]]) for l in ls]
        if mid in FORMULACAO:
            p = [l["valor_previsto"] for l in ls]
            res[mid] = {"acc": accuracy_score(y, p), "bac": balanced_accuracy_score(y, p),
                        "kappa": cohen_kappa_score(y, p), "n": len(y)}
        elif mid == "reg_hurdle_parte1_logreg":
            res[mid] = {"auc": roc_auc_score(y, [l["score"] for l in ls]), "n": len(y)}
        else:
            p = [l["valor_num"] for l in ls]
            res[mid] = {"mae": mean_absolute_error(y, p), "r2": r2_score(y, p), "n": len(y)}
    return res
