import csv
from collections import Counter

import pytest

from conftest import DP, MODELOS
from etl.modelos import agrupar, carregar_modelos
from etl.score import pontuar, prever_um
from etl.transform import features_24h, features_episodio


@pytest.fixture(scope="module")
def modelos():
    return carregar_modelos(MODELOS)


@pytest.fixture(scope="module")
def feats(sinais_brutos, patologias_brutas):
    return features_episodio(sinais_brutos, patologias_brutas), features_24h(sinais_brutos)


def _csv(nome):
    with open(DP / nome, newline="", encoding="utf-8") as f:
        return {r["episodio"]: r for r in csv.DictReader(f)}


def test_carrega_8_modelos(modelos):
    assert len(modelos) == 8
    assert isinstance(modelos["reg_los_rf"].features, list)
    assert len(modelos["reg_los_rf"].features) == 16
    assert modelos["reg_los_rf"].grao == "24h"
    assert modelos["clu_kmeans_k2"].aprovado and not modelos["cls_A_knn5"].aprovado
    assert all(m.aviso for m in modelos.values())


def test_paridade_previsoes(modelos, feats):
    linhas = pontuar(modelos, *feats)
    por_chave = {(l["episodio"], l["modelo_id"]): l for l in linhas}
    ref_ep, ref_24 = _csv("dataset_final.csv"), _csv("dataset_los_24h.csv")
    reg24 = _csv("dataset_regressao_24h.csv")
    for mid, m in modelos.items():
        ref = ref_24 if m.grao == "24h" else ref_ep
        for ep, r in ref.items():
            if m.grao == "24h":
                r = {**r, **{k: v for k, v in reg24[ep].items() if k not in r}}
            esperado = prever_um(m, r)
            obtido = por_chave[(ep, mid)]
            assert obtido["valor_previsto"] == esperado["valor_previsto"], (mid, ep)
            if esperado["valor_num"] is not None:
                assert abs(obtido["valor_num"] - esperado["valor_num"]) <= 1e-6


def test_kmeans_perfis(modelos, feats):
    linhas = [l for l in pontuar(modelos, *feats) if l["modelo_id"] == "clu_kmeans_k2"]
    c = Counter(l["valor_previsto"] for l in linhas)
    assert c == {"Perfil estável": 36, "Perfil com dessaturações": 11}


def test_agrupar():
    assert agrupar("Icterícia Neonatal", "C") == "Icterícia"
    assert agrupar("Anemia", "D") == "Não respiratória"
    assert agrupar("Doença das Membranas Hialinas", "D") == "Respiratória"
    assert agrupar(None, "C") is None
    assert agrupar("Anemia", "A") == "Anemia"
