# AASE — Análise de Sinais e Episódios Clínicos Neonatais

Repositório do Projeto da unidade curricular de **Aprendizagem Automática em Sistemas Empresariais** (Mestrado em Engenharia e Gestão de Sistemas de Informação - UMinho), época 2026/27.  
Metodologia: **CRISP-DM** · Dataset: *Neonatal Vital Signs and Clinical Conditions*

---

## Estrutura do Repositório

```
aase_trabalho/
├── 01_Business_Understanding/
│   ├── relatorio1.md                         ← Relatório consolidado da Fase 1 ✅
│   └── checklist_bu.md                       ← Checklist da Fase 1 ✅
├── 02_data_understanding/
│   ├── eda_aase.ipynb                        ← Análise Exploratória dos Dados ✅
│   └── relatorio_du_proposta.md              ← Proposta de texto do Data Understanding
├── 03_data_preparation/
│   ├── data_preparation.ipynb                ← Pipeline determinístico de preparação e limpeza ✅
│   ├── validacao_data_preparation.ipynb      ← Testes de integridade e de fronteira ✅
│   ├── relatorio_dp_proposta.md              ← Proposta de texto do Data Preparation
│   ├── notas_data_preparation.md             ← Regras de negócio, elegibilidade e anti-leakage
│   ├── dataset_final.csv                     ← 47 episódios (agregado global: agrupamento e classificação)
│   ├── dataset_los_24h.csv                   ← 40 episódios (primeiras 24h + duração do internamento)
│   ├── dataset_regressao_24h.csv             ← 40 episódios (primeiras 24h + carga de dessaturação futura)
│   └── train.csv / test.csv, metadata.csv, normalisation_params.csv  ← registo da Iteração 1
├── 04_modeling/
│   ├── 01_clustering_perfis_clinicos.ipynb      ← Agrupamento (k-Means, Ward) ✅
│   ├── 02_regressao_carga_dessaturacao.ipynb    ← Regressão da carga de dessaturação (complementar) ✅
│   ├── 02b_regressao_length_of_stay.ipynb       ← Regressão da duração do internamento (ODM2 principal) ✅
│   ├── 03_classificacao_patologia.ipynb         ← Classificação (formulações A, C e D; MODO_RAPIDO = True para verificar em ≈ 2,5 min) ✅
│   ├── 04_sintese_modeling.ipynb                ← Síntese da Fase 4 (lê modelos/) ✅
│   └── modelos/                                 ← Modelos .joblib + metadados .json
├── 05_evaluation/
│   ├── AASE_Modeling_Evaluation.md           ← Relatório final das Fases 4 e 5 (referência)
│   ├── 05_figuras_evaluation.ipynb           ← Figuras do relatório
│   ├── 06_explicabilidade.ipynb              ← Importância por permutação out-of-fold e SHAP
│   ├── 07_comparacoes_adicionais.ipynb       ← MLP e classificação multi-rótulo (nested CV)
│   ├── shap_por_episodio.csv                 ← Explicações SHAP por episódio (para o BI)
│   └── figuras/
├── 06_deployment/                            ← Projeto 2: ETL → DuckDB + app Streamlit (ver README próprio)
├── tests/
│   └── test_pipeline.py                      ← Testes automáticos (pytest: 33 testes) ✅
├── dados_aase_202627/                        ← Dados originais (apenas leitura)
├── AASE_DU_DP.md                             ← Relatório entregue: BU, DU e DP
├── checklist_projeto.md                      ← Estado das entregas do projeto
├── entregas_finais/
│   └── AASE_Grupo_2_04_05.docx               ← Relatório final (Word) das Fases 4 e 5
├── arquivo/                                  ← Documentos históricos de trabalho (auditorias, rascunhos)
└── README.md
```

---

## Dados e Reconciliação

### Sinais Vitais (`1_sinais_vitais_por_hora-1.csv`)
- **9 857 registos brutos** correspondentes a **47 episódios únicos** após normalização de identificadores (os 58 identificadores iniciais continham variantes gráficas e espaços).
- **9 615 registos válidos (97,5%)** e **242 excluídos (2,5%)**: 149 com valores em falta, 78 fora dos intervalos definidos (SpO₂ ∈ [50, 100], FC ∈ [50, 350], Perfusão ∈ [0, 20], Hora ∈ [0, 23]) e 15 não numéricos.
- **60 grupos de timestamps duplicados** (cópias exatas) consolidados pela mediana, o que equivale a manter um dos registos.

### Patologias (`3_patologias_por_dia-1.csv`)
- **696 registos brutos** (681 únicos na chave `(episodio, data, patologia)`, com 15 duplicados exatos cuja deduplicação não altera nenhuma patologia predominante; ver Errata E7) correspondentes a **39 episódios únicos** após normalização de identificadores.
- Todos os 39 episódios com diagnóstico constam da base de sinais vitais ($39 \cap 47 = 39$).
- Existem **8 episódios** apenas com monitorização de sinais vitais e sem patologia associada.
- **6 patologias predominantes** consolidadas (EP001 classificado como Displasia Broncopulmonar: empate 25–25 com Refluxo Gastroesofágico, resolvido por ordem alfabética; ver a errata E7 em `05_evaluation/AASE_Modeling_Evaluation.md`).

---

## Objetivos e Modelos de Data Mining

Validação: Stratified 5-Fold × 10 (LOO só como verificação e na formulação A). Resultados completos em `05_evaluation/AASE_Modeling_Evaluation.md`.

| Abordagem | Alvo / Tarefa | Dataset | Melhor modelo | Estatuto |
|---|---|---|---|---|
| **Regressão (principal)** | `los_dias`: *proxy* da duração do internamento (monitorização) com as primeiras 24h | `dataset_los_24h.csv` (n=40) | RF + `log1p`: MAE 6,30 vs 6,35 dias da baseline (p = 0,14) | Não aprovado |
| **Regressão (complementar)** | `carga_dessaturacao_futura` após as 24h | `dataset_regressao_24h.csv` (n=40) | Nenhum bate a baseline (MAE 3,80 vs 3,45) | Não aprovado |
| **Classificação** | 6 patologias (A); grupos C (3) e D (2), retrospetiva | `dataset_final.csv` (n=39) | A: kNN Kappa 0,17; C: kNN Kappa 0,26 (nested 0,19; p = 0,040 nominal, n.s. Bonferroni); D: RF Kappa 0,30, AUC 0,64 (p = 0,12) | C aprovado (exploratório); D candidato; A não aprovado |
| **Clustering** | Perfis fisiológicos (descritivos, sem validação clínica de risco) | `dataset_final.csv` (n=47) | k-Means k = 2: silhueta 0,355 (estável 36 / com dessaturações 11) | Aprovado (exploratório) |

---

## Instruções de Execução e Reprodutibilidade

### 1. Pré-requisitos
Ambiente Python 3.10+ com as dependências instaladas:
```bash
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

### 2. Execução da Suíte de Testes Automáticos
Para verificar a integridade dos dados, ausência de leakage e regras de elegibilidade:
```bash
.venv/bin/python -m pytest -v tests/test_pipeline.py   # 33 testes
```

### 3. Execução Automatizada dos Notebooks
Para re-executar os notebooks em sequência e atualizar os datasets e saídas:
```bash
# Data Preparation e Validação
jupyter nbconvert --to notebook --execute --inplace 03_data_preparation/data_preparation.ipynb
jupyter nbconvert --to notebook --execute --inplace 03_data_preparation/validacao_data_preparation.ipynb

# Modelação (antes da síntese, que lê modelos/) e Avaliação
cd 04_modeling
for nb in 01_clustering_perfis_clinicos 02_regressao_carga_dessaturacao 02b_regressao_length_of_stay 03_classificacao_patologia 04_sintese_modeling; do
  ../.venv/bin/python -m jupyter nbconvert --to notebook --execute --inplace $nb.ipynb
done
cd ../05_evaluation
../.venv/bin/python -m jupyter nbconvert --to notebook --execute --inplace 05_figuras_evaluation.ipynb
../.venv/bin/python -m jupyter nbconvert --to notebook --execute --inplace 06_explicabilidade.ipynb
../.venv/bin/python -m jupyter nbconvert --to notebook --execute --inplace 07_comparacoes_adicionais.ipynb
```
