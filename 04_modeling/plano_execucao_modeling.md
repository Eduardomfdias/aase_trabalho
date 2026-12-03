# Plano de Execução — Fase 4: Modeling (CRISP-DM)

**Projeto:** AASE 2026/27 · **Entrega:** semana de 14/12/2026 (P1 — Modeling & Evaluation)
**Data do plano:** 2026-11-22 · **Executado:** 2026-11-22 (todos os itens ✅; D1 resolvida a 03/12/2026)
**Fontes:**

- `crisp-dm.pdf` (CRISP-DM 1.0, §4 Reference Model e User Guide)
- `enunciado.md`
- `AASE_DU_DP.md` (§2.3, §2.4)
- `Aulas/` (ver [`analise_critica_e_notas_modelacao.md`](analise_critica_e_notas_modelacao.md))

**Plano seguinte:** [`../05_evaluation/plano_execucao_evaluation.md`](../05_evaluation/plano_execucao_evaluation.md)

> **Objetivo deste plano:** garantir que cada tarefa e cada output exigidos pelo CRISP-DM para a Fase 4 estão produzidos e documentados, para nada faltar no relatório final.
>
> **Legenda:** ✅ feito · 🟡 parcial · ❌ em falta

---

## 0. Decisões em aberto (bloqueiam partes do plano)

| ID | Decisão | Porque importa | Recomendação |
|---|---|---|---|
| **D1** | **Alinhamento com o enunciado.** O enunciado define os objetivos como *regression: predict length of stay* e *classification: predict pathology*, e **30% da nota é "Results / model performance", avaliada por ranking dos melhores modelos entre grupos**. | O nosso alvo de regressão (carga de dessaturação) **não é o do enunciado**, por isso não seria comparável com os outros grupos. | ✅ **Resolvida a 03/12/2026:** *length of stay* modelado como ODM2 principal (`02b_regressao_length_of_stay.ipynb`) e 6 patologias (formulação A) como resposta direta ao ODM3; a carga de dessaturação e os grupos C/D ficam como análises complementares. |
| D2 | Formulação final da classificação: C (3 classes), D (binária) ou ambas | Define qual é o "modelo aprovado" | Ambas: a C como resultado robusto (p = 0,04), a D pela leitura clínica e pela AUC |
| D3 | Regressão: manter apenas a magnitude, ou incluir o modelo em duas partes (parte 1: ocorrência) | O CS-DM2 não é atingido; a parte 1 tem sinal modesto | Manter a magnitude como objetivo oficial; a parte 1 entra como resultado complementar (*finding*) |
| D4 | Revisão dos critérios CS-DM3 (acrescentar Kappa) | Com 2 classes, o F1-macro de um classificador ao acaso ≈ 0,49 | Acrescentar Kappa > 0,20 / > 0,40 e justificar no relatório como revisão da Iteração 2 |

---

## 1. Tarefa 4.1 — Selecionar técnica de modelação

**Outputs CRISP-DM:** *Modeling technique* · *Modeling assumptions*

| # | Ação | Estado | Onde fica |
|---|---|---|---|
| 1.1 | Documentar as técnicas escolhidas para cada ODM e porquê (universo de técnicas → adequadas ao problema → restrições: n pequeno, interpretabilidade clínica) | ✅ | `04_sintese_modeling.ipynb` §1.1 |
| 1.2 | **Tabela de pressupostos de cada técnica vs os dados**, e confirmar que se verificam: kNN (escala → Z-score), Naive Bayes (independência condicional, normalidade), Ridge/OLS (linearidade, resíduos), Poisson (alvo de contagem ≥ 0), k-Means (clusters esféricos, escala), Árvore/RF (nenhum forte) | ✅ verificada com código | `04_sintese_modeling.ipynb` §1.2 |
| 1.3 | Comparar os pressupostos com o Data Description Report (§3.2 do relatório): alvo zero-inflated, classes desbalanceadas, colinearidade entre features | ✅ | `04_sintese_modeling.ipynb` §1.2 (célula de verificação) |
| 1.4 | Justificar o que **não** se usou: MLP (n = 39, as demos usam-no mas não é adequado), SMOTE (cria casos sintéticos clínicos com n mínimo), PCA como input (perde interpretabilidade) | ✅ | `04_sintese_modeling.ipynb` §1.3 |

---

## 2. Tarefa 4.2 — Gerar plano de teste (*test design*)

**Output CRISP-DM:** *Test design* (como dividir os dados em treino, teste e validação; número de folds e iterações)

| # | Ação | Estado | Onde fica |
|---|---|---|---|
| 2.1 | Classificação: **Stratified 5-Fold × 10 repetições** (seeds 0–9). LOO só para a formulação com 6 classes | ✅ Iteração 2 | `03_classificacao_patologia.ipynb` §10 |
| 2.2 | Regressão: **LOO** (n = 40), com o R² calculado sobre as previsões out-of-fold agregadas | ✅ | `02_regressao_carga_dessaturacao.ipynb` §4b, §7 |
| 2.3 | Clustering: avaliação interna (silhueta, Davies-Bouldin, cotovelo) + validação externa (cluster × grupo de patologia, Fisher) | ✅ | `01_clustering_perfis_clinicos.ipynb` §4–§5 |
| 2.4 | Justificar o abandono do holdout 80/20 como avaliação principal (variância: MAE do baseline 0,57 vs 3,45) | ✅ (500 holdouts: MAE P5–P95 = 0,03–12,5 vs LOO 3,45) | `04_sintese_modeling.ipynb` §2.1 |
| 2.5 | **Teste de permutação** como teste de significância contra o acaso | ✅ (classificação) | Notebook §11 |
| 2.6 | **Ajuste de hiperparâmetros sem otimismo:** hoje os hiperparâmetros (k, max_depth, λ, C) são fixos. Para os ajustar, usar **validação cruzada aninhada** (*nested CV*), com o ciclo interno a escolher e o externo a avaliar | ✅ **o Kappa desce** (D-RF 0,30 → 0,15; C-kNN 0,26 → 0,19); na regressão λ → 100–1000, sem bater a mediana | `03_…` §13, `02_…` §10 |
| 2.7 | Preparar os dados de teste: escalonamento, imputação e `log1p` **dentro de cada fold** (pipelines) | ✅ | Notebooks |

---

## 3. Tarefa 4.3 — Construir modelo

**Outputs CRISP-DM:** *Parameter settings* (valor e justificação) · *Models* · *Model description*

| # | Ação | Estado | Onde fica |
|---|---|---|---|
| 3.1 | **Tabela de parâmetros com justificação** para cada modelo (ex.: `max_depth=3` para limitar o overfitting com n = 39; `class_weight="balanced"` pelo desbalanceamento; λ = 10; k = 5; `n_init=20`; `random_state`) | ✅ | `04_sintese_modeling.ipynb` §3.1 |
| 3.2 | Modelos construídos e executados: clustering, regressão e classificação, nas Iterações 1 e 2 | ✅ | 3 notebooks |
| 3.3 | **Guardar os modelos aprovados** (ficheiro `.joblib` ou parâmetros), para serem reutilizados no Projeto 2 (BI) | ✅ 6 modelos + JSON | `04_modeling/modelos/` |
| 3.4 | Descrição dos modelos baseados em regras: **regras da árvore** (opção D), com cobertura e precisão por regra | ✅ + estabilidade (`sat_o2_min` na raiz em 74% dos folds) | `03_…` §15, `04_sintese_modeling.ipynb` §3.3 |
| 3.5 | Descrição dos modelos opacos: importância das variáveis (RF), perfis dos clusters (média ± DP) | ✅ | Notebooks |
| 3.6 | Conclusões sobre padrões nos dados: SpO₂ mínima e variabilidade discriminam; EP026 domina o alvo; dependência do alvo à cobertura (ρ = 0,46, p = 0,003; o 0,34 da 1.ª versão estava errado — empates) | ✅ | `04_sintese_modeling.ipynb` §3.3 |

---

## 4. Tarefa 4.4 — Avaliar modelo (*assess model*)

**Outputs CRISP-DM:** *Model assessment* (qualidades e **comparação de métodos dentro de cada ODM**) · *Revised parameter settings* (iterações documentadas)

| # | Ação | Estado | Onde fica |
|---|---|---|---|
| 4.1 | Avaliar contra os critérios técnicos CS-DM1/2/3 | ✅ | `analise_critica_e_notas_modelacao.md` §7; `relatorio_04.md` §5.2 |
| 4.2 | **Comparação explícita de métodos** dentro de cada ODM e formulação (tabela ordenada pela métrica principal: Kappa, MAE ou silhueta; sem comparar entre ODM nem entre formulações) | ✅ | `04_sintese_modeling.ipynb` §4.1 |
| 4.3 | Seleção dos melhores modelos e justificação | ✅ | `04_sintese_modeling.ipynb` §4.2 |
| 4.4 | Interpretar os resultados em termos de negócio, na medida do possível nesta fase | ✅ | `04_sintese_modeling.ipynb` §4.3 |
| 4.5 | Plausibilidade clínica: as regras da árvore e os perfis dos clusters fazem sentido? SpO₂ baixa → respiratória ✔ | ✅ | `04_sintese_modeling.ipynb` §4.3 |
| 4.6 | **Comentários de um especialista do domínio:** não há clínico disponível, por isso declará-lo como limitação e propor validação no Projeto 2 | ✅ declarada como limitação | `04_sintese_modeling.ipynb` §4.3 |
| 4.7 | **Revised parameter settings:** documentar a passagem da Iteração 1 para a Iteração 2 (o que mudou e porquê) | ✅ | `analise_critica_e_notas_modelacao.md` §1 e §4; `relatorio_04.md` §5.3 |
| 4.8 | Curva ROC e matriz de confusão do modelo binário; *lift/gain* (sugestão "Good idea!" do CRISP-DM) | ✅ ROC + Precision-Recall + ganho cumulativo | `03_…` §14; ROC do hurdle em `02_…` §11 |
| 4.9 | Analisar o potencial de deployment de cada modelo (prepara a Fase 5 e o Projeto 2) | ✅ | `04_sintese_modeling.ipynb` §4.5 |

---

## 5. Itens transversais da Fase 4

| # | Ação | Estado |
|---|---|---|
| 5.1 | `requirements.txt` com `scikit-learn`, `scipy`, `numpy`, `matplotlib`. O `python3` do sistema não tem `sklearn` e os notebooks não correm sem ele | ✅ `requirements.txt` + `.venv` |
| 5.2 | Atualizar `tests/test_pipeline.py` com testes da modelação (ex.: sem colunas de alvo nas features; agrupamento C/D com as contagens corretas) | ✅ 13 testes novos (30 no total, todos passam) |
| 5.3 | Atualizar `checklist_projeto.md` e `crisp_dm_checklist.md`: estão desatualizados (marcam a Fase 5 como concluída e ainda referem EP001 = Refluxo) | ✅ |
| 5.4 | Atualizar o `CLAUDE.md` (o estado das entregas ainda mostra DU/DP por fazer) | ✅ |
| 5.5 | Figuras finais para o relatório | ✅ ficam nos `.ipynb` (decisão: sem export para `figuras/`) |

---

## 6. Calendário

| Período | Trabalho |
|---|---|
| 23/11 – 25/11 | **D1 alinhamento com o enunciado**; 2.6 nested CV; 3.3 guardar modelos; 4.8 curva ROC; 5.1 `requirements.txt` |
| 26/11 – 29/11 | Escrever o relatório §5.1–§5.4 (tabelas de pressupostos, parâmetros e ranking); 3.4 regras com cobertura; 5.2 testes |
| → | Passar à Fase 5 ([plano](../05_evaluation/plano_execucao_evaluation.md)) |

---

## 7. Estrutura proposta para o relatório — §5 Modeling

```text
5. Modeling
 5.1 Selecionar técnicas de modelação   → técnicas por ODM + tabela de pressupostos + exclusões justificadas
 5.2 Gerar plano de teste               → Stratified 5-Fold×10, LOO, permutação, nested CV; porque não holdout
 5.3 Construir modelos                  → tabela de parâmetros; descrição dos modelos; regras; importâncias; perfis
 5.4 Avaliar modelos                    → comparação de métodos por ODM; Iteração 1 → 2 (revised parameter settings); plausibilidade
```
