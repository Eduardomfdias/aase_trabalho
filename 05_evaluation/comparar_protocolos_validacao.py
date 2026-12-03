"""Compara protocolos de validação na regressão (ODM2): LOO vs holdout 80/20 vs K-Fold repetido.

Responde à objeção do professor (custo computacional do LOO) com números:
tempo de execução, MAE médio e instabilidade (dispersão) de cada protocolo,
para os mesmos modelos usados em 04_modeling/04_sintese_modeling.ipynb.

Executar a partir da raiz do repositório:
    .venv/bin/python 05_evaluation/comparar_protocolos_validacao.py
Gera: 05_evaluation/figuras/fig15_protocolos_validacao.png
"""
import csv
import time
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.compose import TransformedTargetRegressor
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import (KFold, LeaveOneOut, StratifiedKFold, cross_val_predict,
                                     train_test_split)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "03_data_preparation" / "dataset_regressao_24h.csv"
FIG = RAIZ / "05_evaluation" / "figuras" / "fig15_protocolos_validacao.png"
FEATS_5 = ["sat_o2_mean", "sat_o2_min", "sat_o2_std", "carga_desat_janela", "puls_rate_mean"]
N_REP = 100  # repetições dos protocolos aleatórios (holdout e K-Fold)

C = {"blue": "#2a78d6", "orange": "#eb6834", "teal": "#1baf7a", "yellow": "#eda100",
     "red": "#d03b3b", "grey": "#8996ae", "bg": "#f4f7fc", "surf": "#ffffff", "text2": "#4a5568"}

with open(DADOS, newline="", encoding="utf-8") as f:
    reg = list(csv.DictReader(f))
X = np.array([[float(r[c]) for c in FEATS_5] for r in reg])
y = np.array([float(r["carga_dessaturacao_futura"]) for r in reg])
estrato = (y > 0).astype(int)  # estratificar por "teve / não teve dessaturação futura"


def com_log(m):
    return TransformedTargetRegressor(regressor=m, func=np.log1p, inverse_func=np.expm1)


MODELOS = {
    "Baseline mediana": lambda: DummyRegressor(strategy="median"),
    "Ridge λ=10 + log1p": lambda: com_log(make_pipeline(StandardScaler(), Ridge(10))),
    "RF + log1p": lambda: com_log(RandomForestRegressor(300, max_depth=3, min_samples_leaf=3, random_state=42)),
}


def mae_cv(modelo, cv):
    p = np.clip(cross_val_predict(modelo, X, y, cv=cv), 0, None)
    return np.mean(np.abs(y - p))


def mae_holdout(modelo, seed, estratificado):
    tr, te = train_test_split(np.arange(len(y)), test_size=0.2, random_state=seed,
                              stratify=estrato if estratificado else None)
    m = modelo.fit(X[tr], y[tr])
    return np.mean(np.abs(y[te] - np.clip(m.predict(X[te]), 0, None)))


PROTOCOLOS = {
    "LOO": (1, lambda mk, s: mae_cv(mk(), LeaveOneOut())),
    "Holdout 80/20": (N_REP, lambda mk, s: mae_holdout(mk(), s, False)),
    "Holdout 80/20 estratif.": (N_REP, lambda mk, s: mae_holdout(mk(), s, True)),
    "5-Fold": (N_REP, lambda mk, s: mae_cv(mk(), KFold(5, shuffle=True, random_state=s))),
    "5-Fold estratif.": (N_REP, lambda mk, s: mae_cv(mk(), StratifiedKFold(5, shuffle=True, random_state=s).split(X, estrato))),
    "10-Fold estratif.": (N_REP, lambda mk, s: mae_cv(mk(), StratifiedKFold(10, shuffle=True, random_state=s).split(X, estrato))),
}
N_TREINOS = {"LOO": 40, "Holdout 80/20": 1, "Holdout 80/20 estratif.": 1, "5-Fold": 5,
             "5-Fold estratif.": 5, "10-Fold estratif.": 10}

res = {}
print(f"n = {len(y)} episódios · {int(estrato.sum())} com dessaturação futura · {N_REP} repetições por protocolo aleatório\n")
print(f"{'Modelo':<20}{'Protocolo':<25}{'treinos':>8}{'tempo/aval.':>13}{'MAE médio':>11}{'P5':>7}{'P95':>7}{'DP':>7}{'máx':>9}")
for nome_m, mk in MODELOS.items():
    for nome_p, (reps, fn) in PROTOCOLOS.items():
        t0 = time.perf_counter()
        vals = np.array([fn(mk, s) for s in range(reps)])
        dt = (time.perf_counter() - t0) / reps
        res[(nome_m, nome_p)] = (vals, dt)
        print(f"{nome_m:<20}{nome_p:<25}{N_TREINOS[nome_p]:>8}{dt * 1000:>11.1f}ms{vals.mean():>11.2f}"
              f"{np.percentile(vals, 5):>7.2f}{np.percentile(vals, 95):>7.2f}{vals.std():>7.2f}{vals.max():>9.2f}")
    print()

# Quantas vezes o modelo "ganha" à baseline com uma única avaliação (decisão que mudaria a conclusão)?
print("Proporção de avaliações em que o Ridge + log1p parece MELHOR do que a baseline (mesma seed/divisão):")
for nome_p, (reps, _) in PROTOCOLOS.items():
    b = res[("Baseline mediana", nome_p)][0]
    r = res[("Ridge λ=10 + log1p", nome_p)][0]
    print(f"  {nome_p:<25}{np.mean(r < b):>6.0%}")

# ---------- figura
fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.6), gridspec_kw={"width_ratios": [1.6, 1]})
fig.patch.set_facecolor(C["bg"])
nomes_p = list(PROTOCOLOS)
cores = {"Baseline mediana": C["red"], "Ridge λ=10 + log1p": C["blue"], "RF + log1p": C["teal"]}
for i, nome_m in enumerate(MODELOS):
    dados = [res[(nome_m, p)][0] for p in nomes_p]
    pos = np.arange(len(nomes_p)) + (i - 1) * 0.26
    bp = a1.boxplot(dados, positions=pos, widths=0.22, patch_artist=True, showfliers=False)
    for b in bp["boxes"]:
        b.set(facecolor=cores[nome_m], alpha=0.75, edgecolor=cores[nome_m])
    for el in ("whiskers", "caps", "medians"):
        for ln in bp[el]:
            ln.set(color=cores[nome_m])
    a1.plot([], [], color=cores[nome_m], lw=8, alpha=0.75, label=nome_m)
a1.set_xticks(np.arange(len(nomes_p)))
a1.set_xticklabels([p.replace(" estratif.", "\nestratif.") for p in nomes_p], fontsize=9)
a1.set_ylabel("MAE")
a1.set_title(f"Estabilidade do MAE por protocolo ({N_REP} repetições; LOO é determinístico)")
a1.legend(fontsize=8, loc="upper right")

tempos = [res[("RF + log1p", p)][1] for p in nomes_p]
a2.barh(nomes_p[::-1], [t for t in tempos[::-1]], color=C["grey"])
for j, t in enumerate(tempos[::-1]):
    a2.text(t, j, f" {t:.2f} s", va="center", fontsize=9, color=C["text2"])
a2.set_xlabel("Segundos por avaliação (RF, 300 árvores)")
a2.set_title("Custo computacional")
a2.set_xlim(0, max(tempos) * 1.3)
plt.tight_layout()
FIG.parent.mkdir(exist_ok=True)
plt.savefig(FIG, dpi=150, facecolor=C["bg"])
print(f"\nFigura gravada em {FIG.relative_to(RAIZ)}")
