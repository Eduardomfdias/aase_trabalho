import pytest

from app.lib.kpis import Filtros, kpis_servico


def test_kpis_totais(dw):
    k = kpis_servico(dw, Filtros())
    assert k["n_episodios"] == 47
    assert k["pct_horas_dessaturacao"] == pytest.approx(119 / 9615 * 100, abs=0.01)
    assert k["pct_perfil_dessaturacoes"] == pytest.approx(11 / 47 * 100, abs=0.01)
    assert k["pct_registos_validos"] == pytest.approx(9615 / 9857 * 100, abs=0.01)
    assert k["los_mediana_dias"] > 0
    assert 0 <= k["pct_previsto_respiratorio"] <= 100


def test_kpis_vazio(dw):
    k = kpis_servico(dw, Filtros(meses=[12]))
    assert k["n_episodios"] == 0
    assert all(v is None for c, v in k.items() if c != "n_episodios")


def test_kpis_filtro_perfil(dw):
    k = kpis_servico(dw, Filtros(perfis=["Perfil com dessaturações"]))
    assert k["n_episodios"] == 11
    assert k["pct_perfil_dessaturacoes"] == pytest.approx(100)
