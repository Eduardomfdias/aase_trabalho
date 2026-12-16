"""Validação da consola SQL (só leitura).

1. O parser do DuckDB decide quantas instruções há e de que tipo: só uma, e só SELECT
   (inclui WITH, DESCRIBE, SHOW, SUMMARIZE). Comentários e literais não enganam o parser.
2. Palavras e funções proibidas (escrita, leitura de ficheiros) são procuradas no texto sem
   literais nem comentários, removidos numa só passagem da esquerda para a direita.
3. `consulta_leitura` executa só a instrução extraída, numa transação sempre revertida.
"""
from __future__ import annotations

import re

import duckdb
import pandas as pd

PROIBIDAS = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|ATTACH|DETACH|COPY|EXPORT|IMPORT|INSTALL|LOAD|PRAGMA|SET|"
    r"RESET|CALL|TRUNCATE|VACUUM|CHECKPOINT|BEGIN|COMMIT|ROLLBACK|USE|GLOB|READ_\w+|WRITE_\w+|"
    r"SNIFF_CSV|PARQUET_\w+|GETENV)\b", re.IGNORECASE)
# literais, identificadores entre aspas, comentários de linha e de bloco — numa só passagem
_TOKENS = re.compile(r"'(?:[^']|'')*'|\"(?:[^\"]|\"\")*\"|--[^\n]*|/\*.*?\*/", re.S)


def _sem_literais(sql: str) -> str:
    return _TOKENS.sub(lambda m: "''" if m.group(0)[0] in "'\"" else " ", sql)


def _instrucoes(sql: str):
    return duckdb.extract_statements(sql)


def validar_sql(sql: str) -> str | None:
    """Mensagem de erro (PT) se a consulta for recusada; None se for aceite."""
    if not (sql or "").strip():
        return "Escreva uma consulta SELECT."
    try:
        instr = _instrucoes(sql)
    except duckdb.Error as e:
        return f"Erro de sintaxe: {str(e).splitlines()[0]}"
    if len(instr) != 1:
        return "Só é permitida uma instrução de cada vez."
    if instr[0].type != duckdb.StatementType.SELECT:
        return "Só são permitidas consultas de leitura (SELECT, WITH, DESCRIBE, SHOW, SUMMARIZE)."
    m = PROIBIDAS.search(_sem_literais(sql))
    if m:
        return f"A palavra «{m.group(0)}» não é permitida na consola (só leitura do DW)."
    return None


def consulta_leitura(cur, sql: str, limite: int = 1000) -> pd.DataFrame:
    """Executa a única instrução SELECT numa transação revertida (no máximo `limite` linhas)."""
    erro = validar_sql(sql)
    if erro:
        raise ValueError(erro)
    instr = _instrucoes(sql)[0]
    cur.execute("BEGIN TRANSACTION").fetchall()
    try:
        df = cur.execute(instr.query).df()
    finally:
        cur.execute("ROLLBACK").fetchall()
    return df.head(limite)
