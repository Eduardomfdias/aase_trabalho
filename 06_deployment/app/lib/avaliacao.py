"""Avaliação a partir do DW: métricas e matrizes de confusão das previsões OOF."""
from __future__ import annotations

import pandas as pd

from etl.oof import alvo, metricas_oof


def _reais(con) -> dict[str, dict]:
    df = con.execute("""SELECT d.episodio_key, d.pat_predominante, d.los_dias,
                               f.j24_carga_dessaturacao_futura AS carga
                        FROM dim_episodio d LEFT JOIN fact_episodio f USING (episodio_key)""").df()
    reais = {}
    for r in df.itertuples(index=False):
        reais[r.episodio_key] = {
            "pat_predominante": r.pat_predominante if isinstance(r.pat_predominante, str) else None,
            "los_dias": None if pd.isna(r.los_dias) else float(r.los_dias),
            "carga_dessaturacao_futura": None if pd.isna(r.carga) else float(r.carga)}
    return reais


def linhas_oof(con) -> list[dict]:
    df = con.execute("""SELECT episodio_key AS episodio, modelo_key AS modelo_id, valor_previsto,
                               valor_num, score FROM fact_predicao WHERE tipo = 'oof'""").df()
    return df.to_dict("records")


def metricas_dw(con) -> dict[str, dict]:
    return metricas_oof(linhas_oof(con), _reais(con))


def matriz_confusao(con, modelo_id: str) -> pd.DataFrame:
    """Linhas = classe real, colunas = classe prevista (OOF)."""
    reais = _reais(con)
    ls = [l for l in linhas_oof(con) if l["modelo_id"] == modelo_id]
    pares = pd.DataFrame({"real": [alvo(modelo_id, reais[l["episodio"]]) for l in ls],
                          "previsto": [l["valor_previsto"] for l in ls]})
    classes = sorted(set(pares["real"]) | set(pares["previsto"]))
    return pd.crosstab(pares["real"], pares["previsto"]).reindex(index=classes, columns=classes, fill_value=0)


def pares_los(con) -> pd.DataFrame:
    """LOS real vs. previsto (OOF) por episódio."""
    return con.execute("""SELECT d.episodio_key AS episodio, d.los_dias AS real, p.valor_num AS previsto
                          FROM fact_predicao p JOIN dim_episodio d USING (episodio_key)
                          WHERE p.modelo_key = 'reg_los_rf' AND p.tipo = 'oof' ORDER BY real""").df()
