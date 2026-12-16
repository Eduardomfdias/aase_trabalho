"""Carga: constrói o DW (DuckDB, esquema em estrela) a partir dos CSV brutos."""
from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

import duckdb
import pandas as pd

from etl.extract import ler_patologias, ler_sinais
from etl.modelos import ModeloInfo, agrupar, carregar_modelos
from etl.oof import previsoes_oof
from etl.score import pontuar
from etl.transform import (features_24h, features_episodio, motivo_inelegivel_24h, norm_pat,
                           motivo_invalidade, parse_data, safe_float, validar_registos)

DEPLOY = Path(__file__).resolve().parent.parent
DB_PADRAO = DEPLOY / "dw" / "aase.duckdb"
SCHEMA = Path(__file__).with_name("schema.sql")
DIAS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]
COLS_24H = ["n_registos_janela", "n_spo2_validos", "n_all_validos",
            "sat_o2_mean", "sat_o2_std", "sat_o2_min", "sat_o2_max",
            "puls_rate_mean", "puls_rate_std", "puls_rate_min", "puls_rate_max",
            "perfusion_mean", "perfusion_std", "perfusion_min", "perfusion_max",
            "desat_count", "desat_pct", "carga_desat_janela", "carga_dessaturacao_futura"]
COLS_EP = ["n_registos", "sat_o2_mean", "sat_o2_std", "sat_o2_min", "sat_o2_max",
           "puls_rate_mean", "puls_rate_std", "puls_rate_min", "puls_rate_max",
           "perfusion_mean", "perfusion_std", "perfusion_min", "perfusion_max",
           "desat_count", "desat_pct", "carga_dessaturacao"]


def abrir(db_path: Path | None = None) -> duckdb.DuckDBPyConnection:
    caminho = Path(db_path or os.environ.get("AASE_DB") or DB_PADRAO)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(caminho))


def executar(con, sql: str, params: list | None = None):
    """Executa e consome o resultado (o DuckDB 2.x não aceita resultados pendentes)."""
    cur = con.execute(sql, params) if params is not None else con.execute(sql)
    return cur.fetchall()


def executar_script(con, script: str):
    for instr in (i.strip() for i in script.split(";")):
        linhas = [l for l in instr.splitlines() if not l.strip().startswith("--")]
        if "\n".join(linhas).strip():
            executar(con, instr)


def _turno(h: int) -> str:
    return "manhã" if 8 <= h <= 15 else ("tarde" if h >= 16 else "noite")


def _inserir(con, tabela: str, linhas: list[dict]):
    if not linhas:
        return
    df = pd.DataFrame(linhas)
    con.register("_tmp", df)
    cols = ", ".join(df.columns)
    executar(con, f"INSERT INTO {tabela} ({cols}) SELECT {cols} FROM _tmp")
    con.unregister("_tmp")


def _nova_execucao(con, tipo: str, descricao: str) -> int:
    eid = executar(con, "SELECT coalesce(max(execucao_id), 0) + 1 FROM etl_execucao")[0][0]
    executar(con, "INSERT INTO etl_execucao (execucao_id, inicio, tipo, descricao) VALUES (?, ?, ?, ?)",
                [eid, datetime.now(), tipo, descricao])
    return eid


def _fechar_execucao(con, eid: int, n_ep: int, n_reg: int):
    executar(con, "UPDATE etl_execucao SET fim = ?, n_episodios = ?, n_registos = ? WHERE execucao_id = ?",
                [datetime.now(), n_ep, n_reg, eid])


def carregar_dim_modelo(con, modelos: dict[str, ModeloInfo]):
    linhas = []
    for mid, m in modelos.items():
        meta = m.meta
        linhas.append({
            "modelo_key": mid, "nome": m.nome, "tarefa": meta.get("tarefa"), "objetivo": m.objetivo,
            "algoritmo": meta.get("modelo") or (
                " + ".join(type(s).__name__ for _, s in m.estimador.steps)
                if hasattr(m.estimador, "steps") else type(m.estimador).__name__),
            "grao": m.grao, "features": json.dumps(m.features, ensure_ascii=False),
            "n_treino": meta.get("n_treino"), "validacao": meta.get("validacao", "—"),
            "metricas_cv": json.dumps(meta.get("metricas_cv", {}), ensure_ascii=False),
            "aprovado": m.aprovado, "aviso": m.aviso, "sklearn": meta.get("sklearn"),
            "data_treino": meta.get("data"), "meta_json": json.dumps(meta, ensure_ascii=False, default=str),
        })
    _inserir(con, "dim_modelo", linhas)


def inserir_episodios(con, sv: list[dict], pat: list[dict], modelos: dict[str, ModeloInfo],
                      origem: str, execucao_id: int, com_oof: bool, nota: str | None = None) -> dict:
    """Limpa, calcula features, pontua e insere os episódios de `sv` no DW."""
    validos, invalidos = validar_registos(sv)
    fe = features_episodio(sv, pat)
    f24 = features_24h(sv)
    f24_por_ep = {r["episodio"]: r for r in f24}
    agora = datetime.now()

    # previsões (congeladas + OOF)
    pred = pontuar(modelos, fe, f24)
    if com_oof:
        pred += previsoes_oof(modelos, fe, f24)
    perfil = {p["episodio"]: p["valor_previsto"] for p in pred
              if p["modelo_id"] == "clu_kmeans_k2" and p["tipo"] == "congelado"}

    # tempo e hora de internamento
    t0: dict[str, datetime] = {}
    tempos, linhas_sv = {}, []
    for i, r in enumerate(sv):
        d, h = parse_data(r["data"]), safe_float(r["hora"])
        ts = datetime(d.year, d.month, d.day, int(h)) if d and h is not None and 0 <= h <= 23 else None
        if ts and (r["episodio"] not in t0 or ts < t0[r["episodio"]]):
            t0[r["episodio"]] = ts
        linhas_sv.append((r, ts))
    reg0 = executar(con, "SELECT coalesce(max(registo_id), 0) FROM fact_sinais_hora")[0][0]
    fact_sv = []
    for i, (r, ts) in enumerate(linhas_sv, start=1):
        motivo = motivo_invalidade(r)
        sat = safe_float(r["sat_o2"])
        valido = motivo is None
        tk = None
        if ts:
            tk = int(ts.strftime("%Y%m%d%H"))
            tempos[tk] = {"tempo_key": tk, "data": ts.date(), "hora": ts.hour,
                          "dia_semana": DIAS[ts.weekday()], "mes": ts.month, "turno": _turno(ts.hour)}
        desat = bool(valido and sat < 90)
        fact_sv.append({
            "registo_id": reg0 + i, "episodio_key": r["episodio"], "tempo_key": tk,
            "hora_internamento": int((ts - t0[r["episodio"]]).total_seconds() // 3600) if ts else None,
            "sat_o2": sat, "puls_rate": safe_float(r["puls_rate"]), "perfusion": safe_float(r["perfusion"]),
            "valido": valido, "motivo_invalido": motivo, "dessaturacao": desat,
            "carga_desat": round(90 - sat, 4) if desat else 0.0,
        })

    # dimensões
    eps = sorted({r["episodio"] for r in sv})
    sv_por_ep: dict[str, list] = {}
    for r in sv:
        sv_por_ep.setdefault(r["episodio"], []).append(r)
    fe_por_ep = {r["episodio"]: r for r in fe}
    dim_ep = []
    for ep in eps:
        f = fe_por_ep.get(ep, {})
        pp = f.get("pat_predominante")
        j = f24_por_ep.get(ep)
        dim_ep.append({
            "episodio_key": ep, "mes_admissao": t0[ep].month if ep in t0 else None,
            "data_admissao": t0[ep].date() if ep in t0 else None,
            "duracao_dias": f.get("duracao_dias"), "origem": origem, "perfil": perfil.get(ep),
            "pat_predominante": pp, "grupo_C": agrupar(pp, "C"), "grupo_D": agrupar(pp, "D"),
            "los_dias": j["los_dias"] if j else None,
            "motivo_inelegivel_24h": None if j else motivo_inelegivel_24h(sv_por_ep[ep]),
            "nota": nota,
        })
    _inserir(con, "dim_episodio", dim_ep)

    novos_t = [t for k, t in tempos.items()]
    if novos_t:
        con.register("_t", pd.DataFrame(novos_t))
        executar(con, "INSERT INTO dim_tempo SELECT * FROM _t WHERE tempo_key NOT IN (SELECT tempo_key FROM dim_tempo)")
        con.unregister("_t")

    fact_pat, pats = [], {}
    for r in pat:
        nome = norm_pat(r["patologia"]) if r.get("patologia", "").strip() else None
        d = parse_data(r["data"])
        if nome:
            pats[nome] = {"patologia_key": nome, "grupo_C": agrupar(nome, "C"), "grupo_D": agrupar(nome, "D")}
        fact_pat.append({"episodio_key": r["episodio"], "data": d, "patologia_key": nome,
                         "patologia_original": r.get("patologia")})
    if pats:
        con.register("_p", pd.DataFrame(list(pats.values())))
        executar(con, "INSERT INTO dim_patologia SELECT * FROM _p "
                    "WHERE patologia_key NOT IN (SELECT patologia_key FROM dim_patologia)")
        con.unregister("_p")
    # episódios que só aparecem nas patologias também precisam de linha em dim_episodio
    so_pat = sorted({r["episodio"] for r in pat} - set(eps))
    _inserir(con, "dim_episodio", [{"episodio_key": e, "origem": origem, "nota": nota} for e in so_pat])

    _inserir(con, "fact_sinais_hora", fact_sv)
    _inserir(con, "fact_patologia_dia", fact_pat)

    fact_ep = []
    for f in fe:
        linha = {"episodio_key": f["episodio"], **{c: f[c] for c in COLS_EP}}
        j = f24_por_ep.get(f["episodio"])
        for c in COLS_24H:
            linha[f"j24_{c}"] = j[c] if j else None
        fact_ep.append(linha)
    _inserir(con, "fact_episodio", fact_ep)

    # episódios usados no treino de cada modelo congelado (só os da origem 'base')
    treino = {}
    if origem == "base":
        com_pat = {f["episodio"] for f in fe if f["pat_predominante"]}
        for mid, m in modelos.items():
            treino[mid] = (set(f24_por_ep) if m.grao == "24h"
                           else com_pat if mid.startswith("cls_") else set(fe_por_ep))

    _inserir(con, "fact_predicao", [{
        "execucao_id": execucao_id, "episodio_key": p["episodio"], "modelo_key": p["modelo_id"],
        "tipo": p["tipo"], "valor_previsto": p["valor_previsto"], "valor_num": p["valor_num"],
        "score": p["score"], "in_sample": p["tipo"] == "congelado" and p["episodio"] in treino.get(p["modelo_id"], set()),
        "data_pontuacao": agora,
    } for p in pred])

    return {"n_episodios": len(set(eps) | set(so_pat)), "n_registos": len(sv),
            "n_validos": len(validos), "episodios": eps, "elegiveis_24h": sorted(f24_por_ep)}


def construir_dw(con, sinais_path, patologias_path, modelos_dir) -> dict:
    """ETL completo e idempotente: recria o esquema e carrega tudo."""
    executar_script(con, SCHEMA.read_text(encoding="utf-8"))
    modelos = carregar_modelos(Path(modelos_dir))
    eid = _nova_execucao(con, "completo", "Carga completa a partir dos CSV brutos")
    carregar_dim_modelo(con, modelos)
    res = inserir_episodios(con, ler_sinais(sinais_path), ler_patologias(patologias_path),
                            modelos, origem="base", execucao_id=eid, com_oof=True)
    _fechar_execucao(con, eid, res["n_episodios"], res["n_registos"])
    return res
