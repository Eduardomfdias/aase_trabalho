# Relatório — Fase 4: Modeling (CRISP-DM)

> **Documento de trabalho.** A referência é `05_evaluation/AASE_Modeling_Evaluation.md`.

**Projeto:** AASE 2026/27 — Análise de Sinais e Episódios Clínicos (internamento neonatal, janeiro–abril de 2024)
**Entrega:** P1 — Modeling & Evaluation (semana de 14/12/2026)
**Suporte:**

- `04_sintese_modeling.ipynb`: tabelas recalculadas.
- Notebooks `01_…`, `02_…` e `03_…`: detalhe experimental.
- `analise_critica_e_notas_modelacao.md`: diário técnico.

---

## Sumário

| Objetivo | Modelo selecionado | Resultado (validação) | Critério | Veredicto |
|---|---|---|---|---|
| **ODM1 — Clustering** (ON1) | k-Means k = 2, 6 features clínicas | Silhueta 0,355 · DB 1,18 · Ward concorda (0,353) | CS-DM1 | Conservador ✅ · ambicioso ❌ |
| **ODM2 — Regressão** (ON2) | Ridge λ = 10 + `log1p` | MAE 3,75 vs baseline 3,45 · R² −0,04 (LOO) | CS-DM2 | ❌ Não bate o baseline |
| ODM2 — complementar | Parte 1 do hurdle (LogReg) | Ocorrência de dessaturação futura: AUC 0,64 · Kappa +0,28 | — | *Finding* modesto |
| **ODM3 — Classificação** (ON3) | C: kNN k = 5 (3 grupos) | F1-macro 0,50 · BalAcc 0,49 · Kappa +0,26 (nested 0,19) · p = 0,04 | CS-DM3 | Conservador ✅ (ver ressalvas R1, R8, R9) |
| ODM3 — leitura binária | D: Random Forest (resp. vs não resp.) | F1-macro 0,65 · Kappa +0,30 (nested 0,15) · AUC 0,64 · p = 0,12 | CS-DM3 | Nominal ✅, não significativo |

**Mensagem principal:**

- Os sinais vitais agregados contêm **algum** sinal: separam um perfil "com dessaturações" e distinguem modestamente doença respiratória de não respiratória.
- **Não** permitem prever a magnitude da dessaturação futura nem a patologia específica.
- Todos os resultados estão condicionados por uma amostra muito pequena (39–47 episódios). As ressalvas da **secção 6** fazem parte integrante dos resultados.

---

## 1. Enquadramento

| ODM | Pergunta | Dados | Alvo |
|---|---|---|---|
| ODM1 | Existem perfis fisiológicos distintos? | `dataset_final.csv`, 47 episódios | — (não supervisionado) |
| ODM2 | Quanto vai dessaturar depois das primeiras 24h? | `dataset_regressao_24h.csv`, 40 episódios elegíveis | Σ(90 − SpO₂) para SpO₂ < 90% após 24h |
| ODM3 | Que patologia (grupo de patologias) corresponde ao perfil fisiológico? | `dataset_final.csv`, 39 episódios com patologia | Patologia predominante → grupo clínico |

A modelação decorreu em **duas iterações**, como prevê o ciclo do CRISP-DM:

- **Iteração 1** (04/11): a formulação do BU, com 6 classes, holdout 80/20 e 14–16 features. Falhou nos critérios CS-DM2 e CS-DM3.
- **Iteração 2** (22/11): as correções que resultaram da análise dos materiais das aulas (secção 5.3) e um regresso à Data Preparation para reformular o alvo de classificação.

---

## 2. Tarefa 4.1 — Seleção das técnicas de modelação

### 2.1 Técnicas

| ODM | Técnicas | Justificação |
|---|---|---|
| ODM1 | **k-Means** (principal), **Ward** (confirmação) | O k-Means é o algoritmo do BU e das aulas; o Ward confirma a partição por outro princípio, sem inicialização aleatória |
| ODM2 | Baseline mediana, OLS, **Ridge** (+`log1p`), Poisson, Árvore, Random Forest | O Ridge controla a colinearidade (10 pares com \|r\| > 0,8); o Poisson respeita o alvo ≥ 0; as árvores seguem as demos |
| ODM3 | Baseline maioritária, **kNN**, **Árvore**, Naive Bayes, LogReg, **Random Forest** | A árvore dá regras legíveis (CS-N4); o kNN é não paramétrico; o RF é robusto e mede a importância das variáveis |

### 2.2 Pressupostos verificados nos dados

| Técnica | Pressuposto | Verificação | Consequência |
|---|---|---|---|
| kNN, k-Means, Ridge, LogReg | Mesma escala | DP de 0,23 (perfusão) a 10,9 (FC) | Z-score dentro de cada fold |
| Naive Bayes | Independência e normalidade | `sat_o2_min` ~ `sat_o2_std` r = −0,88; `desat_pct` e `sat_o2_std` não normais (Shapiro p < 0,05) | Violado → NB só como referência |
| OLS / Ridge | Linearidade, resíduos ≈ normais | Alvo com 70% de zeros, assimetria 5,3 (2,6 com `log1p`) | OLS descartado; Ridge + `log1p` |
| Poisson | Média ≈ variância | Média 3,45 vs variância 191 | Sobredispersão; testado, mas fora do pressuposto |
| Stratified K-Fold | ≥ K casos por classe | 6 classes: mínimo 1 · C: 7 · D: 14 | Só viável depois do agrupamento |

### 2.3 Técnicas excluídas

- **MLP:** mais parâmetros do que episódios, e sem interpretabilidade.
- **SMOTE:** criaria doentes sintéticos a partir de 1–2 casos; usámos `class_weight="balanced"`.
- **PCA como input:** perde a leitura clínica; serve só para descrever a variância.
- **SVM e Gradient Boosting:** sem vantagem esperada com este n.
- **OLS como modelo final:** R² = −1,10 em LOO.

---

## 3. Tarefa 4.2 — Plano de teste

| ODM | Protocolo | Métrica principal | Teste contra o acaso |
|---|---|---|---|
| ODM1 | Silhueta, Davies-Bouldin e cotovelo para k = 2..10; validação externa (cluster × grupo de patologia) | Silhueta | Teste exato de Fisher |
| ODM2 | **Stratified 5-Fold × 10** (estratificado por carga > 0 na carga e por tercis na duração); LOO só como verificação; R² sobre as previsões out-of-fold agregadas | MAE (+ RMSE, NMAE, R²) | Comparação com a baseline mediana |
| ODM3 | **Stratified 5-Fold × 10** (seeds 0–9); LOO só para as 6 classes | **Kappa de Cohen** (+ BalAcc, F1-macro, AUC) | Teste de permutação (300) |
| Todos | **Nested CV**: ciclo interno 4/5-Fold escolhe os hiperparâmetros; ciclo externo avalia | Igual à principal | — |

**Sem fuga de informação:** o escalonamento, a imputação e o `log1p` são ajustados dentro de cada fold (pipelines `scikit-learn`).

**Porque se abandonou o holdout 80/20:** repetimos o holdout em 500 divisões aleatórias de 40 episódios. O MAE da baseline varia entre
0,03 e 12,5 (percentis 5 e 95); em 45% das divisões fica abaixo de 1, porque o teste não inclui nenhum episódio com carga alta. O valor em LOO é 3,45.
Um único holdout mede a sorte da divisão, não o modelo.

---

## 4. Tarefa 4.3 — Construção dos modelos

### 4.1 Parâmetros

| Modelo | Parâmetros | Justificação |
|---|---|---|
| k-Means | k = 2, `n_init=20`, `random_state=12345` | k pela silhueta em 2..10; 20 inicializações evitam mínimos locais |
| Ridge + `log1p` | λ = 10, `TransformedTargetRegressor(log1p, expm1)`, previsões ≥ 0 | Colinearidade; assimetria do alvo |
| LogReg (hurdle) | C = 0,5, `class_weight="balanced"`, 5 features | 12 positivos vs 28 negativos |
| kNN (C) | k = 5, Z-score | Suaviza o ruído; a classe mínima tem 7 episódios |
| Árvore (D) | `max_depth=3`, `class_weight="balanced"` | No máximo 8 regras legíveis; limita o sobreajuste |
| Random Forest (D) | 300 árvores, `max_depth=4`, `class_weight="balanced"` | Importâncias estáveis; profundidade limitada pelo n |

**Features (definidas por critério clínico na Iteração 2):**

- classificação e clustering: `sat_o2_mean`, `sat_o2_min`, `sat_o2_std`, `desat_pct`, `puls_rate_mean`, `perfusion_mean`;
- regressão (só as primeiras 24h): `sat_o2_mean`, `sat_o2_min`, `sat_o2_std`, `carga_desat_janela`, `puls_rate_mean`.

### 4.2 Modelos produzidos

Os modelos estão em `04_modeling/modelos/`, cada um com um `.joblib` e um `.json` de metadados (features, classes, métricas, versão):

- `clu_kmeans_k2`
- `cls_C_knn5`
- `cls_D_rf`
- `cls_D_arvore`
- `reg_ridge_log1p` (marcado como não aprovado para deployment)
- `reg_hurdle_parte1_logreg`

### 4.3 Descrição dos modelos

**Perfis do clustering (k = 2):**

| Variável | Perfil estável (n = 36) | Perfil com dessaturações (n = 11) |
|---|---|---|
| SpO₂ média (%) | 96,7 | 94,8 |
| SpO₂ mínima (%) | 92,4 | 87,2 |
| Variabilidade da SpO₂ (DP) | 1,43 | 2,21 |
| % de horas com dessaturação | 0,04 | 2,52 |
| FC média (bpm) | 139 | 151 |
| Perfusão média | 1,21 | 1,18 |

**Regras da árvore (opção D, treinada com os 39 episódios; precisão *in-sample*):**

| # | Regra | Classe | n | Precisão |
|---|---|---|---|---|
| R1 | SpO₂ mín. ≤ 93,98 E FC > 143,2 E FC ≤ 161,9 | Respiratória | 14 | 100% |
| R2 | SpO₂ mín. ≤ 93,98 E FC ≤ 143,2 E perfusão > 1,10 | Não respiratória | 11 | 55% |
| R3 | SpO₂ mín. > 93,98 E perfusão ≤ 1,26 | Não respiratória | 7 | 100% |
| R4 | SpO₂ mín. ≤ 93,98 E FC ≤ 143,2 E perfusão ≤ 1,10 | Respiratória | 5 | 100% |
| R5–R6 | Folhas com 1 episódio | — | 1 + 1 | — |

**Importância das variáveis (RF, opção D):** `sat_o2_min` 0,22 · `sat_o2_std` 0,21 · `puls_rate_mean` 0,20 · `sat_o2_mean` 0,16 · `perfusion_mean` 0,13 · `desat_pct` 0,08.

**Padrão transversal:** a **oxigenação** (SpO₂ mínima e variabilidade) é a informação dominante nas três tarefas.

---

## 5. Tarefa 4.4 — Avaliação dos modelos

### 5.1 Comparação de métodos dentro de cada objetivo

Só se comparam métodos aplicados ao mesmo problema com as mesmas regras (mesmo alvo, formulação, métrica e validação). Os objetivos e as formulações C e D não se comparam entre si.

**ODM1 — silhueta (6 features):**

| # | Modelo | Silhueta |
|---|---|---|
| 1 | k-Means k = 2 | **0,355** |
| 2 | Ward k = 2 | 0,353 |
| 3 | k-Means k = 4 | 0,244 |
| 4 | k-Means k = 3 | 0,240 |

Com k ≥ 3, o grupo estável é partido ao longo de um contínuo de SpO₂ mínima e surgem episódios com silhueta negativa.

**ODM2 — MAE em LOO:**

| # | Modelo | MAE | R² |
|---|---|---|---|
| 1 | **Baseline (mediana = 0)** | **3,452** | −0,062 |
| 2 | Ridge + `log1p` (16) | 3,751 | −0,035 |
| 3 | Ridge + `log1p` (5) | 3,790 | −0,041 |
| 4 | RF + `log1p` (5) | 3,846 | −0,052 |
| … | Ridge sem `log1p` (16) | 6,104 | −0,062 |

**ODM3 — Kappa (Stratified 5-Fold × 10, 6 features):**

*Opção C (3 classes)*

| # | Método | Kappa |
|---|---|---|
| 1 | **kNN k = 5** | **+0,261** |
| 2 | Random Forest | +0,162 |
| 3 | Árvore d = 3 | +0,112 |
| — | Baseline | 0,000 |

*Opção D (binária), comparação independente da C*

| # | Método | Kappa | AUC |
|---|---|---|---|
| 1 | **Random Forest** | **+0,303** | 0,639 |
| 2 | kNN k = 5 | +0,268 | 0,654 |
| 3 | Árvore d = 3 | +0,260 | 0,678 |
| — | Baseline | 0,000 | 0,500 |

**Estimativa conservadora (nested CV):** os Kappa descem para C-kNN 0,19, D-kNN 0,20, D-RF 0,15 e D-Árvore 0,14.

### 5.2 Avaliação face aos critérios de sucesso técnicos

| Critério | Limiar | Resultado | Veredicto |
|---|---|---|---|
| CS-DM1 conservador | Silhueta > 0,20 | 0,355 | ✅ |
| CS-DM1 ambicioso | Silhueta > 0,40 + grupos validados clinicamente | 0,355; validação só como tendência (Fisher p = 0,12) | ❌ |
| CS-DM2 conservador | MAE ≤ 3,107 e R² > 0,15 | MAE 3,75, R² −0,04 | ❌ |
| CS-DM3 conservador (original) | F1-macro > 0,35 e BalAcc > 45% | C: 0,50 / 49% · D: 0,65 / 65% | ✅ (formulação revista: ver R1) |
| CS-DM3 ambicioso (original) | F1-macro > 0,55 e BalAcc > 60% | D: 0,65 / 65% | ✅ nominal, mas não significativo e não informativo em 2 classes (ver R11) |
| CS-DM3 revisto (proposta) | Kappa > 0,20 / > 0,40 | 0,26–0,30 (fixos) · 0,15–0,20 (nested) | No limite do conservador; ambicioso ❌ |

### 5.3 *Revised parameter settings* — da Iteração 1 à Iteração 2

| Aspeto | Iteração 1 | Iteração 2 | Origem |
|---|---|---|---|
| Alvo ODM3 | 6 patologias | Grupos clínicos C (3) e D (2) | Classes com 1–2 episódios (*Precision ML Flow*) |
| Validação | Holdout 80/20 + LOO | Stratified 5-Fold × 10 / LOO + permutação + nested CV | "Padrão de ouro"; variância do holdout |
| Métricas | Accuracy, F1, MAE, RMSE, R² | + Kappa, BalAcc, AUC, Recall, NMAE | "A acuidade mente" (*Taxonomia da Confiança*) |
| Features | 14 / 16 | 6 / 5 clínicas | *Feature Selection* |
| Alvo ODM2 | Em bruto | `log1p` | Transformação log(X+1) |
| Algoritmos | kNN k = 3, Árvore, NB · OLS, Ridge · k-Means 2..5 | + RF, LogReg · + Poisson, Árvore, RF · k = 2..10, Ward | Demos; o BU prometia 2 ≤ k ≤ 6 |

### 5.4 Interpretação clínica e plausibilidade

| Objetivo de negócio | O que os modelos indicam | Plausível? |
|---|---|---|
| ON1 | Há um perfil "com dessaturações" (SpO₂ mínima 87%, FC 151) distinto do perfil estável; 89% dos seus episódios com patologia são respiratórios | ✔ |
| ON2 | A magnitude futura não é previsível acima de "prever zero"; a ocorrência tem sinal modesto; a SpO₂ mínima das 24h é o melhor indicador | ✔ Quem dessatura cedo tende a voltar a dessaturar |
| ON3 | Os SV separam modestamente doença respiratória de não respiratória; não distinguem patologias específicas | ✔ SpO₂ baixa/variável → respiratória; icterícia e CMV não têm assinatura em SpO₂/FC |

### 5.5 Potencial de deployment (Projeto 2)

| Modelo | Uso no BI | Estado |
|---|---|---|
| `clu_kmeans_k2` | Etiqueta de perfil fisiológico por episódio | 🟡 Exploratório |
| `cls_C_knn5` / `cls_D_*` | Grupo de patologia "compatível", com aviso de incerteza; regras como explicação | 🟡 Apoio, não decisão |
| `reg_hurdle_parte1_logreg` / regra da SpO₂ mínima | Indicador de triagem "risco de dessaturação futura" após 24h | 🟡 Candidato, a validar |
| `reg_ridge_log1p` | — | ❌ Não aprovado |

---

## 6. Ressalvas

> Estas ressalvas não são notas de rodapé. Condicionam a interpretação de **todos** os números acima e devem acompanhá-los no relatório final.

### A. Desenho e objetivos

**R1 — Agrupamento das patologias (ODM3).**
O alvo original tem 6 patologias:

| Patologia | Episódios |
|---|---|
| DMH | 24 |
| Icterícia | 7 |
| CMV | 4 |
| Anemia | 2 |
| DBP | 1 |
| PCA | 1 |

Com classes de 1–2 episódios, o modelo não consegue aprender nem ser avaliado. No split 80/20, **Anemia, DBP e PCA não aparecem no teste**:
o episódio único ou vai para o treino ou vai para o teste. Esta limitação já estava identificada no relatório de DU/DP (`AASE_DU_DP.md`, Figura 8).
Na Iteração 2 agrupámos as patologias por critério clínico:

- **C:** Respiratória (DMH + DBP) 25 / Icterícia 7 / Outras (CMV + Anemia + PCA) 7;
- **D:** Respiratória 25 / Não respiratória 14.

Consequências que têm de ser assumidas:

- (a) **O ODM3 muda de pergunta.** Passa de "prever a patologia" para "distinguir grupos de patologia". É uma revisão do objetivo e não deve ser apresentada como o objetivo original.
- (b) O agrupamento foi fixado **antes** de correr os modelos da Iteração 2, mas **depois** de ver a Iteração 1 falhar. É *a priori* em relação aos resultados que reporta, não em relação ao projeto.
- (c) A justificação é dupla: estatística (classes avaliáveis) e clínica. Os preditores (SpO₂, FC, perfusão) só podem plausivelmente distinguir doença respiratória; a DBP é uma complicação da prematuridade/DMH.
- (d) A classe "Outras" junta doenças sem relação fisiológica entre si (infeção, hematológica, cardíaca). Por isso, o desempenho na opção C reflete sobretudo a separação Respiratória vs resto.
- (e) Os critérios CS-DM3 foram escritos para 6 classes; aplicá-los a 3 ou 2 classes torna-os mais fáceis de cumprir (ver R11).
- (f) O enunciado pede a **patologia**, não o grupo (ver R18).

Alternativas consideradas e rejeitadas:

- manter as 6 classes: não é avaliável;
- eliminar as classes raras: perde episódios e o CMV continua com 4;
- SMOTE: cria doentes sintéticos a partir de 1–2 casos.

**R2 — Revisão do CS-DM3 com Kappa.**
A proposta de acrescentar Kappa > 0,20 / > 0,40 surgiu **depois** de ver os resultados. Por isso, apresentam-se sempre o veredicto pelo critério original e pelo revisto (secção 5.2).

**R3 — Alvo de regressão diferente do enunciado.**
O enunciado pede *length of stay*; o BU optou pela carga de dessaturação futura (ON2). A decisão está documentada, mas os resultados não são comparáveis com os de outros grupos (ver R18).

### B. Dados

**R4 — Dimensão da amostra.**
Temos n = 47 (clustering), 40 (regressão; 12 com alvo > 0) e 39 (classificação), de um só serviço e de janeiro a abril de 2024.

- Todas as métricas têm intervalos de incerteza largos: o DP do Kappa entre repetições é 0,07–0,11.
- Diferenças de 0,02–0,05 entre modelos não são distinguíveis.
- Não há conjunto de teste externo nem validação temporal.

**R5 — Alvo de regressão zero-inflated e dominado por um episódio.**

- 70% dos episódios têm alvo = 0.
- O EP026 (85,57) concentra ≈ 62% da soma; sem ele, o MAE do baseline passa de 3,45 para 1,35.
- O RMSE (~14) é praticamente o erro nesse único episódio.
- **O erro clinicamente perigoso** (subestimar um doente com carga alta) é exatamente o que nenhum modelo evita.

**R6 — O alvo de regressão depende da duração da observação.**
A carga é uma soma acumulada: episódios mais longos acumulam mais carga (Spearman ρ = 0,46, p = 0,003). O alvo mistura **gravidade** com **tempo de monitorização**.
Um alvo normalizado (por exemplo, carga por hora observada) não foi testado e fica como próximo passo.

**R7 — Os preditores da classificação cobrem o episódio completo.**
Incluem observações posteriores ao diagnóstico (fuga de informação temporal; `AASE_DU_DP.md` §4.5.3).
A classificação é uma **associação retrospetiva** entre perfil fisiológico e patologia, **não** um diagnóstico precoce. O mesmo vale para o clustering.
Num deployment real, os modelos teriam de ser reconstruídos com uma janela inicial.

### C. Validação e estatística

**R8 — Otimismo de seleção.**
Na Iteração 2 testámos dezenas de configurações (formulações A/C/D × 6 modelos × 2 conjuntos de features).
Os melhores valores reportados com hiperparâmetros fixos (Kappa 0,26–0,30) são **otimistas**. O nested CV dá a estimativa conservadora: **Kappa 0,15–0,20**.
Na regressão, o nested CV não altera a conclusão.

**R9 — O teste de permutação não está corrigido para comparações múltiplas.**
Testámos 3 candidatos (C-kNN p = 0,040; D-RF p = 0,123; D-Árvore p = 0,286). Com correção de Bonferroni (limiar 0,05/3 ≈ 0,017), **nenhum** é significativo.
O teste foi feito com uma única partição (seed 0). O resultado da opção C deve ler-se como "indício de sinal", não como prova.

**R10 — As features "clínicas" foram escolhidas depois da Iteração 1.**
O critério é clínico e foi fixado antes de correr a Iteração 2. Mesmo assim, a comparação 6 vs 14 features é mais uma escolha feita olhando para os resultados (contribui para R8).

**R11 — Os critérios com F1 são pouco informativos com 2 classes.**
Um classificador ao acaso com pesos balanceados já tem F1-macro ≈ 0,49 num problema binário. O "ambicioso ✅" da opção D (F1 0,65) não deve ser lido como bom desempenho.
O Kappa e o teste de permutação são as leituras honestas.

**R12 — Os resultados do holdout da Iteração 1 não devem ser citados.**
O kNN k = 3 teve Accuracy 0,86 e F1 0,64 nos 7 episódios de teste, mas 0,56 / 0,15 em LOO. Na regressão, o MAE do baseline foi 0,57 no teste e 3,45 em LOO.

### D. Interpretação dos modelos

**R13 — Os perfis do clustering são exploratórios.**

- Silhueta 0,355: estrutura fraca a moderada.
- "k = 2 é o melhor" quer dizer que esta é a única fronteira clara nos dados (dessatura / não dessatura), **não** que existam só dois tipos de doentes.
- A ligação a doença respiratória é uma tendência (89% vs 57%, Fisher p = 0,12).
- Sem outcomes (eventos adversos, mortalidade), os perfis **não** são categorias de risco.
- A estabilidade por bootstrap não foi avaliada.
- As silhuetas com 14 e com 6 features não são diretamente comparáveis.

**R14 — As regras da árvore são instáveis abaixo da raiz.**

- A raiz (`sat_o2_min ≤ 93,98`) é estável em 74% dos folds; os ramos de FC e perfusão não são.
- Duas folhas têm 1 episódio e a regra R2 tem 55% de precisão.
- A precisão *in-sample* (87%) contrasta com a BalAcc out-of-fold (64%).
- As regras servem para explicar, **não** como protocolo clínico.

**R15 — A regra "SpO₂ mínima nas 24h" foi encontrada depois de ver os dados.**
A AUC de 0,75 é exploratória e é uma hipótese a validar prospectivamente. A parte 2 do hurdle (magnitude entre os 12 positivos) não foi construída: há demasiado poucos casos.

**R16 — Não foi definido um limiar de decisão nem a matriz de custos.**
Os classificadores usam o limiar 0,5 com pesos balanceados. O recall da classe Não respiratória é 0,41–0,65 conforme o modelo, ou seja, falha 35–59% desses episódios.
Num uso clínico, o limiar teria de ser escolhido pelo custo dos erros.

**R17 — Sem validação por especialista do domínio.**
Não houve neonatologista disponível para rever os perfis e as regras. A validação fica proposta para o Projeto 2.

### E. Enunciado, reprodutibilidade e revisão

**R18 — Alinhamento com o enunciado (30% da nota: ranking dos melhores modelos entre grupos).**
O enunciado pede *length of stay* (regressão) e *pathology* (classificação). Nesta fase não modelámos o *length of stay* e a nossa classificação previa grupos.
**Resolvido a 03/12/2026:** o *length of stay* passou a ODM2 principal (`02b_regressao_length_of_stay.ipynb`) e as 6 patologias (formulação A) são a resposta direta ao ODM3; ver `05_evaluation/AASE_Modeling_Evaluation.md`.

**R19 — Reprodutibilidade.**

- As seeds estão fixas e as versões estão em `requirements.txt` (scikit-learn 1.9.1).
- Os notebooks 01–03 têm de correr antes do 04, que lê `modelos/`.
- Com outras versões das bibliotecas, os números podem variar ligeiramente.

**R20 — Erros encontrados e corrigidos na revisão de 22/11.**

- O Spearman do alvo vs cobertura estava calculado sem tratar empates (dava ρ = 0,34; o correto é 0,46).
- Um texto dizia "sinais vitais de 24h" na classificação, que usa o episódio completo.
- Um texto afirmava que o nested CV confirmava os hiperparâmetros, quando mostra o contrário.
- A diferença de MAE do Ridge entre iterações (7,02 vs 6,10) explica-se pelo corte das previsões negativas em 0 na Iteração 2.

O detalhe está em `analise_critica_e_notas_modelacao.md` §6.

---

## 7. Passagem à Fase 5 (Evaluation)

Ver [`../05_evaluation/plano_execucao_evaluation.md`](../05_evaluation/plano_execucao_evaluation.md).

1. Avaliar os resultados face aos critérios de **negócio** (CS-N1 a CS-N4), e não só aos técnicos.
2. Rever o processo: R1, R8, R9 e R10 são os pontos críticos.
3. Alinhar com o enunciado: modelar o *length of stay* e as 6 patologias (feito a 03/12/2026).
4. Próximos passos técnicos:
   - alvo de regressão normalizado pela cobertura;
   - features da janela inicial para a classificação;
   - estabilidade dos clusters por bootstrap;
   - limiar de decisão com custos clínicos.
