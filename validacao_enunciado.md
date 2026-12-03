# Validação do projeto face ao enunciado original

**Data:** 2026-12-03
**Fonte:** `enunciado.md` (versão original), `AASE_DU_DP.md`, `05_evaluation/AASE_Modeling_Evaluation.md`
**Estado:** ✅ Validado pelo grupo (03/12/2026): a duração do internamento como regressão principal, a formulação A (6 patologias) como resposta à classificação, o Stratified 5-Fold × 10 como validação e o Kaggle fora do âmbito

> **Atualização (03/12/2026):** seguiu-se a opção A (não reescrever o relatório entregue). As alterações ao BU e à DP estão em `05_evaluation/AASE_Modeling_Evaluation.md` **§2.5 (Tabela 18)** e a errata (C1, C2, I1–I5, T1, T2, T4, T5 e EP001) na **§3.2.6 (Tabela 27)**. O EP001 foi verificado nos dados: ver E7 da Tabela 27.

> Este documento cruza o enunciado original com o que o projeto tem feito e lista as decisões pendentes.
> Assinalar cada ponto com ✅ (validado), ✏️ (corrigir) ou ❌ (rejeitado).

---

## 1. Cruzamento com o enunciado original

| # | Enunciado original | O que o projeto tem | Estado | Validação |
|---|---|---|---|---|
| E1 | Metodologia CRISP-DM; prever *"in the most efficient way"* | CRISP-DM em todas as fases. A troca do LOO pelo Stratified 5-Fold × 10 justifica-se pelo custo | ✅ A expressão *"most efficient way"* reforça o argumento do professor contra o LOO e pode ser citada no relatório | [ ] |
| E2 | **Regression: predict length of stay** | ODM2 principal: `los_dias` (do 1.º ao último registo), `reg_los_rf`, `02b_regressao_length_of_stay.ipynb` | ✅ Feito no Modeling/Evaluation · ❌ **ainda falta no DU_DP** (ver secção 3) | [ ] |
| E3 | **Classification: predict pathology** | Formulação A (6 patologias, LOO), `cls_A_knn5`; grupos C/D como complemento | ✅ | [ ] |
| E4 | **Clustering: patients in terms of clinical conditions** | k-Means k = 2 sobre o perfil fisiológico, validado contra a patologia | ✅ Convém uma frase no relatório a ligar *"clinical conditions"* ao perfil fisiológico | [ ] |
| E5 | Um ou mais modelos integrados no BI (Projeto 2) | Aprovados: `clu_kmeans_k2`, `cls_C_knn5`; `cls_D_rf` passou a candidato (AUC equivalente ao número de registos sozinho; p = 0,12) | ✅ | [ ] |
| E6 | Prazos: 19/10 (BU), 09/11 (DU & DP), 14/12 (Modeling & Evaluation) | Iguais nos documentos | ✅ | [ ] |
| E7 | Grupos de 4 elementos no máximo | O DU_DP §2.2.1 diz "**Um** analista de dados responsável pelo projeto" | ⚠️ Corrigir, a menos que o trabalho seja mesmo individual | [ ] |
| E8 | Avaliação: Report 20% · Methodology 20% · **Results 30% (ranking entre grupos)** · Continuous 25% · Peer 5% | Pesos iguais | ✅ | [ ] |
| E9 | Projeto 2: demonstração de 11 a 16/01/2027, relatório até 17/01/2027 | Datas iguais | ✅ | [ ] |

---

## 2. Competição Kaggle

**Decidido (03/12/2026): fora do âmbito.** Não há submissão no Kaggle. Para os 30% de *Results/model performance* conta o ranking dos melhores modelos entre os grupos, nas perguntas do enunciado: *length of stay* (`reg_los_rf`) e 6 patologias (`cls_A_knn5`).

---

## 3. Lacunas e erros no `AASE_DU_DP.md`

### 3.1 Falta a duração do internamento (pedida no enunciado)

O trabalho existe (`03_data_preparation/dataset_los_24h.csv`, secção 7c do `data_preparation.ipynb`), mas o relatório DU_DP não o descreve.

| # | Secção | O que falta | Validação |
|---|---|---|---|
| L1 | §2.1.3 / §2.3.1 | ON e ODM para a duração do internamento. O ODM2 passa a ser a duração (principal), com a carga de dessaturação como complementar | [ ] |
| L2 | §2.3.2 | Critério de sucesso para a duração. O Modeling aplica "a mesma regra do CS-DM2" (MAE ≤ 0,90 × baseline e R² > 0,15), mas isso não está no BU/DP | [ ] |
| L3 | §4.3.4 | Definição do alvo `los_dias`: do 1.º ao último registo, em dias. É um *proxy*, porque não há datas de admissão e alta | [ ] |
| L4 | §4.5.2 (Tabela 27) | Acrescentar `dataset_los_24h.csv` (40 episódios × 23 colunas) | [ ] |
| L5 | §4.1.4 | A duração herdou o critério de elegibilidade da carga (≥ 3 SpO₂ depois das 24h). Para a duração basta o doente ainda estar internado às 24h: o **EP028** (2 registos depois das 24h) fica excluído sem razão para este alvo. Os 4 episódios sem dados depois das 24h (EP010, EP024, EP029, EP030) estão bem excluídos, mas a justificação tem de ficar escrita | [ ] |

### 3.2 Coisas que já não fazem sentido

| # | Secção | Problema | Validação |
|---|---|---|---|
| D1 | §4.5.2, §4.6, §4.7, Conclusão | O split treino/teste 32/7 e o `normalisation_params.csv` aparecem como resultado da preparação, mas o holdout foi abandonado (a avaliação é Stratified 5-Fold × 10) | [ ] |
| D2 | §2.4.2 e §6 Próximos passos | Dizem que a validação é LOO; agora o LOO só se usa na formulação A (6 classes) | [ ] |
| D3 | §2.2.1 | "Um analista de dados" (ver E7) | [ ] |

### 3.3 Erros factuais

| # | Secção | Erro | Validação |
|---|---|---|---|
| F1 | §2.4.2 | "a carga de dessaturação é uma variável numérica (**contagem de horas**)": contradiz o glossário (§2.2.4) e a §4.3.3, que dizem que **não** são horas | [ ] |
| F2 | §4.2.3 (Tabela 23) | Ainda lista "rge → Refluxo Gastroesofágico", mapeamento retirado no commit `b4d3a8b` | [ ] |
| F3 | §4.3.4 (nota do EP001) | Explica o empate 25–25 pela remoção de um registo duplicado; o commit `b4d3a8b` diz que veio da remoção da sigla "rge". **É preciso confirmar nos dados qual é a correta** | [ ] |
| F4 | §2.3 | Remete para a "Secção 2.1.2"; os objetivos estão na 2.1.3 | [ ] |
| F5 | §2.3.2 (CS-DM2) | A justificação começa com "R² > 0,15." repetido | [ ] |

### 3.4 Onde corrigir

O DU_DP já foi **entregue**. Escolher uma opção:

- [x] **Opção A (recomendada, escolhida):** não mexer no DU_DP entregue. Acrescentar ao relatório final uma secção "Alterações ao BU/DU/DP" (alinhamento com o enunciado, critério da duração, dataset, EP028) e corrigir lá os erros F1–F5. É o mais honesto do ponto de vista do CRISP-DM, que é iterativo.
- [ ] **Opção B:** atualizar o próprio `AASE_DU_DP.md`, se o relatório final consolidar todas as fases num só documento.

---

## 4. O que já foi feito e continua válido

| # | Alteração (03/12/2026) | Coerente com o enunciado? | Validação |
|---|---|---|---|
| V1 | Validação principal: Stratified 5-Fold × 10; LOO só como verificação e na formulação A (classes com 1 episódio) | ✅ Coerente com *"most efficient way"* | [ ] |
| V2 | Regra do professor: só se comparam métodos dentro do mesmo problema (mesmo alvo, formulação, métrica e validação); sem ranking entre objetivos nem entre formulações A/C/D | ✅ Não contradiz o enunciado | [ ] |
| V3 | Figura 7 refeita (`fig06_comparacao_metodos.png`, 6 painéis independentes) e Figura 11 (`fig10_criterios_sucesso.png`) com a duração e a carga separadas | ✅ | [ ] |
| V4 | Duração do internamento como ODM2 principal; 6 patologias como resposta direta ao ODM3 | ✅ É exatamente o que o enunciado pede | [ ] |
| V5 | Formulação A já não descrita como "abandonada" em `analise_critica_loo_vs_holdout.md` | ✅ | [ ] |
| V6 | Testes do pipeline | ✅ 33 passam | [ ] |

---

## 5. Melhoria dos modelos do ranking (opcional)

Se 30% da nota é um ranking entre grupos, o desempenho dos modelos das perguntas do enunciado conta diretamente:

| Modelo | Pergunta | Resultado atual | Baseline |
|---|---|---|---|
| `reg_los_rf` | *Length of stay* | MAE 6,30 dias (R² −0,12; p = 0,14) | 6,35 (mediana) |
| `cls_A_knn5` | 6 patologias | Kappa 0,17 · F1-macro 0,20 · BalAcc 0,21 (LOO; p = 0,04) | Kappa 0 |

- [ ] **Fazer uma tentativa de melhoria**, com regras fixadas antes de ver os resultados (features novas definidas *a priori*, nested CV, teste de permutação), para não iludir o ranking com otimismo de seleção.
- [ ] **Não fazer**: manter os resultados atuais e documentar a limitação dos dados (faltam idade gestacional, peso e suporte ventilatório).

---

## 6. Resumo das decisões a tomar

| # | Decisão | Secção |
|---|---|---|
| 1 | Correções ao DU_DP: relatório final (A) ou o próprio `AASE_DU_DP.md` (B)? | §3.4 |
| 2 | Verificar nos dados a explicação correta do EP001 (F3) | §3.3 |
| 3 | Tentar melhorar `reg_los_rf` e `cls_A_knn5`? | §5 |
| 4 | Corrigir C1, C2 e I1–I7 do relatório entregue: secção "Revisão das fases anteriores" no relatório de M&E, ou nova versão do relatório? | §7 |

---

## 7. Relatório entregue (`relatorio_ate_agora.md`: BU + DU + DP) face ao enunciado

> Análise de 03/12/2026. Os números de linha referem-se a `relatorio_ate_agora.md`.

### 7.1 Vai contra o enunciado

> **Âmbito:** a entrega atual é só a das Fases 4 (Modeling) e 5 (Evaluation), na semana de 14/12/2026. O Deployment (Fase 6 = Projeto 2, sistema de BI) **não é para agora** e fica fora desta validação.

| # | Enunciado | O que o relatório diz | Onde | Validação |
|---|---|---|---|---|
| C1 | **Regression: predict length of stay** | O alvo da regressão é **sempre a carga de dessaturação futura**: Resumo, Abstract, ON2, ODM2, CS-N2, CS-DM2, alvo no DP, Conclusão e Próximos passos. A duração só aparece como "variável descritiva" (`duracao_dias`) e é **excluída** como preditor. Em nenhum ponto se explica que o enunciado pede outra coisa | l. 29, 37, 373, 484–488, 588, 1012–1014, 1126, 1143 | [ ] |
| C2 | Grupos de até 4 elementos (a capa tem **4 autores**) | "**Um** analista de dados responsável pelo projeto" (repetido em "O analista deve compreender…") | §2.2.1 (l. 391), §1.1 (l. 285) | [ ] |

### 7.2 Não contradiz, mas precisa de justificação

| # | Ponto | Porquê | Onde | Validação |
|---|---|---|---|---|
| T1 | A classificação "**não visa antecipar o diagnóstico**" (preditores do episódio completo) | O enunciado fala em *"predicting future values"*. Prever a patologia continua a ser prever o alvo pedido, mas convém dizer explicitamente que é uma previsão retrospetiva **por escolha** (fuga de informação) e não por limitação do enunciado | ON3, ODM3, §4.5.3 (l. 362, 494, 1089) | [ ] |
| T2 | O clustering usa só sinais vitais | O enunciado diz *"in terms of clinical conditions"*. Falta uma frase a dizer que a condição clínica é representada pelo perfil fisiológico e validada depois contra a patologia | ODM1 (l. 476–482) | [ ] |
| T3 | "As **Diretrizes do projeto** preveem três ficheiros (…sinais vitais por dia…)" | Não está no enunciado. É preciso citar a fonte (documento do professor?) | §2.2.1 (l. 383), §3.1.1 (l. 598) | [ ] |
| T4 | "dada a dimensão reduzida da amostra (**58 episódios**), a estratégia indicada é a validação cruzada **leave-one-out**" | Só 47 episódios têm sinais vitais. O LOO foi depois substituído (custo, *"most efficient way"*) | §1.1 Fase 4 (l. 302), §2.4.2 (l. 590), §6 (l. 1143–1144) | [ ] |
| T5 | Split treino/teste 80/20 (32/7) apresentado como resultado da preparação | O holdout foi abandonado no Modeling (Stratified 5-Fold × 10) | Tabela 27, §4.6, §4.7, Conclusão (l. 1059–1072, 1119, 1135) | [ ] |

### 7.3 Erros internos (independentes do enunciado)

| # | Erro | Onde | Validação |
|---|---|---|---|
| I1 | "a carga de dessaturação é uma variável numérica (**contagem de horas**)": o glossário e a §4.3.3 dizem que **não** são horas | §2.4.2 (l. 588) | [ ] |
| I2 | Tabela 23 ainda tem "rge → Refluxo Gastroesofágico" (retirado no commit `b4d3a8b`) | §4.2.3 (l. 929) | [ ] |
| I3 | A nota do EP001 explica o empate pela remoção de um duplicado; o commit `b4d3a8b` diz que veio da remoção da sigla "rge" (verificar nos dados) | §4.3.4 (l. 1008) | [ ] |
| I4 | Remete para a "Secção 2.1.2"; os objetivos estão na 2.1.3 | §2.3 (l. 470) | [ ] |
| I5 | "Patologia predominante" tem **duas definições diferentes**: no Glossário ("segundo uma regra clínica ou documental explícita") e na Terminologia ("diagnóstico clínico principal registado"). Nenhuma coincide com a regra usada (mais dias registados, desempate alfabético) | Glossário (l. 88), §2.2.4 (l. 452), §4.3.4 (l. 993) | [ ] |
| I6 | Capa com data "Outubro de 2026", mas o relatório inclui DU e DP (prazo 09/11) | Capa (l. 21) | [ ] |
| I7 | Defeitos de conversão para Markdown (colunas trocadas no Glossário e nas Tabelas 7 e 8, fórmula da carga futura ilegível). Provavelmente só existem no `.md`, mas convém confirmar no PDF entregue | l. 84–90, 528–561, 573–576, 981 | [ ] |

### 7.4 Como corrigir sem reescrever o que foi entregue

Recomendação: abrir o relatório de Modeling & Evaluation com uma secção **"Revisão das fases anteriores"**, que:

1. **C1:** assume que o BU escolheu a carga de dessaturação e que, para responder ao enunciado, o *length of stay* passa a ODM2 principal (critério, alvo `los_dias`, `dataset_los_24h.csv`, exclusões, EP028).
2. **C2, I1–I5:** corrige os erros numa tabela "errata".
3. **T1–T5:** acrescenta as justificações em falta e regista a troca do LOO e do holdout pelo Stratified 5-Fold × 10.
