"""KPIs do serviço, calculados no DW (SQL parametrizado).

Só episódios do projeto (origem = 'base'); a previsão do modelo usa as previsões OOF.
"""
from __future__ import annotations

from dataclasses import dataclass

SEM_PATOLOGIA = "Sem patologia registada"


@dataclass
class Filtros:
    meses: list[int] | None = None
    perfis: list[str] | None = None
    grupos_C: list[str] | None = None


def filtro_sql(f: Filtros, alias: str = "d") -> tuple[str, list]:
    """Cláusula WHERE (sobre dim_episodio com o `alias`) e parâmetros."""
    cond, params = [f"{alias}.origem = 'base'"], []  # só episódios do projeto (sem demo/uploads)
    for valores, expr in ((f.meses, f"{alias}.mes_admissao"),
                          (f.perfis, f"{alias}.perfil"),
                          (f.grupos_C, f"coalesce({alias}.grupo_C, '{SEM_PATOLOGIA}')")):
        if valores:
            cond.append(f"{expr} IN ({', '.join('?' * len(valores))})")
            params += list(valores)
    return " AND ".join(cond), params


def _um(con, sql, params):
    return con.execute(sql, params).fetchall()[0][0]


def kpis_servico(con, f: Filtros) -> dict[str, float | None]:
    where, p = filtro_sql(f)
    n = _um(con, f"SELECT count(*) FROM dim_episodio d WHERE {where}", p)
    chaves = ["los_mediana_dias", "pct_horas_dessaturacao", "pct_perfil_dessaturacoes",
              "pct_registos_validos", "pct_previsto_respiratorio"]
    if n == 0:
        return {"n_episodios": 0, **{c: None for c in chaves}}
    los = _um(con, f"SELECT median(los_dias) FROM dim_episodio d WHERE {where}", p)
    sv = con.execute(
        f"""SELECT 100 * avg(CASE WHEN f.valido THEN f.dessaturacao::INT END),
                   100 * avg(f.valido::INT)
            FROM fact_sinais_hora f JOIN dim_episodio d USING (episodio_key) WHERE {where}""",
        p).fetchall()[0]
    perfil = _um(con, f"SELECT 100 * avg((d.perfil = 'Perfil com dessaturações')::INT) "
                      f"FROM dim_episodio d WHERE {where}", p)
    resp = _um(con, f"""SELECT 100 * avg((pr.valor_previsto = 'Respiratória')::INT)
                        FROM fact_predicao pr JOIN dim_episodio d USING (episodio_key)
                        WHERE pr.modelo_key = 'cls_D_rf' AND pr.tipo = 'oof' AND {where}""", p)
    return {"n_episodios": n, "los_mediana_dias": los, "pct_horas_dessaturacao": sv[0],
            "pct_perfil_dessaturacoes": perfil, "pct_registos_validos": sv[1],
            "pct_previsto_respiratorio": resp}
