import numpy as np
import pytest

from conftest import MODELOS
from etl.modelos import carregar_modelos
from etl.oof import metricas_oof, previsoes_oof, reais_por_episodio
from etl.transform import FEATS_EPISODIO_6, features_24h, features_episodio


@pytest.fixture(scope="module")
def dados(sinais_brutos, patologias_brutas):
    modelos = carregar_modelos(MODELOS)
    fe, f24 = features_episodio(sinais_brutos, patologias_brutas), features_24h(sinais_brutos)
    X = np.array([[r[f] for f in FEATS_EPISODIO_6] for r in fe])
    antes = modelos["cls_D_rf"].estimador.predict(X)
    linhas = previsoes_oof(modelos, fe, f24)
    return modelos, fe, f24, linhas, X, antes


def test_oof_cls_A_deterministico(dados):
    _, fe, f24, linhas, *_ = dados
    met = metricas_oof(linhas, reais_por_episodio(fe, f24))["cls_A_knn5"]
    assert met["acc"] == pytest.approx(0.641, abs=1e-3)
    assert met["bac"] == pytest.approx(0.2073, abs=1e-3)


def test_oof_los_proximo(dados):
    _, fe, f24, linhas, *_ = dados
    met = metricas_oof(linhas, reais_por_episodio(fe, f24))["reg_los_rf"]
    assert met["mae"] == pytest.approx(6.30, abs=1.0)


def test_oof_hurdle_proximo(dados):
    _, fe, f24, linhas, *_ = dados
    met = metricas_oof(linhas, reais_por_episodio(fe, f24))["reg_hurdle_parte1_logreg"]
    assert met["auc"] == pytest.approx(0.643, abs=0.10)


def test_oof_nao_altera_congelado(dados):
    modelos, _, _, _, X, antes = dados
    assert (modelos["cls_D_rf"].estimador.predict(X) == antes).all()


def test_oof_so_com_alvo(dados):
    _, fe, _, linhas, *_ = dados
    sem_pat = {r["episodio"] for r in fe if r["pat_predominante"] is None}
    assert len(sem_pat) == 8
    cls = [l for l in linhas if l["modelo_id"].startswith("cls_")]
    assert cls and not any(l["episodio"] in sem_pat for l in cls)
    assert all(l["tipo"] == "oof" for l in linhas)
    assert {l["modelo_id"] for l in linhas} == {"cls_A_knn5", "cls_C_knn5", "cls_D_rf", "cls_D_arvore",
                                               "reg_los_rf", "reg_hurdle_parte1_logreg", "reg_ridge_log1p"}
