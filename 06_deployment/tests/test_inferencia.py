import pytest

from conftest import MODELOS
from app.lib.inferencia import prever_tudo, regra_aplicavel
from etl.modelos import carregar_modelos
from etl.transform import FEATS_EPISODIO_6


@pytest.fixture(scope="module")
def mods():
    return carregar_modelos(MODELOS)


def test_prever_tudo_centroide(mods):
    cent = mods["clu_kmeans_k2"].meta["centroides"]
    for perfil in ("Perfil estável", "Perfil com dessaturações"):
        x = {f: cent[perfil][f] for f in FEATS_EPISODIO_6}
        assert prever_tudo(mods, x, None)["clu_kmeans_k2"]["valor_previsto"] == perfil


def test_prever_tudo_sem_24h(mods):
    cent = mods["clu_kmeans_k2"].meta["centroides"]["Perfil estável"]
    res = prever_tudo(mods, dict(cent), None)
    assert set(res) == {"clu_kmeans_k2", "cls_A_knn5", "cls_C_knn5", "cls_D_rf", "cls_D_arvore"}


def test_regra_aplicavel(mods):
    regras = mods["cls_D_arvore"].meta["regras"]
    x = {"sat_o2_min": 90.0, "puls_rate_mean": 150.0, "perfusion_mean": 1.0}
    r = regra_aplicavel(regras, x)
    assert r is not None and r["prevista"] == "Respiratória"
    assert regra_aplicavel(regras, {"sat_o2_min": 96.0, "puls_rate_mean": 150.0, "perfusion_mean": 1.0})["prevista"] == "Não respiratória"


def test_formatar_sem_score_nan():
    from app.lib.cartoes import formatar, linhas_contexto
    r = {"valor_previsto": "Perfil estável", "valor_num": float("nan"), "score": float("nan")}
    assert formatar("clu_kmeans_k2", r) == "Perfil estável"
    assert not any("nan" in l for l in linhas_contexto("clu_kmeans_k2", r, None, None, False, "Modelo"))
