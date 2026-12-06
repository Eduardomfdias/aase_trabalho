# Checklist do Projeto — AASE 2026/27

> Metodologia: CRISP-DM · Dataset: Neonatal Vital Signs and Clinical Conditions

---

## PROJETO 1

### Entrega 1 — Business Understanding · ⏰ semana 19/10/2026 (Estado: Concluído ✅)

- [x] Definir objetivos de negócio (ON1: estratificação de risco; ON2: antecipar severidade/dessaturação; ON3: apoio ao diagnóstico)
- [x] Definir objetivos de data mining
  - [x] **Regressão** — estimar carga de dessaturação futura (janela 24h → restante internamento)
  - [x] **Classificação** — prever patologia predominante
  - [x] **Clustering** — agrupar doentes por condição e perfil clínico
- [x] Relatório entregue (`01_Business_Understanding/relatorio1.md`)

---

## Entrega 2 — Data Understanding & Data Preparation · ⏰ semana 09/11/2026 (Estado: Concluído ✅)

### Data Understanding
- [x] §1 Carregamento e descrição dos dados brutos (9 857 registos SV, 696 registos Patologias)
- [x] §2a Valores em falta e formatos não padronizados
- [x] §2b Valores fora de intervalo e filtros de plausibilidade fisiológica
- [x] §3 Estatísticas descritivas (sinais vitais + diagnósticos)
- [x] §4 Análise de distribuições e assimetrias
- [x] §5 Padrões temporais (circadiano, intra-episódio)
- [x] §6 Correlações fisiológicas
- [x] §7 Cobertura cruzada entre datasets (39 episódios na interseção, 8 apenas com SV)
- [x] §8 Co-variação entre sinais vitais e patologias
- [x] §9 Estrutura das entidades e variabilidade intra-episódio
- [x] Relatório Data Understanding escrito (`02_data_understanding/relatorio_du_proposta.md`, consolidado em `AASE_DU_DP.md`)

### Data Preparation
- [x] Reconciliação rigorosa de identificadores (58 brutos → 47 normalizados em SV; 45 brutos → 39 normalizados em Pat)
- [x] Reconciliação clínica de patologias (EP001 = Displasia Broncopulmonar, após remoção do mapeamento "rge" do `MAPA_PAT`)
- [x] Tratamento de valores inválidos (242 registos excluídos: 149 com valores em falta, 78 fora dos intervalos definidos [70 sinais vitais + 8 horas inválidas] e 15 não numéricos)
- [x] Consolidação de 60 grupos de timestamps duplicados pela mediana
- [x] Feature engineering por episódio: médias, desvios-padrão, mínimos, máximos e % dessaturação
- [x] Janela temporal de 24h ancorada no primeiro registo válido (`dataset_regressao_24h.csv`)
- [x] Critérios de elegibilidade estritos aplicados a SpO₂ válida ($\ge 5$ inicial, $\ge 3$ futura → 40 episódios)
- [x] Normalização Z-score calculada exclusivamente no treino (`normalisation_params.csv`)
- [x] Prevenção sistemática de fuga de informação (*anti-leakage*)
- [x] Datasets finais produzidos e auditados: `dataset_final.csv` (47 ep.), `dataset_regressao_24h.csv` (40 ep.) e `dataset_los_24h.csv` (40 ep.)
- [x] Relatório Data Preparation consolidado (`03_data_preparation/relatorio_dp_proposta.md`, consolidado em `AASE_DU_DP.md`)

---

## Entrega 3 — Modeling & Evaluation · ⏰ semana 14/12/2026 (Estado: Modeling ✅ Iteração 2 · Evaluation ✅)

> Notebook consolidado da Fase 4: `04_modeling/04_sintese_modeling.ipynb` (§1 técnicas e pressupostos · §2 plano de teste · §3 parâmetros, modelos e descrição · §4 comparação de métodos por objetivo e avaliação).
> Ambiente: `requirements.txt` (`python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt`).

### Iteração 1 (documentada como primeira iteração CRISP-DM)
- [x] Regressão: Baseline, OLS, Ridge λ=10 — holdout 80/20 + LOO
- [x] Classificação 6 classes: Baseline, kNN k=3, Árvore d=3, Naive Bayes — holdout + LOO (falha CS-DM3)
- [x] Clustering: k-Means k = 2..5, 14 features (silhueta 0,226)

### Iteração 2 (após análise crítica das aulas — `04_modeling/analise_critica_e_notas_modelacao.md`)
- [x] Classificação: agrupamento clínico a priori C (3 classes) e D (binária); Stratified 5-Fold × 10; Kappa, BalAcc, AUC, Recall; teste de permutação
- [x] Classificação: nested CV (§13), curvas ROC / Precision-Recall / ganho (§14), regras da árvore com cobertura, precisão e estabilidade (§15)
- [x] Regressão: `log1p`, 5 preditores clínicos, Poisson/Árvore/RF, NMAE, influência do EP026, parte 1 do hurdle; nested CV de λ (§10)
- [x] Clustering: k = 2..10, cotovelo + silhueta, k-Means vs Ward, 6 features, validação cluster × grupo de patologia (Fisher)
- [x] Modelos guardados em `04_modeling/modelos/` (8 modelos + metadados JSON: 2 aprovados, 3 candidatos/explicação, 3 não aprovados)
- [x] Testes de modelação em `tests/test_pipeline.py` (agrupamento C/D, features sem alvo, modelos guardados)

### Avaliação (Fase 5)
- [x] Critérios técnicos: CS-DM1 conservador ✅ · CS-DM2 ❌ (LOS e carga) · CS-DM3 A ❌ (6 patologias) / C ✅ exploratório (Kappa 0,26 fixo, 0,19 nested CV, p = 0,040 nominal, não significativo após Bonferroni) / D ✅ nominal (p = 0,12, equivalente a `n_registos`)
- [x] Avaliação face aos critérios de negócio CS-N1–CS-N4 (`05_evaluation/avaliacao_resultados.md`), revisão do processo (`revisao_processo.md`), próximos passos (`proximos_passos.md`) e resumo clínico CS-N4 (`resumo_clinico.md`)
- [x] Figuras finais da avaliação (`05_evaluation/figuras/`, geradas por `05_figuras_evaluation.ipynb`)
- [x] Relatório final de Modeling & Evaluation (`05_evaluation/AASE_Modeling_Evaluation.md`; conversão para Word/PDF pendente para submissão)
- [x] Modelos para as perguntas do enunciado: *length of stay* (`02b_regressao_length_of_stay.ipynb`, `reg_los_rf`) e 6 patologias (`03_…` §16b, `cls_A_knn5`)

---

## PROJETO 2

### ⏰ Demo: 11–16 janeiro 2027 · Relatório: 17 janeiro 2027 (Estado: Por Realizar ⏳)

### Sistema BI
- [ ] Arquitetura do sistema definida
- [ ] Modelo multidimensional (Data Warehouse / Data Marts)
- [ ] Componente analítica (integração dos modelos do Projeto 1)
- [ ] Indicadores / KPIs clínicos e de gestão
- [ ] Dashboards analíticos e operacionais
- [ ] Demonstração e relatório final
