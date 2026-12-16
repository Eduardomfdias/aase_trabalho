import csv

from conftest import DP
from etl.transform import features_24h, features_episodio, motivo_inelegivel_24h

TOL = 1e-3


def _ler(nome):
    with open(DP / nome, newline="", encoding="utf-8") as f:
        return {r["episodio"]: r for r in csv.DictReader(f)}


def _compara(ref: dict, calc: dict, ignorar=()):
    for col, v in ref.items():
        if col in ("episodio", *ignorar):
            continue
        assert col in calc, f"coluna em falta: {col}"
        assert abs(float(v) - float(calc[col])) <= TOL, (ref["episodio"], col, v, calc[col])


def test_paridade_dataset_final(sinais_brutos, patologias_brutas):
    ref = _ler("dataset_final.csv")
    calc = {r["episodio"]: r for r in features_episodio(sinais_brutos, patologias_brutas)}
    assert set(calc) == set(ref)
    for ep, r in ref.items():
        _compara(r, calc[ep], ignorar=("pat_predominante", "pat_label"))
        assert (r["pat_predominante"] or None) == calc[ep]["pat_predominante"]


def test_paridade_los_24h(sinais_brutos):
    ref = _ler("dataset_los_24h.csv")
    calc = {r["episodio"]: r for r in features_24h(sinais_brutos)}
    assert set(calc) == set(ref)
    assert len(calc) == 40
    for ep, r in ref.items():
        _compara(r, calc[ep])


def test_paridade_regressao_24h(sinais_brutos):
    ref = _ler("dataset_regressao_24h.csv")
    calc = {r["episodio"]: r for r in features_24h(sinais_brutos)}
    for ep, r in ref.items():
        assert abs(float(r["carga_dessaturacao_futura"]) - calc[ep]["carga_dessaturacao_futura"]) <= TOL


def test_inelegivel_motivo():
    sv = [{"episodio": "EPX", "data": "2024-05-01", "hora": str(h), "sat_o2": "95",
           "puls_rate": "140", "perfusion": "1.2"} for h in range(4)]
    assert motivo_inelegivel_24h(sv)
    assert features_24h(sv) == []
