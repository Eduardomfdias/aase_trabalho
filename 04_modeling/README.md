# 04_modeling — Fase 4 do CRISP-DM (Modeling)

## Notebooks (pela ordem de execução)

| # | Notebook | O que faz | Objetivo |
|---|---|---|---|
| 01 | `01_clustering_perfis_clinicos.ipynb` | Agrupa os 47 episódios em perfis fisiológicos (k-Means/Ward) | ODM1 → ON1 |
| 02 | `02_regressao_carga_dessaturacao.ipynb` | Prevê a carga de dessaturação depois das 24h (40 episódios) | ODM2 → ON2 |
| 03 | `03_classificacao_patologia.ipynb` | Prevê o grupo de patologia a partir dos sinais vitais (39 episódios) | ODM3 → ON3 |
| 04 | **`04_sintese_modeling.ipynb`** | **Síntese para o relatório:** técnicas, pressupostos, plano de teste, parâmetros, comparação de métodos por objetivo e deployment | Todos |

- Os notebooks 01–03 têm cada um uma **Iteração 1** (a primeira tentativa) e uma **Iteração 2** (as correções depois da análise das aulas).
- Cada notebook abre com um quadro **📍 "O que é este notebook"** que indica que secção corresponde a quê.
- O 04 lê os modelos de `modelos/`, por isso tem de correr **depois** dos 01–03.

## Outros ficheiros

| Ficheiro | Conteúdo |
|---|---|
| `modelos/` | Modelos aprovados (`.joblib`) + metadados (`.json`: features, classes, métricas). Gerados pelos notebooks 01–03 e usados no Projeto 2 (BI) |
| **`relatorio_04.md`** | **Relatório da Fase 4 para entregar**: técnicas, plano de teste, modelos, comparação de métodos por objetivo, avaliação e **todas as ressalvas** (R1–R20) |
| `analise_critica_e_notas_modelacao.md` | Diário técnico: recomendações das aulas vs o que fizemos, resultados das Iterações 1 e 2, nested CV, erros encontrados e corrigidos |
| `plano_execucao_modeling.md` | Plano da Fase 4: tarefas CRISP-DM e estado de cada uma |
| `predicoes_teste.csv`, `grafico_alvo_vs_cobertura.png` | Saídas da Iteração 1 do notebook 02 |

## Como executar

```bash
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt   # na raiz do repositório
cd 04_modeling
for nb in 01_*.ipynb 02_*.ipynb 03_*.ipynb 04_*.ipynb; do
  ../.venv/bin/python -m jupyter nbconvert --to notebook --execute --inplace "$nb"
done
```
