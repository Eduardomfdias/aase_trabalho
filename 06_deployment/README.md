# 06_deployment — Sistema de BI AASE (Projeto 2)

Fase 6 (Deployment) do CRISP-DM: um sistema de BI em Python que integra os dados e os modelos do Projeto 1.

```text
CSV brutos ─► ETL (etl/) ─► DuckDB em estrela (dw/aase.duckdb) ─► app Streamlit (app/)
                  ▲
   04_modeling/modelos/*.joblib + *.json (modelos congelados da Fase 4)
```

Documentos: [`design_deployment.md`](design_deployment.md) (desenho e decisões) e
[`plano_implementacao.md`](plano_implementacao.md) (plano por tarefas).

## Instalação

Na raiz do repositório (Python 3.12):

```bash
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

## Como correr

Todos os comandos correm a partir de `06_deployment/`:

```bash
cd 06_deployment
../.venv/bin/python -m etl.run_etl                              # ETL completo (recria o DW, ~3 s)
../.venv/bin/python -m etl.run_etl --episodio dados_demo/EPN01.csv   # ETL incremental (1 episódio)
../.venv/bin/streamlit run app/Inicio.py                       # app (constrói o DW se não existir)
../.venv/bin/python -m pytest -q tests                         # testes (~25 s)
```

O ficheiro `dw/aase.duckdb` é gerado e não é versionado (`.gitignore`). O caminho pode ser alterado com a
variável de ambiente `AASE_DB`.

## Estrutura

| Pasta / ficheiro | Conteúdo |
|---|---|
| `etl/extract.py` | Leitura dos CSV (aceita `,` ou `;`, normaliza os IDs) |
| `etl/transform.py` | Regras de limpeza e features, portadas da Data Preparation (paridade testada) |
| `etl/modelos.py` | Registo dos 8 modelos congelados, avisos e estado de aprovação |
| `etl/score.py`, `etl/oof.py` | Previsões do modelo guardado e de validação cruzada (OOF) |
| `etl/schema.sql`, `etl/load.py` | Esquema em estrela e carga |
| `etl/incremental.py` | Carga de um episódio novo (transação, validação do ficheiro) |
| `dados_demo/` | Episódio de demonstração `EPN01` (réplica do EP001 com ruído) e o seu gerador |
| `app/` | App Streamlit (9 páginas em `app/paginas/`, componentes em `app/lib/`) |
| `tests/` | Paridade de features e previsões, DW, ETL incremental, KPIs, SQL seguro, smoke tests das páginas |

## Guião da demonstração (≈ 8 min)

1. **Início** — KPIs do serviço e filtros (ex.: filtrar «Perfil com dessaturações»). Só dados reais e modelos aprovados.
2. **Episódios** — lista com os valores reais ao lado das previsões OOF; abrir o **EP026** (o mais instável).
3. **Ficha do episódio** — sinais vitais com as dessaturações, cartões dos modelos (guardado *em treino* vs. OOF vs. real),
   regra da árvore e explicação SHAP.
4. **Simulador** — partir do **EP030** (perfil estável, SpO₂ mínima 95,3%), baixar a SpO₂ mínima abaixo de 94%
   para ver a regra da árvore mudar para *Respiratória*, e baixar ainda mais (~85%) para ver o perfil mudar.
5. **Novo episódio** — «Usar episódio de demonstração (EPN01)»: o ETL incremental corre e o episódio é pontuado ao vivo;
   abrir a ficha.
6. **Monitorização** — o EPN01 tem a SpO₂ média fora do intervalo do treino: exemplo de drift e de extrapolação.
   Fechar com os **Model cards** e a **Arquitetura** (esquema em estrela e consola SQL).

Para repetir a demo: **Novo episódio → Repor o Data Warehouse**, ou `python -m etl.run_etl`.

## Avisos

As previsões são de uso académico e **não são diagnóstico**. Os modelos de duração do internamento e das 6 patologias
estão marcados como experimentais (não superam as referências sem modelo). Ver os model cards na app.
