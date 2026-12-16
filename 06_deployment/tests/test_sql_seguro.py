import pytest

from app.lib.sql_seguro import validar_sql


@pytest.mark.parametrize("sql", [
    "SELECT * FROM dim_episodio",
    "with a as (select 1) select * from a",
    "DESCRIBE fact_predicao",
    "SELECT * FROM dim_episodio;",
    "SELECT 'drop' AS palavra",
])
def test_sql_aceita(sql):
    assert validar_sql(sql) is None


@pytest.mark.parametrize("sql", [
    "DROP TABLE dim_episodio",
    "select 1; delete from dim_episodio",
    "DELETE FROM fact_predicao",
    "ATTACH 'x.db'",
    "COPY dim_episodio TO 'x.csv'",
    "SELECT * FROM read_csv('/etc/passwd')",
    "",
    "   ",
])
def test_sql_recusa(sql):
    assert validar_sql(sql)
