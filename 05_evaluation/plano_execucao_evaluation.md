# Plano de Execução — Fase 5: Evaluation (CRISP-DM)

**Projeto:** AASE 2026/27 · **Entrega:** semana de 14/12/2026 (P1 — Modeling & Evaluation)
**Data do plano:** 2026-11-22
**Fontes:**

- `crisp-dm.pdf` (CRISP-DM 1.0, §5 Reference Model e User Guide)
- `AASE_DU_DP.md` (§2.1.3 ON, §2.1.4 CS-N, §2.3.2 CS-DM)
- `04_modeling/analise_critica_e_notas_modelacao.md` §4–§7 e `04_modeling/relatorio_04.md` (ressalvas R1–R20)

**Plano anterior:** [`../04_modeling/plano_execucao_modeling.md`](../04_modeling/plano_execucao_modeling.md)

> **Diferença face à Fase 4:** a Fase 4 avalia os modelos **tecnicamente**, contra os critérios CS-DM. A Fase 5 avalia os **resultados do projeto contra os objetivos de negócio** (ON1–ON3) e os **critérios de sucesso de negócio** (CS-N1–CS-N4), revê todo o processo (garantia de qualidade) e decide como prosseguir.
> O CRISP-DM define **RESULTS = MODELS + FINDINGS**: as descobertas que não são modelos também contam.
>
> **Legenda:** ✅ feito · 🟡 parcial · ❌ em falta

---

## Ficheiros a produzir nesta pasta

| Ficheiro | Conteúdo | Estado |
|---|---|---|
| `plano_execucao_evaluation.md` | Este plano | ✅ |
| **`AASE_Modeling_Evaluation.md`** | **Relatório para o Word: capítulos 5 (Modeling), 6 (Evaluation), 7 e 8, e Anexo A; continua a numeração do `AASE_DU_DP.md` (Tabela 29+, Figura 9+)** | ✅ (02/12; falta só a D1) |
| `avaliacao_resultados.md` | Tarefa 5.1: avaliação face aos CS-N, modelos aprovados, *findings* | ✅ |
| `revisao_processo.md` | Tarefa 5.2: revisão do processo (QA) fase a fase | ✅ |
| `proximos_passos.md` | Tarefa 5.3: lista de ações possíveis (prós e contras) e decisão | ✅ (decisão proposta; D1 por decidir) |
| `resumo_clinico.md` | Síntese em linguagem acessível a profissionais de saúde (exigida pelo **CS-N4**) | ✅ |
| `05_figuras_evaluation.ipynb` + `figuras/` | Figuras finais da avaliação para o relatório (fig1–fig5), geradas a partir de `modelos/*.json` e dos datasets da DP | ✅ (02/12) |

> Alternativa: juntar tudo num único `relatorio_evaluation.md`. O importante é cada um dos outputs CRISP-DM abaixo existir.

---

## 1. Tarefa 5.1 — Avaliar resultados

**Outputs CRISP-DM:** *Assessment of data mining results w.r.t. business success criteria* · *Approved models*

### 1.1 Avaliação face aos critérios de sucesso de negócio (rascunho com os resultados atuais)

| Objetivo | Critério de negócio | Evidência (Iteração 2) | Veredicto provisório |
|---|---|---|---|
| **ON1** — perfis fisiológicos distintos | **CS-N1:** subgrupos interpretáveis e distinguíveis; significado assistencial plausível | k = 2, silhueta 0,355; perfil estável (n = 36) vs perfil com dessaturações (n = 11: SpO₂ mínima 87,2 vs 92,4, FC 150,8 vs 139,1); 89% respiratórios vs 57% | **Atingido em grande parte**: perfis interpretáveis e coerentes. Falta a validação por um clínico (não disponível) e a associação a risco não é demonstrada (como o próprio CS-N1 prevê) |
| **ON2** — antecipar a severidade | **CS-N2:** estimativa quantitativa da carga de dessaturação futura | Nenhum modelo bate o baseline (melhor MAE 3,75 vs 3,45); o EP026 domina o alvo | **Não atingido.** *Finding* útil: a ocorrência de dessaturação futura tem sinal modesto (AUC 0,64), e a SpO₂ mínima nas 24h tem AUC 0,75 (exploratório) |
| **ON3** — apoiar o diagnóstico diferencial | **CS-N3:** discriminação acima da simples prevalência histórica | 6 classes: não. C (3 classes): Kappa 0,26, BalAcc 0,49 vs 0,33 do baseline, p = 0,04. D (binária): Kappa 0,30, AUC 0,64, p = 0,12 | **Parcialmente atingido**, só com patologias agrupadas: há discriminação acima da prevalência (C significativa), mas é fraca (Kappa "razoável") |
| Transversal | **CS-N4:** linguagem acessível a profissionais de saúde | `resumo_clinico.md` | **Atingido** (falta confirmação por um profissional de saúde) |

### 1.2 Ações

| # | Ação | Estado |
|---|---|---|
| 1.1 | Interpretar cada resultado em termos clínicos (o que significa para a equipa da neonatologia) | ✅ |
| 1.2 | Comparar com o conhecimento existente: a associação SpO₂ baixa ↔ patologia respiratória é **esperada** clinicamente. Dizer o que é novo e o que é confirmação | ✅ |
| 1.3 | **Ranking dos resultados face aos CS-N** (qual objetivo está mais bem servido) | ✅ |
| 1.4 | Declaração final: o projeto cumpre os objetivos iniciais? (sim / parcialmente / não, por objetivo) | ✅ |
| 1.5 | **Modelos aprovados** (lista formal, com a justificação de cada um). Proposta: (a) clustering k-Means k = 2, 6 features; (b) classificador C (kNN k = 5) e/ou D (RF balanced); (c) regressão **não aprovada** — no seu lugar, aprovar como *finding* a parte 1 do modelo em duas partes ou a regra da SpO₂ mínima | ✅ |
| 1.6 | **Findings** (resultados que não são modelos): dados zero-inflated; EP026 domina o alvo; o alvo depende da cobertura de registos (ρ = 0,46); 8 episódios sem patologia; reconciliação de IDs (58 → 47); empate do EP001; holdout instável; F1 binário ≈ 0,49 ao acaso | ✅ |
| 1.7 | Novos objetivos de negócio que surgiram (ex.: triagem de risco de dessaturação às 24h, em vez da magnitude) | ✅ |
| 1.8 | Recomendações para futuros projetos de data mining (mais episódios, outcomes clínicos, features temporais) | ✅ |
| 1.9 | Se a **D1 (Kaggle)** levar a um modelo de length of stay: avaliar também o resultado obtido no ranking da competição | ❌ depende da D1 |

---

## 2. Tarefa 5.2 — Rever processo (Quality Assurance)

**Output CRISP-DM:** *Review of process* (resumo, atividades em falta e atividades a repetir)

Para cada fase, responder: **era necessária? Foi bem executada? Como podia ter sido melhor?** Identificar **falhas**, **passos enganadores** e **alternativas**.

| Fase | Pontos a rever (já identificados) |
|---|---|
| 1 — BU | Objetivo de regressão diferente do enunciado/Kaggle (length of stay → carga de dessaturação): decisão assumida, mas com impacto no ranking (D1). CS-DM3 pensado para 6 classes: revisto na Iteração 2 (Kappa) |
| 2 — DU | Bem executada (EDA §1–§10). Faltou antecipar que classes com 1–2 casos inviabilizam a classificação: esse alerta devia ter levado ao agrupamento logo na DP |
| 3 — DP | Normalização de IDs e limpeza ✅. EP001 corrigido tarde (duplicado → empate → DBP). Features da classificação cobrem o episódio completo (fuga temporal residual assumida). Agrupamento de patologias feito só na Fase 4 (regresso à DP — iteração CRISP-DM legítima) |
| 4 — Modeling | Iteração 1: holdout instável, métricas insuficientes, 14–16 features. Iteração 2 corrige (nested CV, ROC/PR, modelos guardados). Ainda falta: bootstrap dos clusters, limiar com custos |
| Transversal | **Usámos só atributos disponíveis no momento da previsão?** Regressão: sim (janela de 24h, verificado por asserções). Classificação: não (episódio completo), por isso é análise retrospetiva. **Construímos bem os modelos?** Pipelines por fold ✅; seeds fixas ✅; `requirements.txt` ✅. **Otimismo de seleção** por termos testado várias configurações, mitigado com o teste de permutação |

| # | Ação | Estado |
|---|---|---|
| 2.1 | Visão geral do processo seguido (diagrama das iterações: DP → Modeling It.1 → avaliação das aulas → regresso à DP (agrupamento) → Modeling It.2) | ✅ |
| 2.2 | Preencher a tabela acima, para cada fase, com as três perguntas do CRISP-DM | ✅ |
| 2.3 | Lista de **atividades em falta** e **atividades a repetir** | ✅ |
| 2.4 | Confirmar a reprodutibilidade: correr os 5 notebooks do zero num ambiente limpo e os testes `tests/` | ✅ (02/12): DU, DP e modelação re-executados; outputs e CSV idênticos; 30 testes passam |

---

## 3. Tarefa 5.3 — Determinar próximos passos

**Outputs CRISP-DM:** *List of possible actions* (com prós e contras) · *Decision* (com justificação)

| # | Ação possível | Prós | Contras |
|---|---|---|---|
| A | **Avançar para o deployment (Projeto 2)** com os modelos aprovados (clustering + classificador agrupado) no componente analítico do BI | Cumpre o enunciado (pelo menos um modelo no BI); os perfis e a classificação respiratória são interpretáveis em dashboard | Desempenho modesto; requer avisos claros de uso exploratório |
| B | Nova iteração de modelação (ex.: features temporais intra-episódio, tendências, variabilidade horária) | Pode melhorar o ON2/ON3 | Tempo até 14/12; risco de mais otimismo de seleção com n = 39/40 |
| C | Reformular o ON2 como triagem binária (vai dessaturar?) | Sinal existente (AUC 0,64–0,75); mais útil clinicamente | Altera um objetivo já entregue no BU |
| D | Novo projeto de DM com mais episódios e outcomes clínicos (mortalidade, ventilação) | Resolve a limitação estrutural (n) | Fora do âmbito e do calendário |
| E | Submissão Kaggle com um modelo de length of stay (D1) | 30% da nota por ranking | Esforço extra; objetivo diferente do BU |

| # | Ação | Estado |
|---|---|---|
| 3.1 | Analisar o potencial de deployment de cada resultado (qual modelo vai para o BI do Projeto 2, com que avisos) | ✅ |
| 3.2 | Verificar os recursos restantes (tempo até 14/12, elementos do grupo) | 🟡 elementos do grupo a confirmar |
| 3.3 | Ordenar as ações e **decidir** (proposta: **A + C como recomendação + E se a D1 o exigir**), documentando a justificação | 🟡 proposta documentada; falta confirmação do grupo e D1 |
| 3.4 | Afinar o plano do projeto (Fase 6 / Projeto 2: o BU tinha o deployment planeado para 07/12–19/12, mas é o Projeto 2 com entrega a 17/01/2027) | ✅ |

---

## 4. Calendário

| Período | Trabalho |
|---|---|
| 30/11 – 02/12 | 5.1: `avaliacao_resultados.md` (CS-N, modelos aprovados, *findings*) + `resumo_clinico.md` (CS-N4) |
| 03/12 – 05/12 | 5.2: `revisao_processo.md`; 5.3: `proximos_passos.md` (ações + decisão) |
| 06/12 – 12/12 | Integrar §5 Modeling e §6 Evaluation no relatório final; atualizar as checklists, o `CLAUDE.md` e as figuras; revisão final |
| semana 14/12 | **Entrega P1 — Modeling & Evaluation** |

> No BU, a Fase 5 estava planeada para 23/11–05/12. Este calendário encaixa nesse intervalo, depois de fechar a Fase 4 (23/11–29/11).

---

## 5. Estrutura proposta para o relatório — §6 Evaluation

```text
6. Evaluation
 6.1 Avaliar resultados
     6.1.1 Avaliação face aos critérios de sucesso de negócio (tabela ON × CS-N × evidência × veredicto)
     6.1.2 Modelos aprovados
     6.1.3 Outras descobertas (findings)
 6.2 Rever o processo (QA por fase; falhas; atividades a repetir)
 6.3 Determinar próximos passos
     6.3.1 Lista de ações possíveis (prós/contras)
     6.3.2 Decisão e justificação
7. Conclusão
```

---

## 6. Checklist de entrega (nada pode faltar)

**Fase 4**

- [x] Técnica + pressupostos por ODM (4.1)
- [x] Plano de teste justificado (4.2)
- [x] Parâmetros com justificação + descrição dos modelos (4.3)
- [x] Ranking dos modelos + parâmetros revistos/iterações (4.4)

**Fase 5**

- [x] Avaliação face aos CS-N + declaração final (5.1)
- [x] Modelos aprovados (5.1)
- [x] Findings (5.1)
- [x] Revisão do processo (5.2)
- [x] Ações possíveis + decisão (5.3)
- [x] Resumo em linguagem clínica (CS-N4)

**Transversal**

- [ ] Decisão D1 (Kaggle) tomada e executada
- [x] Notebooks reprodutíveis (`requirements.txt`) + testes atualizados
- [ ] Checklists, `CLAUDE.md` e `analise_critica_e_notas_modelacao.md` coerentes com o relatório
