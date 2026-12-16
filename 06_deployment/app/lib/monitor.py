"""Monitorização: posição das features de um episódio face à distribuição do treino."""
from __future__ import annotations

import numpy as np
import pandas as pd

from etl.transform import FEATS_EPISODIO_6

FEATS_24H_MON = ["j24_sat_o2_mean", "j24_sat_o2_min", "j24_sat_o2_std", "j24_puls_rate_mean",
                 "j24_perfusion_mean", "j24_carga_desat_janela"]


def drift_episodio(con, episodio: str) -> pd.DataFrame:
    """Uma linha por feature: valor do episódio, intervalo e percentil no treino (origem='base')."""
    cols = FEATS_EPISODIO_6 + FEATS_24H_MON
    base = con.execute(f"SELECT {', '.join('f.' + c for c in cols)} FROM fact_episodio f "
                       "JOIN dim_episodio d USING (episodio_key) WHERE d.origem = 'base'").df()
    ep = con.execute(f"SELECT {', '.join(cols)} FROM fact_episodio WHERE episodio_key = ?", [episodio]).df()
    linhas = []
    if ep.empty:
        return pd.DataFrame(columns=["feature", "valor", "min_treino", "max_treino", "percentil", "fora_intervalo"])
    for c in cols:
        v = ep.iloc[0][c]
        ref = base[c].dropna().to_numpy(dtype=float)
        if pd.isna(v) or ref.size == 0:
            continue
        v = float(v)
        linhas.append({"feature": c, "valor": v, "min_treino": float(ref.min()), "max_treino": float(ref.max()),
                       "percentil": float(np.mean(ref < v) * 100),
                       "fora_intervalo": bool(v < ref.min() or v > ref.max())})
    return pd.DataFrame(linhas)
