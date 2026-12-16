import io

import pytest

from conftest import DEPLOY, MODELOS, PATOLOGIAS_CSV, SINAIS_CSV
from etl.incremental import ErroEpisodio, adicionar_episodio
from etl.load import abrir, construir_dw

DEMO = DEPLOY / "dados_demo" / "EPN01.csv"
CAB = "episodio,data,hora,sat_o2,puls_rate,perfusion\n"


@pytest.fixture
def con(tmp_path):
    c = abrir(tmp_path / "t.duckdb")
    construir_dw(c, SINAIS_CSV, PATOLOGIAS_CSV, MODELOS)
    return c


def _n(con, sql):
    return con.execute(sql).fetchone()[0]


def _contagens(con):
    return tuple(_n(con, f"SELECT count(*) FROM {t}") for t in
                 ("dim_episodio", "fact_sinais_hora", "fact_predicao", "fact_episodio"))


def test_adiciona_demo(con):
    r = adicionar_episodio(con, DEMO, MODELOS)
    assert r["episodio"] == "EPN01" and r["elegivel_24h"]
    assert _n(con, "SELECT count(*) FROM dim_episodio") == 48
    assert _n(con, "SELECT origem FROM dim_episodio WHERE episodio_key='EPN01'") == "demo"
    assert _n(con, "SELECT nota FROM dim_episodio WHERE episodio_key='EPN01'").startswith("réplica de EP")
    assert _n(con, "SELECT count(*) FROM fact_predicao WHERE episodio_key='EPN01' AND tipo='congelado' AND NOT in_sample") == 8
    assert _n(con, "SELECT count(*) FROM fact_predicao WHERE episodio_key='EPN01' AND tipo='oof'") == 0
    assert _n(con, "SELECT perfil FROM dim_episodio WHERE episodio_key='EPN01'") == "Perfil com dessaturações"
    assert _n(con, "SELECT count(*) FROM etl_execucao WHERE tipo='incremental'") == 1


def test_recusa_duplicado(con):
    adicionar_episodio(con, DEMO, MODELOS)
    antes = _contagens(con)
    with pytest.raises(ErroEpisodio, match="já existe"):
        adicionar_episodio(con, DEMO, MODELOS)
    assert _contagens(con) == antes


def test_recusa_formato(con):
    antes = _contagens(con)
    with pytest.raises(ErroEpisodio):
        adicionar_episodio(con, io.StringIO("episodio,data,hora,sat_o2,puls_rate\nEPZ,2024-05-01,1,95,140\n"), MODELOS)
    with pytest.raises(ErroEpisodio, match="um só episódio"):
        adicionar_episodio(con, io.StringIO(CAB + "EPZ,2024-05-01,1,95,140,1\nEPY,2024-05-01,1,95,140,1\n"), MODELOS)
    with pytest.raises(ErroEpisodio):
        adicionar_episodio(con, io.StringIO(""), MODELOS)
    assert _contagens(con) == antes


def test_inelegivel_24h(con):
    csv = CAB + "".join(f"EPZ,2024-05-01,{h},95,140,1.2\n" for h in range(4))
    r = adicionar_episodio(con, io.StringIO(csv), MODELOS)
    assert not r["elegivel_24h"] and r["motivo"]
    mods = {m for (m,) in con.execute(
        "SELECT modelo_key FROM fact_predicao WHERE episodio_key='EPZ'").fetchall()}
    assert mods == {"clu_kmeans_k2", "cls_A_knn5", "cls_C_knn5", "cls_D_rf", "cls_D_arvore"}


def test_datas_ddmmyyyy(con):
    csv = CAB + "".join(f"EPW,30/05/2024,{h},95,140,1.2\n" for h in range(3))
    r = adicionar_episodio(con, io.StringIO(csv), MODELOS)
    assert r["n_validos"] == 3
    assert _n(con, "SELECT mes_admissao FROM dim_episodio WHERE episodio_key='EPW'") == 5


def test_sem_registos_validos(con):
    antes = _contagens(con)
    with pytest.raises(ErroEpisodio, match="válid"):
        adicionar_episodio(con, io.StringIO(CAB + "EPV,2024-05-01,1,20,140,1\n"), MODELOS)
    assert _contagens(con) == antes


def test_demo_preserva_validade(con):
    """O ruído da réplica não pode transformar registos inválidos do EP001 em válidos."""
    r = adicionar_episodio(con, DEMO, MODELOS)
    validos_ep001 = _n(con, "SELECT count(*) FROM fact_sinais_hora WHERE episodio_key='EP001' AND valido")
    assert r["n_validos"] == validos_ep001
