"""Carregamento de um ficheiro na app (origem 'novo'), separado da página para ser testável."""
from __future__ import annotations

import io

from etl.incremental import adicionar_episodio
from etl.run_etl import MODELOS


def carregar_ficheiro(cur, sinais: bytes, patologias: bytes | None, nome: str, modelos=None) -> dict:
    return adicionar_episodio(cur, io.BytesIO(sinais), MODELOS,
                              patologias_csv=io.BytesIO(patologias) if patologias is not None else None,
                              origem="novo", nota=f"carregado na app ({nome})", modelos=modelos)
