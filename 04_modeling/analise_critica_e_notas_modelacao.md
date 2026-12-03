# Análise Crítica e Notas de Modelação — Fase 4 (CRISP-DM)

> **Documento de trabalho.** A referência é `05_evaluation/AASE_Modeling_Evaluation.md`.

**Projeto:** AASE 2026/27 · **Datas:** 2026-11-04 (Iteração 1) · 2026-11-22 (Iteração 2, revisão crítica e nested CV)

> Este ficheiro junta os antigos `analise_critica_aulas.md` e `notas_modelacao.md`. É o **diário técnico** da modelação:
> o que se fez, porque se mudou e que erros se encontraram. O texto para entregar está em [`relatorio_04.md`](relatorio_04.md).

**Fontes analisadas:**

- `Aulas/Compreensão_de_Dados_O_Guia_Definitivo.pdf`
- `Aulas/Guia_de_Feature_Engineering.pdf`
- `Aulas/Modelacao/Precision_ML_Flow.pdf`
- `Aulas/Modelacao/Taxonomia_da_Confiança.pdf`
- `Aulas/Modelacao/demos/` (`demo_clustering.ipynb`, `demo_class.ipynb`, `demo reg.ipynb`)
- `AASE_DU_DP.md` (relatório de DU/DP entregue), `enunciado.md`, `crisp-dm.pdf`

**Notebooks:**

- `01_clustering_perfis_clinicos.ipynb`
- `02_regressao_carga_dessaturacao.ipynb`
- `03_classificacao_patologia.ipynb`
- `04_sintese_modeling.ipynb`

---

## 1. Recomendações das aulas vs o que fizemos

| Recomendação do professor | Fonte | Iteração 1 | Iteração 2 |
|---|---|---|---|
| Amostragem **estratificada** para preservar as classes minoritárias | Precision ML Flow | ⚠️ Split estratificado, mas 3 das 6 classes ficam sem teste | ✅ Agrupamento clínico C/D: todas as classes em todos os folds |
| **Stratified K-Fold** é o "padrão de ouro"; K = 5–10 em datasets pequenos | Precision ML Flow | ❌ LOO + holdout | ✅ Stratified 5-Fold × 10 (C/D) |
| Holdout: a métrica depende da **"sorte" da divisão** | Precision ML Flow | ⚠️ MAE do baseline 0,57 no teste vs 3,45 em LOO | ✅ Holdout abandonado; 500 divisões mostram MAE entre 0,03 e 12,5 (P5–P95) |
| **"A acuidade mente"**: matriz de confusão, **Kappa**, F1, Recall | Taxonomia da Confiança | ⚠️ Só Accuracy/F1 | ✅ Kappa, BalAcc, Recall, teste de permutação |
| ROC/AUC; com classes desbalanceadas, curva Precision-Recall | Taxonomia da Confiança | ❌ | ✅ ROC + PR + ganho cumulativo (opção D, hurdle) |
| MAE / RMSE / **NMAE**; "o negócio define o erro crítico" | Taxonomia + demo regressão | ⚠️ Sem NMAE | ✅ NMAE + análise do EP026 (o erro perigoso é subestimar a carga alta) |
| Clustering: **cotovelo + silhueta, k = 2..10**; caracterizar cada cluster | demo clustering | ⚠️ k = 2..5 (o BU promete 2..6) | ✅ k = 2..10, k-Means vs Ward, diagrama de silhueta por episódio |
| Algoritmos: Árvore, **Random Forest**, MLP | demos | ⚠️ Sem RF | ✅ RF; MLP excluído justificadamente (n = 39) |
| **log(X+1)** para variáveis enviesadas | Feature Engineering 1.2.2.3 | ❌ | ✅ `log1p` no alvo de regressão (−39% de MAE no Ridge) |
| **Feature Selection** reduz o overfitting | Feature Engineering 1.1/1.2.4 | ❌ 14–16 features para 39–40 episódios | ✅ 6 (classificação/clustering) e 5 (regressão) features clínicas |
| Robust Scaling para dados com outliers | Feature Engineering 1.2.5 | Z-score | Z-score mantido (alternativa não testada) |

---

## 2. Iteração 1 — resultados (2026-11-04)

### 2.1 Regressão — carga de dessaturação futura (`02_…`, §1–§6)

- **Dataset:** `dataset_regressao_24h.csv`, com 40 episódios elegíveis: pelo menos 5 SpO₂ válidas na janela inicial e pelo menos 3 na janela futura.
- **Alvo:** `carga_dessaturacao_futura`: mínimo 0, máximo 85,57, média 3,45, mediana 0, DP 14,01. **28/40 (70%) episódios têm alvo = 0.**
- **16 preditores** calculados só nas primeiras 24h. As colunas de alvo e de futuro estão excluídas (anti-leakage verificado por asserções).
- A imputação pela mediana é ajustada só no treino de cada fold.

| Modelo | MAE LOO | RMSE LOO | R² LOO | MAE teste (8 ep.) | R² teste |
|---|---|---|---|---|---|
| **Baseline (mediana = 0)** | **3,451** | **14,253** | −0,062 | 0,574 | −0,40 |
| OLS | 12,874 | 20,040 | −1,100 | 16,584 | −553,2 |
| Ridge λ = 10 | 7,023 | 14,617 | −0,117 | 4,053 | −28,2 |

Nota: o Ridge λ = 10 sem `log1p` dá MAE 7,02 aqui (§4b) e 6,10 na Iteração 2. A diferença vem de a Iteração 2 **cortar as previsões negativas em 0**
(o alvo é ≥ 0); 8 das 40 previsões LOO eram negativas. Verificado: o mesmo modelo dá 7,04 sem corte e 6,10 com corte. A conclusão é a mesma.

### 2.2 Classificação — 6 patologias (`03_…`, §1–§8)

- 39 episódios com patologia. As classes são: DMH 24 · Icterícia 7 · CMV 4 · Anemia 2 · **Displasia Broncopulmonar 1** · PCA 1.
  O EP001 é DBP desde a correção do `MAPA_PAT`; algumas versões antigas diziam "Refluxo".
- Split 80/20 estratificado: 32 de treino e 7 de teste. **Anemia, DBP e PCA não aparecem no teste.**

| Modelo | Acc LOO | F1-macro LOO | F1-weighted LOO |
|---|---|---|---|
| **Baseline (DMH)** | **0,615** | 0,127 | 0,469 |
| kNN k = 3 | 0,564 | 0,152 | 0,474 |
| Árvore d = 3 | 0,539 | 0,159 | 0,500 |
| Naive Bayes | 0,359 | 0,174 | 0,367 |

⚠️ No holdout, o kNN k = 3 teve Accuracy 0,857 e F1-macro 0,636 **nos 7 episódios de teste**. É sorte da divisão: só há 3 classes no teste e
o LOO dá 0,564 / 0,152. Esse valor não deve ser citado como desempenho.

### 2.3 Clustering — 14 features (`01_…`, §1–§3)

| k | Inércia | Silhueta | Davies-Bouldin |
|---|---|---|---|
| **2** | 531,2 | **0,226** | 1,625 |
| 3 | 444,6 | 0,192 | 1,581 |
| 4 | 381,7 | 0,179 | 1,435 |
| 5 | 335,6 | 0,145 | 1,416 |

Com k = 2, os grupos são: saturação mais elevada (37 episódios; SpO₂ 96,7%, FC 138,9, dessaturação 0,09%) e
dessaturações frequentes (10 episódios; SpO₂ 94,9%, FC 152,8, dessaturação 2,56%).

---

## 3. Análise crítica e decisões da Iteração 2

### 3.1 Classificação — agrupar as patologias?

| Opção | Classes (n) | Classe mínima | Stratified 5-Fold |
|---|---|---|---|
| A — 6 classes | DMH 24 · Icterícia 7 · CMV 4 · Anemia 2 · DBP 1 · PCA 1 | 1 | ❌ |
| B — "Outras" | DMH 24 · Icterícia 7 · CMV 4 · Outras 4 | 4 | Só 4-fold |
| **C** | **Respiratória** (DMH + DBP) 25 · Icterícia 7 · Outras (CMV + Anemia + PCA) 7 | 7 | ✅ |
| **D** | **Respiratória 25 vs Não respiratória 14** | 14 | ✅ + ROC/AUC |

**Decisão:** agrupar e reportar C e D. A C é o modelo principal (único resultado significativo); a D dá a leitura clínica direta.
A tentativa com 6 classes fica documentada como Iteração 1.

**Porquê:**

- **Estatístico:** com classes de 1–2 episódios não se consegue aprender nem avaliar.
- **Clínico:** os preditores (SpO₂, FC, perfusão) só podem plausivelmente distinguir doença respiratória de não respiratória.
  A DBP é uma complicação da prematuridade/DMH.

**Cuidados assumidos:**

1. O agrupamento foi fixado por critério clínico **antes** de correr os modelos da Iteração 2, mas **depois** de ver a Iteração 1 falhar.
2. Muda o ODM3 ("prever a patologia" → "distinguir grupos de patologia"); é preciso apresentá-lo como revisão do objetivo.
3. A classe "Outras" é heterogénea.
4. O enunciado pede a patologia, não o grupo.

Alternativas rejeitadas:

- manter as 6 classes: não é avaliável;
- eliminar as classes raras: perde episódios e o CMV continua com 4;
- SMOTE: inventa doentes a partir de 1–2 casos.

### 3.2 Regressão

- A avaliação principal é **LOO**. O holdout de 8 episódios só serve para ilustrar a variância.
- O alvo é dominado pelo **EP026** (85,57, ≈ 62% da soma) e só 12/40 episódios têm alvo > 0. O RMSE é quase todo esse episódio.
- Testámos: `log1p`, Árvore, RF, Poisson, 5 preditores e o modelo em duas partes (hurdle). A **parte 1** do hurdle ("vai dessaturar?", 12 vs 28) é o *finding* complementar.
- Expectativa honesta, confirmada: não se bate o baseline.

### 3.3 Clustering

- k = 2..10 com cotovelo e silhueta; k-Means vs Ward; 6 features clínicas.
- Validação externa: cruzamento cluster × grupo de patologia, com teste de Fisher. Liga o ODM1 ao agrupamento D.

---

## 4. Iteração 2 — resultados (2026-11-22)

**Protocolo:**

- Classificação C/D: Stratified 5-Fold × 10 (seeds 0–9). Com 6 classes: LOO.
- Regressão: LOO, com o R² calculado uma vez sobre as previsões out-of-fold agregadas (`AASE_DU_DP.md` §2.3.2).
- Escalonamento, imputação e `log1p` dentro de cada fold (pipelines).
- **Features reduzidas, escolhidas por critério clínico antes de correr a Iteração 2:**
  - classificação e clustering: `sat_o2_mean`, `sat_o2_min`, `sat_o2_std`, `desat_pct`, `puls_rate_mean`, `perfusion_mean`;
  - regressão: `sat_o2_mean`, `sat_o2_min`, `sat_o2_std`, `carga_desat_janela`, `puls_rate_mean`.

### 4.1 Classificação

| Formulação | Melhor modelo (6 feats) | BalAcc | F1-macro | Kappa | AUC | Permutação |
|---|---|---|---|---|---|---|
| A — 6 classes (LOO) | RF, 14 feats | 0,234 | 0,237 | +0,187 | — | — |
| **C — 3 classes** | **kNN k = 5** | 0,491 | **0,501** | **+0,261** | — | **p = 0,040** |
| **D — binária** | **RF balanced** | **0,651** | **0,651** | **+0,303** | 0,639 | p = 0,123 |
| D — binária | Árvore d = 3 | 0,639 | 0,625 | +0,260 | 0,678 | p = 0,286 |

- Num problema binário, um classificador ao acaso com pesos balanceados já tem F1-macro ≈ 0,49. Por isso o **Kappa** é a métrica honesta.
  → Proposta: acrescentar ao CS-DM3 **Kappa > 0,20** (conservador) e **Kappa > 0,40** (ambicioso).
- Importância das variáveis (RF, D): `sat_o2_min` 0,22 · `sat_o2_std` 0,21 · `puls_rate_mean` 0,20 · `sat_o2_mean` 0,16 · `perfusion_mean` 0,13 · `desat_pct` 0,08.
- Árvore (D):
  - raiz `sat_o2_min ≤ 93,98`, estável (74% dos 50 folds);
  - os ramos mais profundos são instáveis;
  - Accuracy in-sample 0,87 vs BalAcc out-of-fold 0,64.
- Curvas (D): AUC entre 0,64 e 0,68 (DP ≈ 0,03); AUC-PR da classe Não respiratória entre 0,56 e 0,64, contra 0,36 ao acaso.

### 4.2 Regressão (LOO, n = 40, MAE do baseline = 3,452)

| Modelo | Features | MAE | RMSE | NMAE | R² |
|---|---|---|---|---|---|
| **Baseline mediana** | — | **3,452** | 14,253 | 4,03% | −0,062 |
| **Ridge λ = 10 + `log1p`** | 16 | 3,751 | **14,068** | 4,38% | **−0,035** |
| Ridge λ = 10 + `log1p` | 5 | 3,790 | 14,107 | 4,43% | −0,041 |
| RF + `log1p` | 5 | 3,846 | 14,183 | 4,49% | −0,052 |
| Ridge λ = 10 (sem log) | 16 | 6,104 | 14,253 | 7,13% | −0,062 |

- O `log1p` reduz o MAE do Ridge em 39%, mas **nenhum modelo bate a mediana**: o CS-DM2 não é atingido.
- Sem o EP026, o MAE do baseline é 1,35 e o do Ridge + `log1p` é 1,67.
- **Parte 1 do hurdle** (alvo > 0, 12/40), com LogReg balanced e 5 features: AUC 0,643, BalAcc 0,659, Kappa +0,276.
  A regra sem treino "SpO₂ mínima nas 24h" tem AUC 0,747, mas é exploratória: foi identificada depois de ver os dados.
- O alvo **depende da cobertura futura**: Spearman ρ = 0,46, p = 0,003 (ver §6, erro 1).

### 4.3 Clustering (k = 2..10)

| Features | Melhor k | Silhueta k-Means / Ward | Davies-Bouldin |
|---|---|---|---|
| 14 (Iteração 1) | 2 | 0,226 / 0,233 | 1,625 |
| **6 clínicas** | **2** | **0,355 / 0,353** | **1,177** |

- k = 2 é o melhor em todo o intervalo. Com k = 3, o grupo estável é partido em 13 + 26 episódios ao longo de um contínuo de SpO₂ mínima, e aparecem episódios com silhueta < 0.
- Os perfis são:
  - **estável** (36): SpO₂ mínima 92,4, FC 139, dessaturação 0,04%;
  - **com dessaturações** (11): SpO₂ mínima 87,2, FC 151, dessaturação 2,5%.
- **Validação clínica:** o perfil com dessaturações é 89% respiratório (8/9), contra 57% (17/30) no estável. Fisher p = 0,119: tendência, sem significância.
- As silhuetas em espaços de features diferentes (14 vs 6) não são estritamente comparáveis.

---

## 5. Nested CV — estimativa sem otimismo de seleção

| ODM | Modelo | Valores fixos | Nested CV |
|---|---|---|---|
| ODM3-C | kNN | Kappa +0,26 | **+0,19** (k escolhido: 3) |
| ODM3-D | Random Forest | Kappa +0,30 | **+0,15** |
| ODM3-D | kNN | Kappa +0,27 | **+0,20** |
| ODM3-D | Árvore | Kappa +0,26 | **+0,14** |
| ODM2 | Ridge + `log1p` (16) | MAE 3,75 | MAE **3,79** (λ escolhido: 100–1000) |

- **Classificação:** com n = 39, os folds internos (≈ 23 episódios) são pequenos demais para escolher hiperparâmetros. A escolha é ruidosa e o Kappa desce.
  Os valores "fixos" foram definidos depois da Iteração 1 e têm algum otimismo. **A estimativa conservadora do Kappa é 0,15–0,20.**
- **Regressão:** o ajuste escolhe a regularização máxima, o que equivale a admitir que não há sinal. A conclusão não muda.

---

## 6. Erros e inconsistências encontrados e corrigidos

| # | Problema | Onde | Correção |
|---|---|---|---|
| 1 | **Spearman calculado à mão sem tratar empates** (28 alvos = 0): dava ρ = 0,337 | `02_…` §6 | Passou a `scipy.stats.spearmanr` (ranks médios): **ρ = 0,46, p = 0,003** |
| 2 | Texto dizia "sinais vitais agregados em **24h**" na classificação; as features cobrem o **episódio completo** | `03_…` §8, notas antigas §2.2 | Corrigido para "episódio completo" (associação retrospetiva) |
| 3 | O §16 do `03_…` afirmava que o nested CV "confirma" os hiperparâmetros; na verdade mostra que são otimistas | `03_…` §16 | Texto corrigido |
| 4 | As conclusões do §12 do `03_…` não refletiam o nested CV nem as comparações múltiplas | `03_…` §12 | Nota de atualização acrescentada |
| 5 | O resultado do holdout do kNN (Acc 0,86 em 7 episódios) não tinha ressalva | `03_…` §6 | Ressalva acrescentada |
| 6 | O texto das notas antigas ainda dizia "Refluxo" no EP001 | notas antigas | DBP |
| 7 | O CS-DM1 promete 2 ≤ k ≤ 6, mas o notebook testava 2..5 | `01_…` | k = 2..10 |
| 8 | O gráfico de PCA com barra de cores contínua sugeria vários k; PC1/PC2 sem significado clínico | `01_…` §3, §5 | Eixos clínicos (SpO₂ mínima × FC), boxplots, perfil Z-score |
| 9 | Célula de código vazia | `03_…` §8 | Removida |
| 10 | `python3` do sistema sem `sklearn`: os notebooks não corriam | raiz | `requirements.txt` + `.venv` |

---

## 7. Síntese para a Fase 5

| Objetivo | Critério | Iteração 1 | Iteração 2 |
|---|---|---|---|
| ODM1 — Clustering | CS-DM1 | Conservador ✅ (0,226) | Conservador ✅ (0,355); ambicioso ❌ |
| ODM2 — Regressão | CS-DM2 | ❌ | ❌ (`log1p` melhora, mas não bate o baseline) |
| ODM3 — Classificação | CS-DM3 | ❌ | C: conservador ✅, p = 0,04; D: F1/BalAcc ambicioso nominal ✅, p = 0,12; Kappa nested 0,15–0,20 |

**Resolvido a 03/12/2026 (D1):** o enunciado pede *length of stay* e *pathology*, e 30% da nota é o ranking dos melhores modelos entre grupos. O *length of stay* passou a ODM2 principal (`02b_regressao_length_of_stay.ipynb`) e as 6 patologias (formulação A) são a resposta direta ao ODM3.
