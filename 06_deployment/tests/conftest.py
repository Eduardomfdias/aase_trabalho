"""Fixtures partilhadas dos testes do deployment (06_deployment/)."""
import sys
from pathlib import Path

import pytest

DEPLOY = Path(__file__).resolve().parent.parent  # 06_deployment
RAIZ = DEPLOY.parent
if str(DEPLOY) not in sys.path:
    sys.path.insert(0, str(DEPLOY))

DADOS_BRUTOS = RAIZ / "dados_aase_202627"
SINAIS_CSV = DADOS_BRUTOS / "1_sinais_vitais_por_hora-1.csv"
PATOLOGIAS_CSV = DADOS_BRUTOS / "3_patologias_por_dia-1.csv"
DP = RAIZ / "03_data_preparation"
MODELOS = RAIZ / "04_modeling" / "modelos"


@pytest.fixture(scope="session")
def sinais_brutos():
    from etl.extract import ler_sinais
    return ler_sinais(SINAIS_CSV)


@pytest.fixture(scope="session")
def patologias_brutas():
    from etl.extract import ler_patologias
    return ler_patologias(PATOLOGIAS_CSV)


@pytest.fixture(scope="session")
def dw(tmp_path_factory):
    """DW completo construído numa pasta temporária (partilhado pelos testes)."""
    from etl.load import abrir, construir_dw
    con = abrir(tmp_path_factory.mktemp("dw") / "aase.duckdb")
    construir_dw(con, SINAIS_CSV, PATOLOGIAS_CSV, MODELOS)
    return con


@pytest.fixture(scope="session")
def app_db(tmp_path_factory):
    """BD própria para os smoke tests da app (que podem acrescentar episódios)."""
    import os
    from etl.load import abrir, construir_dw
    caminho = tmp_path_factory.mktemp("app") / "aase.duckdb"
    con = abrir(caminho)
    construir_dw(con, SINAIS_CSV, PATOLOGIAS_CSV, MODELOS)
    con.close()
    os.environ["AASE_DB"] = str(caminho)
    return caminho
