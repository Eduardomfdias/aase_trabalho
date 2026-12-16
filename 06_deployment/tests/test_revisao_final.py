"""Testes que reproduzem os problemas da revisão final (um por problema)."""
import io

import pytest

from conftest import DEPLOY, MODELOS, PATOLOGIAS_CSV, SINAIS_CSV
from app.lib.kpis import Filtros, kpis_servico
from app.lib.sql_seguro import consulta_leitura, validar_sql
from etl.extract import ler_sinais
from etl.incremental import ErroEpisodio, adicionar_episodio
from etl.load import abrir, construir_dw

CAB = "episodio,data,hora,sat_o2,puls_rate,perfusion\n"
DEMO = DEPLOY / "dados_demo" / "EPN01.csv"


@pytest.fixture
def con(tmp_path):
    c = abrir(tmp_path / "r.duckdb")
    construir_dw(c, SINAIS_CSV, PATOLOGIAS_CSV, MODELOS)
    return c


def _n(con, sql):
    return con.execute(sql).fetchone()[0]


# 1. consola SQL: comentário com aspas escondia instruções de escrita
BYPASS = "SELECT 1 -- '\n; DROP TABLE dim_modelo; COMMIT; --'"


def test_sql_bypass_comentario_recusado():
    assert validar_sql(BYPASS)


def test_sql_bypass_nao_altera_dw(con):
    with pytest.raises(Exception):
        consulta_leitura(con.cursor(), BYPASS)
    assert _n(con, "SELECT count(*) FROM dim_modelo") == 8


# 2. Início: só episódios do projeto (origem = 'base')
def test_kpis_excluem_demo(con):
    adicionar_episodio(con, DEMO, MODELOS)
    assert kpis_servico(con, Filtros())["n_episodios"] == 47
    assert kpis_servico(con, Filtros(meses=[5]))["n_episodios"] == 0


# 3. Início: KPI do modelo com previsões OOF (não in-sample)
def test_kpi_respiratorio_usa_oof(con):
    esperado = _n(con, """SELECT 100 * avg((valor_previsto = 'Respiratória')::INT) FROM fact_predicao
                          WHERE modelo_key = 'cls_D_rf' AND tipo = 'oof'""")
    assert kpis_servico(con, Filtros())["pct_previsto_respiratorio"] == pytest.approx(esperado)


# 4. uploads de ficheiro ficam com origem 'novo' (o botão da demo com 'demo')
def test_upload_origem_novo(con):
    from app.lib.upload import carregar_ficheiro
    sv = (CAB + "".join(f"EPU1,2024-05-01,{h},95,140,1.2\n" for h in range(3))).encode()
    r = carregar_ficheiro(con, sv, None, "x.csv")
    assert r["episodio"] == "EPU1"
    assert _n(con, "SELECT origem FROM dim_episodio WHERE episodio_key = 'EPU1'") == "novo"


# 5. CSV de patologias mal formado → erro amigável, DW inalterado
def test_patologias_mal_formadas(con):
    antes = _n(con, "SELECT count(*) FROM dim_episodio")
    sv = io.StringIO(CAB + "EPU2,2024-05-01,1,95,140,1.2\n")
    with pytest.raises(ErroEpisodio, match="patologias"):
        adicionar_episodio(con, sv, MODELOS, patologias_csv=io.StringIO("ep,dia,doenca\nEPU2,x,y\n"))
    assert _n(con, "SELECT count(*) FROM dim_episodio") == antes


# 6. CSV português (';' e vírgula decimal)
def test_csv_virgula_decimal():
    r = ler_sinais(io.StringIO("episodio;data;hora;sat_o2;puls_rate;perfusion\nEP9;2024-05-01;8;95,2;142,1;1,21\n"))[0]
    assert (r["sat_o2"], r["puls_rate"], r["perfusion"]) == ("95.2", "142.1", "1.21")


# 7. in_sample só para episódios que estiveram no treino do modelo
def test_in_sample_so_com_alvo(con):
    q = "SELECT in_sample FROM fact_predicao WHERE episodio_key = 'EP007' AND modelo_key = '{}' AND tipo = 'congelado'"
    assert _n(con, q.format("cls_C_knn5")) is False      # EP007 não tem patologia: não entrou no treino
    assert _n(con, q.format("clu_kmeans_k2")) is True    # o k-Means foi treinado com os 47
