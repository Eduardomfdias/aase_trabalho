"""Gera o episódio de demonstração (réplica de um episódio real com ruído).

    python dados_demo/gerar_demo.py [--origem EP001] [--codigo EPN01] [--seed 7]

Escreve dados_demo/<codigo>.csv (formato do CSV bruto de sinais vitais) e
dados_demo/<codigo>.json (origem, seed e ruído, para a app identificar a réplica).
Origem por defeito: EP001 — perfil com dessaturações, elegível para as 24h.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

from etl.extract import COLUNAS_SINAIS, ler_sinais  # noqa: E402
from etl.transform import parse_data, safe_float  # noqa: E402

SINAIS = AQUI.parent.parent / "dados_aase_202627" / "1_sinais_vitais_por_hora-1.csv"
RUIDO = {"sat_o2": 0.3, "puls_rate": 1.0, "perfusion": 0.02}
LIMIARES = {"sat_o2": (50, 100), "puls_rate": (50, 350), "perfusion": (0, 20)}
DESLOCAMENTO = 120  # dias: as datas passam para maio/junho de 2024 (depois do período dos dados)


def gerar(origem: str = "EP001", codigo: str = "EPN01", seed: int = 7) -> Path:
    rng = np.random.default_rng(seed)
    regs = [r for r in ler_sinais(SINAIS) if r["episodio"] == origem]
    if not regs:
        raise SystemExit(f"Episódio {origem} não encontrado")
    saida = AQUI / f"{codigo}.csv"
    with open(saida, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUNAS_SINAIS)
        w.writeheader()
        for r in regs:
            d = parse_data(r["data"])
            novo = {"episodio": codigo, "hora": r["hora"],
                    "data": (d + timedelta(days=DESLOCAMENTO)).isoformat() if d else r["data"]}
            for col, sd in RUIDO.items():
                v = safe_float(r[col])
                lo, hi = LIMIARES[col]
                if v is None or not (lo <= v <= hi):
                    novo[col] = r[col]  # registos inválidos ficam como estão
                    continue
                novo[col] = f"{min(max(v + rng.normal(0, sd), lo), hi):.2f}"
            w.writerow(novo)
    (AQUI / f"{codigo}.json").write_text(json.dumps(
        {"codigo": codigo, "origem": origem, "seed": seed, "ruido_sd": RUIDO,
         "deslocamento_dias": DESLOCAMENTO}, ensure_ascii=False, indent=2), encoding="utf-8")
    return saida


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--origem", default="EP001")
    ap.add_argument("--codigo", default="EPN01")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    print(f"Gerado: {gerar(a.origem, a.codigo, a.seed)}")
