import pytest

from conftest import MODELOS, PATOLOGIAS_CSV, SINAIS_CSV
from app.lib.avaliacao import matriz_confusao, metricas_dw
from app.lib.monitor import drift_episodio
from etl.load import abrir, construir_dw


def test_drift_base_dentro(dw):
    df = drift_episodio(dw, "EP001")
    assert not df.empty
    assert set(df.columns) == {"feature", "valor", "min_treino", "max_treino", "percentil", "fora_intervalo"}
    assert not df["fora_intervalo"].any()


def test_drift_extremo(tmp_path):
    con = abrir(tmp_path / "d.duckdb")
    construir_dw(con, SINAIS_CSV, PATOLOGIAS_CSV, MODELOS)
    con.execute("INSERT INTO dim_episodio (episodio_key, origem) VALUES ('EPX', 'demo')").fetchall()
    con.execute("INSERT INTO fact_episodio (episodio_key, sat_o2_mean, sat_o2_min, sat_o2_std, desat_pct, "
                "puls_rate_mean, perfusion_mean) VALUES ('EPX', 95, 60, 2, 1, 150, 1.2)").fetchall()
    df = drift_episodio(con, "EPX").set_index("feature")
    assert bool(df.loc["sat_o2_min", "fora_intervalo"])
    assert not bool(df.loc["sat_o2_mean", "fora_intervalo"])
    assert df.loc["sat_o2_min", "percentil"] == 0


def test_metricas_dw(dw):
    m = metricas_dw(dw)
    assert m["cls_A_knn5"]["acc"] == pytest.approx(0.641, abs=1e-3)
    assert "mae" in m["reg_los_rf"]


def test_matriz_confusao(dw):
    mc = matriz_confusao(dw, "cls_D_rf")
    assert mc.values.sum() == 39
    assert list(mc.index) == list(mc.columns)
