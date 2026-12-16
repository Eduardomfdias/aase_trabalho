import io
from datetime import date

from etl.extract import ler_sinais
from etl.transform import norm_ep, norm_pat, parse_data, validar_registos


def test_contagens_brutas(sinais_brutos, patologias_brutas):
    assert len(sinais_brutos) == 9857
    assert len(patologias_brutas) == 696
    assert len({r["episodio"] for r in sinais_brutos}) == 47


def test_validos_invalidos(sinais_brutos):
    validos, invalidos = validar_registos(sinais_brutos)
    assert len(validos) == 9615
    assert len(invalidos) == 242
    assert all(r["motivo"] != "" for r in invalidos)


def test_norm():
    assert norm_ep(" ep 016") == "EP016"
    assert norm_pat("DMH") == "Doença das Membranas Hialinas"
    assert parse_data("2024-31-01") == date(2024, 1, 31)
    assert parse_data("30/01/2024") == date(2024, 1, 30)


def test_separador_ponto_e_virgula():
    f = io.StringIO("episodio;data;hora;sat_o2;puls_rate;perfusion\nep 1;2024-01-30;9;93.5;158;0.9\n")
    assert ler_sinais(f)[0]["episodio"] == "EP1"
