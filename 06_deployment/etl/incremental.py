"""ETL incremental: acrescenta um episódio novo ao DW (upload na app ou CLI).

O episódio passa pelas mesmas regras de limpeza e features e é pontuado com os
modelos congelados (sem OOF: não tem valor real). Tudo numa transação.
"""
from __future__ import annotations

import json
from pathlib import Path

from etl.extract import COLUNAS_PATOLOGIAS, COLUNAS_SINAIS, ler_patologias, ler_sinais
from etl.load import _fechar_execucao, _nova_execucao, executar, inserir_episodios
from etl.modelos import carregar_modelos
from etl.transform import validar_registos


class ErroEpisodio(Exception):
    """Erro de validação do episódio novo, com mensagem em português para a app."""

    def __init__(self, mensagem_pt: str):
        super().__init__(mensagem_pt)
        self.mensagem_pt = mensagem_pt


def _nota_demo(origem) -> str | None:
    """Se for um CSV gerado por dados_demo/gerar_demo.py, lê a origem do ficheiro .json ao lado."""
    if isinstance(origem, (str, Path)):
        meta = Path(origem).with_suffix(".json")
        if meta.exists():
            return f"réplica de {json.loads(meta.read_text(encoding='utf-8'))['origem']}"
    return None


def adicionar_episodio(con, sinais_csv, modelos_dir, patologias_csv=None, origem: str = "demo",
                       nota: str | None = None, modelos: dict | None = None) -> dict:
    try:
        sv = ler_sinais(sinais_csv)
    except Exception as e:  # ficheiro ilegível
        raise ErroEpisodio(f"Não foi possível ler o ficheiro de sinais vitais: {e}") from e
    if not sv:
        raise ErroEpisodio("O ficheiro de sinais vitais está vazio.")
    faltam = [c for c in COLUNAS_SINAIS if c not in sv[0]]
    if faltam:
        raise ErroEpisodio("O ficheiro de sinais vitais não tem as colunas: " + ", ".join(faltam)
                           + ". Formato esperado: " + ",".join(COLUNAS_SINAIS) + ".")
    eps = {r["episodio"] for r in sv}
    if len(eps) != 1 or "" in eps:
        raise ErroEpisodio(f"O ficheiro tem de conter um só episódio (encontrados: {len(eps)}).")
    ep = eps.pop()
    if executar(con, "SELECT count(*) FROM dim_episodio WHERE episodio_key = ?", [ep])[0][0]:
        raise ErroEpisodio(f"O episódio {ep} já existe no DW. Use outro código ou reponha o DW.")
    validos, _ = validar_registos(sv)
    if not validos:
        raise ErroEpisodio(f"O episódio {ep} não tem nenhum registo válido (limiares clínicos).")

    pat = []
    if patologias_csv is not None:
        try:
            todas = ler_patologias(patologias_csv)
        except Exception as e:
            raise ErroEpisodio(f"Não foi possível ler o ficheiro de patologias: {e}") from e
        if todas and [c for c in COLUNAS_PATOLOGIAS if c not in todas[0]]:
            raise ErroEpisodio("O ficheiro de patologias tem de ter as colunas: "
                               + ",".join(COLUNAS_PATOLOGIAS) + ".")
        pat = [r for r in todas if r["episodio"] == ep]

    modelos = modelos or carregar_modelos(Path(modelos_dir))
    nota = nota or _nota_demo(sinais_csv)
    executar(con, "BEGIN TRANSACTION")
    try:
        eid = _nova_execucao(con, "incremental", f"Episódio {ep} ({origem})")
        r = inserir_episodios(con, sv, pat, modelos, origem=origem, execucao_id=eid,
                              com_oof=False, nota=nota)
        _fechar_execucao(con, eid, 1, len(sv))
        executar(con, "COMMIT")
    except Exception:
        executar(con, "ROLLBACK")
        raise
    elegivel = ep in r["elegiveis_24h"]
    motivo = None if elegivel else executar(
        con, "SELECT motivo_inelegivel_24h FROM dim_episodio WHERE episodio_key = ?", [ep])[0][0]
    return {"episodio": ep, "n_registos": len(sv), "n_validos": len(validos),
            "elegivel_24h": elegivel, "motivo": motivo}
