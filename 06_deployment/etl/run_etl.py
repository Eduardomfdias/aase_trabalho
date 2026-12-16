"""Ponto de entrada do ETL.

    python -m etl.run_etl                      # carga completa (recria o DW)
    python -m etl.run_etl --episodio X.csv     # carga incremental de um episódio novo
"""
from __future__ import annotations

import argparse
from pathlib import Path

from etl.load import DEPLOY, abrir, construir_dw

RAIZ = DEPLOY.parent
SINAIS = RAIZ / "dados_aase_202627" / "1_sinais_vitais_por_hora-1.csv"
PATOLOGIAS = RAIZ / "dados_aase_202627" / "3_patologias_por_dia-1.csv"
MODELOS = RAIZ / "04_modeling" / "modelos"


def main(argv=None):
    ap = argparse.ArgumentParser(description="ETL do DW AASE (DuckDB)")
    ap.add_argument("--db", type=Path, default=None, help="caminho do ficheiro .duckdb")
    ap.add_argument("--episodio", type=Path, nargs="*", default=[], help="CSV de sinais de episódios novos")
    args = ap.parse_args(argv)
    con = abrir(args.db)
    if not args.episodio:
        r = construir_dw(con, SINAIS, PATOLOGIAS, MODELOS)
        print(f"DW construído: {r['n_episodios']} episódios, {r['n_registos']} registos "
              f"({r['n_validos']} válidos), {len(r['elegiveis_24h'])} elegíveis para as 24h.")
    else:
        from etl.incremental import adicionar_episodio
        for csv_path in args.episodio:
            r = adicionar_episodio(con, csv_path, MODELOS)
            print(f"Episódio {r['episodio']} carregado: {r['n_registos']} registos, "
                  f"elegível 24h = {r['elegivel_24h']}.")
    con.close()


if __name__ == "__main__":
    main()
