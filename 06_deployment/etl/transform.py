"""Transformação: regras de limpeza e cálculo de features.

Fonte única das regras usadas pelo ETL e pela app. As funções são portadas de
03_data_preparation/data_preparation.ipynb (células indicadas) e a paridade com
os datasets da DP é verificada em tests/test_features_paridade.py.
"""
from __future__ import annotations

import statistics as _stats
from collections import Counter, defaultdict
from datetime import date as _date

# --- célula 4 -----------------------------------------------------------------


def safe_float(v):
    try:
        return float(v)
    except (ValueError, TypeError):
        return None


def norm_ep(ep_id):
    """Normaliza IDs: remove espaços e converte para maiúsculas."""
    return ep_id.strip().replace(" ", "").upper()


MAPA_PAT = {
    "doenca das membranas hialinas":  "Doença das Membranas Hialinas",
    "doença das membranas hialinas":  "Doença das Membranas Hialinas",
    "dmh":                            "Doença das Membranas Hialinas",
    "icterícia neonatal":             "Icterícia Neonatal",
    "ictericia neonatal":             "Icterícia Neonatal",
    "anemia":                         "Anemia",
    "citomegalovírus":                "Citomegalovírus",
    "citomegalovirus":                "Citomegalovírus",
    "cmv":                            "Citomegalovírus",
    "displasia broncopulmonar":       "Displasia Broncopulmonar",
    "persistência do canal arterial": "Persistência do Canal Arterial",
    "refluxo gastroesofágico":        "Refluxo Gastroesofágico",
    "refluxo gastroesofagico":        "Refluxo Gastroesofágico",
    "sépsis":                         "Sépsis",
    "sepsis":                         "Sépsis",
    "lesão renal aguda":              "Lesão Renal Aguda",
    "retinopatia da prematuridade":   "Retinopatia da Prematuridade",
    "icterícia":                      "Icterícia Neonatal",
    "ictericia":                      "Icterícia Neonatal",
}


def norm_pat(p):
    return MAPA_PAT.get(p.strip().lower(), p.strip().title())


# --- célula 6 -----------------------------------------------------------------


def parse_data(d):
    d = d.strip()
    if "/" in d:
        parts = d.split("/")
        if len(parts) == 3:
            try:
                if len(parts[2]) == 4:           # DD/MM/YYYY
                    return _date(int(parts[2]), int(parts[1]), int(parts[0]))
            except (ValueError, TypeError):
                return None
    elif "-" in d:
        parts = d.split("-")
        if len(parts) == 3 and len(parts[0]) == 4:
            try:
                y, m, day = int(parts[0]), int(parts[1]), int(parts[2])
                if m > 12:           # YYYY-DD-MM → swap
                    m, day = day, m
                return _date(y, m, day)
            except (ValueError, TypeError):
                return None
    return None


# --- célula 10 ----------------------------------------------------------------


def _motivos(r) -> list[str]:
    sat = safe_float(r.get("sat_o2"))
    puls = safe_float(r.get("puls_rate"))
    perf = safe_float(r.get("perfusion"))
    hora = safe_float(r.get("hora"))
    m = []
    if sat is None or not (50 <= sat <= 100):
        m.append("SpO₂ fora [50,100]")
    if puls is None or not (50 <= puls <= 350):
        m.append("FC fora [50,350]")
    if perf is None or not (0 <= perf <= 20):
        m.append("Perfusão fora [0,20]")
    if hora is None or not (0 <= hora <= 23):
        m.append("Hora inválida")
    return m


def motivo_invalidade(r: dict) -> str | None:
    """Motivos (separados por '; ') pelos quais o registo é inválido; None se válido."""
    m = _motivos(r)
    return "; ".join(m) if m else None


def validar_registos(sv: list[dict]) -> tuple[list[dict], list[dict]]:
    """Separa registos válidos/inválidos (regra da célula 10). Inválidos levam `motivo`."""
    validos, invalidos = [], []
    for r in sv:
        m = _motivos(r)
        if m:
            invalidos.append({**r, "motivo": "; ".join(m)})
        else:
            validos.append(r)
    return validos, invalidos


# --- células 14 e 16: features do episódio completo -----------------------------

FEATS_EPISODIO_6 = ["sat_o2_mean", "sat_o2_min", "sat_o2_std", "desat_pct",
                    "puls_rate_mean", "perfusion_mean"]


def _pat_predominante(pat_ep: list[dict]):
    cnt = Counter(norm_pat(r["patologia"]) for r in pat_ep if r.get("patologia", "").strip())
    if not cnt:
        return None
    max_n = max(cnt.values())
    return sorted(p for p, n in cnt.items() if n == max_n)[0]


def features_episodio(sv: list[dict], pat: list[dict]) -> list[dict]:
    """Uma linha por episódio com as colunas de dataset_final.csv (sem pat_label)."""
    validos, _ = validar_registos(sv)
    ep_sv = defaultdict(lambda: {"sat": [], "puls": [], "perf": [], "dias": set()})
    for r in validos:
        d = ep_sv[r["episodio"]]
        d["sat"].append(safe_float(r["sat_o2"]))
        d["puls"].append(safe_float(r["puls_rate"]))
        d["perf"].append(safe_float(r["perfusion"]))
        d_pars = parse_data(r["data"])
        d["dias"].add(d_pars if d_pars else r["data"].strip())

    pat_por_ep = defaultdict(list)
    for r in pat:
        pat_por_ep[r["episodio"]].append(r)

    linhas = []
    for ep in sorted(ep_sv):
        d = ep_sv[ep]
        sat, puls, perf = d["sat"], d["puls"], d["perf"]
        n = len(sat)
        desat = [v for v in sat if v < 90]
        linhas.append({
            "episodio":           ep,
            "n_registos":         n,
            "sat_o2_mean":        round(_stats.mean(sat), 4),
            "sat_o2_std":         round(_stats.stdev(sat) if n > 1 else 0, 4),
            "sat_o2_min":         round(min(sat), 4),
            "sat_o2_max":         round(max(sat), 4),
            "puls_rate_mean":     round(_stats.mean(puls), 4),
            "puls_rate_std":      round(_stats.stdev(puls) if n > 1 else 0, 4),
            "puls_rate_min":      round(min(puls), 4),
            "puls_rate_max":      round(max(puls), 4),
            "perfusion_mean":     round(_stats.mean(perf), 4),
            "perfusion_std":      round(_stats.stdev(perf) if n > 1 else 0, 4),
            "perfusion_min":      round(min(perf), 4),
            "perfusion_max":      round(max(perf), 4),
            "desat_count":        len(desat),
            "desat_pct":          round(len(desat) / n * 100, 4),
            "carga_dessaturacao": round(sum(90 - v for v in desat), 4),
            "duracao_dias":       len(d["dias"]),
            "pat_predominante":   _pat_predominante(pat_por_ep.get(ep, [])),
        })
    return linhas


# --- células 6 e 8: deduplicação de timestamps -----------------------------------


def _mediana(vals):
    v = [x for x in vals if x is not None]
    return _stats.median(v) if v else None


def deduplicar(sv: list[dict]) -> list[dict]:
    """Consolida registos com o mesmo (episódio, data, hora) pela mediana.

    Devolve só registos com timestamp válido, com `_data_parsed` e `_hora_num`.
    """
    grupos = defaultdict(list)
    for r in sv:
        d = parse_data(r["data"])
        h = safe_float(r["hora"])
        if d is None or h is None or not (0 <= h <= 23):
            continue
        grupos[(r["episodio"], d, int(h))].append(r)

    saida = []
    for (ep, d, h), rs in grupos.items():
        if len(rs) == 1:
            saida.append({**rs[0], "_data_parsed": d, "_hora_num": h})
            continue
        novo = {"episodio": ep, "data": rs[0]["data"], "hora": str(h),
                "_data_parsed": d, "_hora_num": h}
        for col in ("sat_o2", "puls_rate", "perfusion"):
            m = _mediana([safe_float(x[col]) for x in rs])
            novo[col] = str(round(m, 4)) if m is not None else ""
        saida.append(novo)
    return saida


# --- células 23 e 26: features das primeiras 24h ---------------------------------

JANELA_H = 24


def _registos_temporais(sv: list[dict]) -> dict[str, list[dict]]:
    regs = []
    for r in deduplicar(sv):
        sat, puls, perf = safe_float(r["sat_o2"]), safe_float(r["puls_rate"]), safe_float(r["perfusion"])
        spo2_ok = sat is not None and 50 <= sat <= 100
        all_ok = (spo2_ok and puls is not None and 50 <= puls <= 350
                  and perf is not None and 0 <= perf <= 20)
        regs.append({"episodio": r["episodio"], "data_date": r["_data_parsed"],
                     "hora_num": r["_hora_num"], "sat_o2": sat, "puls_rate": puls,
                     "perfusion": perf, "spo2_ok": spo2_ok, "all_ok": all_ok})
    regs.sort(key=lambda r: (r["episodio"], r["data_date"], r["hora_num"]))
    por_ep = defaultdict(list)
    for r in regs:
        por_ep[r["episodio"]].append(r)
    return por_ep


def _stats_spo2(records):
    vals = [r["sat_o2"] for r in records if r["spo2_ok"]]
    if not vals:
        return None
    return {
        "sat_o2_mean": round(_stats.mean(vals), 4),
        "sat_o2_std":  round(_stats.stdev(vals) if len(vals) > 1 else 0, 4),
        "sat_o2_min":  round(min(vals), 4),
        "sat_o2_max":  round(max(vals), 4),
        "desat_count": sum(1 for v in vals if v < 90),
        "desat_pct":   round(sum(1 for v in vals if v < 90) / len(vals) * 100, 4),
        "carga_desat_janela": round(sum(90 - v for v in vals if v < 90), 4),
        "n_spo2_validos": len(vals),
    }


def _stats_all(records):
    puls = [r["puls_rate"] for r in records if r["all_ok"]]
    perf = [r["perfusion"] for r in records if r["all_ok"]]
    n = len(puls)
    if not puls:
        return None
    return {
        "puls_rate_mean": round(_stats.mean(puls), 4),
        "puls_rate_std":  round(_stats.stdev(puls) if n > 1 else 0, 4),
        "puls_rate_min":  round(min(puls), 4),
        "puls_rate_max":  round(max(puls), 4),
        "perfusion_mean": round(_stats.mean(perf), 4),
        "perfusion_std":  round(_stats.stdev(perf) if n > 1 else 0, 4),
        "perfusion_min":  round(min(perf), 4),
        "perfusion_max":  round(max(perf), 4),
        "n_all_validos":  n,
    }


def _avaliar_24h(records: list[dict]) -> tuple[dict | None, str | None]:
    """Devolve (linha, None) se elegível, ou (None, motivo)."""
    if not records:
        return None, "Sem registos com data/hora válidas"
    t0_d, t0_h = records[0]["data_date"], records[0]["hora_num"]
    delta = [(r["data_date"] - t0_d).days * 24 + (r["hora_num"] - t0_h) for r in records]
    janela = [r for r, d in zip(records, delta) if d < JANELA_H]
    futuro = [r for r, d in zip(records, delta) if d >= JANELA_H]
    n_j = sum(r["spo2_ok"] for r in janela)
    n_f = sum(r["spo2_ok"] for r in futuro)
    if n_j < 5:
        return None, f"Menos de 5 medições de SpO₂ válidas nas primeiras 24h ({n_j})"
    if n_f < 3:
        return None, f"Menos de 3 medições de SpO₂ válidas depois das 24h ({n_f})"
    s_spo2, s_all = _stats_spo2(janela), _stats_all(janela)
    if s_spo2 is None or s_all is None:
        return None, "Sem medições de FC/perfusão válidas nas primeiras 24h"
    horas = delta[-1] + 1
    linha = {
        "episodio": records[0]["episodio"], "n_registos_janela": len(janela), **s_spo2, **s_all,
        "maior_intervalo_h": max(b - a for a, b in zip(delta, delta[1:])) if len(delta) > 1 else 0,
        "dias_calendario": len({r["data_date"] for r in records}),
        "los_horas": horas,
        "los_dias": round(horas / 24, 4),
        "n_registos_futuro": len(futuro),
        "n_spo2_futuro_validos": n_f,
        "carga_dessaturacao_futura": round(
            sum(90 - r["sat_o2"] for r in futuro if r["spo2_ok"] and r["sat_o2"] < 90), 4),
    }
    return linha, None


def features_24h(sv: list[dict]) -> list[dict]:
    """Uma linha por episódio elegível (colunas de dataset_los_24h.csv + alvo futuro)."""
    linhas = []
    for ep, recs in sorted(_registos_temporais(sv).items()):
        linha, _ = _avaliar_24h(recs)
        if linha:
            linhas.append(linha)
    return linhas


def motivo_inelegivel_24h(sv_ep: list[dict]) -> str | None:
    """Motivo pelo qual um episódio (registos de um só episódio) não é elegível; None se for."""
    por_ep = _registos_temporais(sv_ep)
    recs = next(iter(por_ep.values()), [])
    _, motivo = _avaliar_24h(recs)
    return motivo
