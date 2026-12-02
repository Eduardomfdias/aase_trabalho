# Fase 5 — Tarefa 5.2: Rever o processo (CRISP-DM)

**Projeto:** AASE 2026/27 · **Data:** 2026-11-22

> **Output CRISP-DM:** *Review of process*: resumo do processo, atividades que faltaram e atividades a repetir.
> Para cada fase respondemos às três perguntas do CRISP-DM: **era necessária? Foi bem executada? Como podia ter sido melhor?**

---

## 1. Visão geral do processo seguido (ação 2.1)

```text
BU (set–out) ──► DU (EDA §1–§10) ──► DP (dataset_final, dataset_regressao_24h)
                                           │
                                           ▼
                              Modeling — Iteração 1 (04/11)
                              6 classes · holdout 80/20 · 14–16 features
                              → falha CS-DM2 e CS-DM3
                                           │
                    análise crítica com os materiais das aulas
                                           │
                                           ▼
                 Regresso à DP: agrupamento clínico das patologias (C, D)
                                           │
                                           ▼
                              Modeling — Iteração 2 (22/11)
                    Stratified 5-Fold × 10 / LOO · nested CV · permutação
                    6 / 5 features clínicas · log1p · modelos guardados
                                           │
                                           ▼
                           Evaluation (este documento) ──► Projeto 2 (BI)
```

O regresso da Modeling à Data Preparation é uma iteração prevista pelo CRISP-DM e não um desvio.

---

## 2. Revisão fase a fase (ação 2.2)

| Fase | Era necessária? | Foi bem executada? | Como podia ter sido melhor? |
|---|---|---|---|
| **1 — BU** | Sim | Sim, no essencial: ON, CS-N, CS-DM e riscos definidos; o risco R1 (patologias raras → agregar) e o R2 (amostra pequena → validação cruzada) estavam **corretamente antecipados** | O ON2 diverge do enunciado/Kaggle (*length of stay* → carga de dessaturação): decisão assumida, mas sem avaliar o impacto no ranking. O CS-DM3 foi escrito para 6 classes com F1/BalAcc, pouco informativos em 2 classes; devia incluir Kappa desde o início. O plano dizia LOO, mas não previa testes contra o acaso |
| **2 — DU** | Sim | Sim: EDA completo (§1–§10), qualidade, cobertura cruzada, co-variação | O alerta "3 das 6 patologias têm 1–2 episódios" (Figura 8) não foi levado até à consequência: devia ter acionado logo a contingência R1 do BU. Não se analisou a dependência entre a carga de dessaturação e a duração da monitorização |
| **3 — DP** | Sim | Sim: normalização de IDs, limpeza por limiares clínicos, separação temporal na regressão verificada por asserções, testes automáticos | O EP001 foi corrigido tarde (mapeamento "rge" → empate → DBP). O agrupamento de patologias só foi feito na Fase 4. O alvo de regressão não foi normalizado pela cobertura. As features da classificação cobrem o episódio completo (coerente com o ON3 do BU, mas impede uso prospetivo) |
| **4 — Modeling** | Sim | Iteração 1: **não** (holdout instável, só Accuracy/F1, 14–16 features para ~40 episódios). Iteração 2: **sim** (pipelines por fold, CV repetida, nested CV, permutação, ROC/PR, modelos guardados com metadados, seeds fixas, `requirements.txt`) | O protocolo da Iteração 2 devia ter sido o da Iteração 1. Faltam: estabilidade dos clusters por bootstrap, correção para comparações múltiplas no plano de teste, limiar de decisão com custos |
| **5 — Evaluation** | Sim | Em curso | Sem clínico validador, a avaliação face ao CS-N1 e ao CS-N4 fica incompleta |

### 2.1 Perguntas transversais de garantia de qualidade

| Pergunta | Resposta |
|---|---|
| **Usámos apenas atributos disponíveis no momento da previsão?** | **Regressão: sim**, só a janela das primeiras 24h (asserções anti-leakage). **Classificação e clustering: não**, usam o episódio completo. É coerente com o ON3 do BU (objetivo retrospetivo), mas impede o uso prospetivo (R7) |
| **Os dados foram tratados corretamente?** | Sim: escalonamento, imputação e `log1p` ajustados dentro de cada fold; sem fuga entre treino e teste |
| **Construímos bem os modelos?** | Sim na Iteração 2: pipelines por fold, seeds fixas, versões fixas, modelos e metadados em `modelos/`, 30 testes automáticos a passar |
| **Há otimismo de seleção?** | Sim: dezenas de configurações testadas, features e Kappa escolhidos depois da Iteração 1 (R2, R8, R10). Mitigado com nested CV (Kappa 0,15–0,20) e teste de permutação, mas sem correção de Bonferroni nenhum resultado é significativo (R9) |
| **Houve passos enganadores?** | Sim, corrigidos: o holdout da Iteração 1 (Acc 0,86 em 7 episódios), o Spearman sem empates (0,34 → 0,46), o texto que dizia que o nested CV "confirmava" os hiperparâmetros (R12, R20) |
| **Os resultados são reprodutíveis?** | Sim, com `requirements.txt` e `.venv`; ordem de execução documentada (01–03 antes de 04) |

---

## 3. Atividades em falta e atividades a repetir (ação 2.3)

### 3.1 Em falta

| # | Atividade | Fase | Prioridade |
|---|---|---|---|
| M1 | Validação dos perfis e das regras por um neonatologista | 5 | Alta (CS-N1, CS-N4) |
| M2 | Decisão e execução da submissão Kaggle (D1) | 4/5 | Alta (30% da nota) |
| M3 | Estabilidade dos clusters por bootstrap | 4 | Média |
| M4 | Alvo de regressão normalizado pela cobertura (carga por hora) | 3/4 | Média |
| M5 | Limiar de decisão com custos clínicos dos erros | 4/5 | Média |
| M6 | Classificação com features de uma janela inicial (uso prospetivo) | 3/4 | Baixa (fora do ON3 retrospetivo) |
| M7 | ~~Figuras finais da avaliação (`figuras/`)~~ ✅ 02/12 (`05_figuras_evaluation.ipynb`) | 5 | — |

### 3.2 A repetir

| # | Atividade | Porquê |
|---|---|---|
| A1 | Reportar os critérios CS-DM3 pelos limiares originais **e** pelos revistos (Kappa) | A revisão foi feita depois dos resultados (R2) |
| A2 | Correr os 5 notebooks do zero num ambiente limpo e os testes, imediatamente antes da entrega | Garantir que os números do relatório coincidem com os notebooks |
| A3 | Rever a coerência dos números entre `relatorio_04.md`, `avaliacao_resultados.md`, checklists e `CLAUDE.md` | Já houve números desatualizados (ex.: ρ = 0,34 no plano da Fase 5) |

---

## 4. Reprodutibilidade (ação 2.4)

| Verificação | Estado |
|---|---|
| Notebooks de modelação 01–04 executados em ambiente limpo (`.venv`, `requirements.txt`) | ✅ (22/11) |
| Testes `tests/` (`.venv/bin/python -m pytest -q tests`) | ✅ 30 passam (22/11) |
| Notebooks de DU/DP re-executados do zero | ✅ (02/12): CSV gerados idênticos byte a byte; o `validacao_data_preparation.ipynb` tinha outputs antigos (EP001 = Refluxo) e foi substituído pela versão re-executada |
| Re-verificação dos notebooks de modelação 01–04 | ✅ (02/12): outputs idênticos; nos `modelos/*.json` só muda a data. O `03_…` tinha a §8 (matrizes de confusão) sem output e foi substituído pela versão re-executada |
