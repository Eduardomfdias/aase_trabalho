from conftest import MODELOS, PATOLOGIAS_CSV, SINAIS_CSV
from etl.load import construir_dw


def _n(con, sql):
    return con.execute(sql).fetchone()[0]


def test_contagens_dw(dw):
    assert _n(dw, "SELECT count(*) FROM fact_sinais_hora") == 9857
    assert _n(dw, "SELECT count(*) FROM fact_sinais_hora WHERE valido") == 9615
    assert _n(dw, "SELECT count(*) FROM fact_patologia_dia") == 696
    assert _n(dw, "SELECT count(*) FROM dim_episodio") == 47
    assert _n(dw, "SELECT count(*) FROM fact_episodio") == 47
    assert _n(dw, "SELECT count(*) FROM dim_modelo") == 8
    assert _n(dw, "SELECT count(*) FROM dim_episodio WHERE los_dias IS NOT NULL") == 40


def test_sem_orfaos(dw):
    for sql in [
        "SELECT count(*) FROM fact_sinais_hora f LEFT JOIN dim_episodio d USING (episodio_key) WHERE d.episodio_key IS NULL",
        "SELECT count(*) FROM fact_sinais_hora f LEFT JOIN dim_tempo t USING (tempo_key) WHERE f.tempo_key IS NOT NULL AND t.tempo_key IS NULL",
        "SELECT count(*) FROM fact_patologia_dia f LEFT JOIN dim_patologia p USING (patologia_key) WHERE f.patologia_key IS NOT NULL AND p.patologia_key IS NULL",
        "SELECT count(*) FROM fact_patologia_dia f LEFT JOIN dim_episodio d USING (episodio_key) WHERE d.episodio_key IS NULL",
        "SELECT count(*) FROM fact_predicao f LEFT JOIN dim_modelo m USING (modelo_key) WHERE m.modelo_key IS NULL",
        "SELECT count(*) FROM fact_predicao f LEFT JOIN dim_episodio d USING (episodio_key) WHERE d.episodio_key IS NULL",
    ]:
        assert _n(dw, sql) == 0, sql


def test_idempotente(tmp_path):
    from etl.load import abrir
    con = abrir(tmp_path / "x.duckdb")
    r1 = construir_dw(con, SINAIS_CSV, PATOLOGIAS_CSV, MODELOS)
    r2 = construir_dw(con, SINAIS_CSV, PATOLOGIAS_CSV, MODELOS)
    assert r1["n_episodios"] == r2["n_episodios"] == 47
    assert r1["n_registos"] == r2["n_registos"] == 9857
    assert _n(con, "SELECT count(*) FROM fact_sinais_hora") == 9857
    assert _n(con, "SELECT count(*) FROM etl_execucao") == 1


def test_predicoes(dw):
    tipos = dict(dw.execute(
        "SELECT tipo, count(DISTINCT modelo_key) FROM fact_predicao GROUP BY tipo").fetchall())
    assert tipos == {"congelado": 8, "oof": 7}
    # fora do treino: só os 8 episódios sem patologia, nos 4 classificadores
    assert _n(dw, "SELECT count(*) FROM fact_predicao WHERE tipo='congelado' AND NOT in_sample") == 8 * 4
    assert _n(dw, "SELECT count(DISTINCT modelo_key) FROM fact_predicao WHERE tipo='congelado' AND NOT in_sample") == 4
    assert _n(dw, "SELECT count(*) FROM fact_predicao WHERE tipo='oof' AND in_sample") == 0
    assert _n(dw, "SELECT count(*) FROM dim_episodio WHERE perfil = 'Perfil com dessaturações'") == 11


def test_kpi_sql(dw):
    v = _n(dw, "SELECT avg(dessaturacao::INT) FROM fact_sinais_hora WHERE valido")
    assert abs(v - 119 / 9615) <= 1e-4
