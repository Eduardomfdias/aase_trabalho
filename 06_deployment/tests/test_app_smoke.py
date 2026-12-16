"""Smoke tests da app: cada página abre sem exceções (streamlit.testing)."""
import pytest
from streamlit.testing.v1 import AppTest

from conftest import DEPLOY

ENTRADA = str(DEPLOY / "app" / "Inicio.py")
PAGINAS = ["paginas/inicio.py", "paginas/episodios.py", "paginas/ficha.py", "paginas/simulador.py",
           "paginas/model_cards.py", "paginas/monitorizacao.py", "paginas/novo_episodio.py",
           "paginas/crisp_dm.py", "paginas/arquitetura.py"]


@pytest.fixture
def at(app_db):
    return AppTest.from_file(ENTRADA, default_timeout=90)


def test_inicio_abre(at):
    at.run()
    assert not at.exception, at.exception
    assert len(at.metric) >= 5


@pytest.mark.parametrize("pagina", PAGINAS)
def test_paginas_abrem(at, pagina):
    at.run()
    at.switch_page(pagina)
    at.run()
    assert not at.exception, (pagina, at.exception)


@pytest.mark.parametrize("ep", ["EP001", "EP007", "EP043"])
def test_ficha_episodios(at, ep):
    at.session_state["episodio"] = ep
    at.run()
    at.switch_page("paginas/ficha.py")
    at.run()
    assert not at.exception, (ep, at.exception)
    assert any(ep in t.value for t in at.title)


def test_simulador_slider(at):
    at.run()
    at.switch_page("paginas/simulador.py")
    at.run()
    assert at.slider, "o simulador tem de ter sliders"
    s = at.slider[0]
    s.set_value(s.min).run()
    assert not at.exception, at.exception


def test_novo_episodio_demo(at):
    at.run()
    at.switch_page("paginas/novo_episodio.py")
    at.run()
    at.button(key="usar_demo").click().run()
    assert not at.exception, at.exception
    assert at.success, "carregar o EPN01 tem de mostrar sucesso"
    at.button(key="usar_demo").click().run()
    assert any("já existe" in e.value for e in at.error)
    # repor DW limpa o banner anterior do EPN01 e mostra apenas a confirmação de reposição
    at.checkbox(key="confirma_repor").check().run()
    at.button(key="repor").click().run()
    assert not at.exception, at.exception
    assert any("reposto" in s.value for s in at.success)
    assert not any("EPN01" in s.value for s in at.success)


def test_consola_sql(at):
    at.run()
    at.switch_page("paginas/arquitetura.py")
    at.run()
    at.text_area(key="sql").input("SELECT count(*) AS n FROM dim_episodio").run()
    at.button(key="executar_sql").click().run()
    assert not at.exception, at.exception
    assert not at.error
    at.text_area(key="sql").input("DROP TABLE dim_episodio").run()
    at.button(key="executar_sql").click().run()
    assert at.error
