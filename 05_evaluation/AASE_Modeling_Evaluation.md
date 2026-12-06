# AASE — Análise de Sinais e Episódios Clínicos

**Relatório: Modeling · Evaluation**

Universidade do Minho — Escola de Engenharia
UC: Aprendizagem Automática em Sistemas Empresariais (AASE) — Grupo 2
Autores: Eduardo Dias (pg61456), Gonçalo Pinto (pg65643), Lucas Costa (pg65650), Rui Carneiro (pg63791)
2026/27 — Dezembro de 2026

> Relatório das fases 4 (Modeling) e 5 (Evaluation) do CRISP-DM, na mesma estrutura do relatório `AASE_DU_DP.md` (Business Understanding · Data Understanding · Data Preparation). As figuras estão em `figuras/` e são geradas por `05_figuras_evaluation.ipynb`.

---

## Resumo

O presente relatório documenta as fases de Modeling e Evaluation do projeto AASE – Análise de Sinais e Episódios Clínicos, desenvolvido no âmbito da unidade curricular de Aprendizagem Automática em Sistemas Empresariais segundo a metodologia CRISP-DM. Partindo dos datasets construídos na fase de Data Preparation, com 47 episódios de internamento neonatal, foram construídos e avaliados modelos para os três objetivos definidos no Business Understanding: agrupamento dos doentes em perfis fisiológicos, regressão e classificação da patologia predominante. Para alinhar com o enunciado, a regressão principal passou a ser a duração do internamento (*length of stay*, medida pelo *proxy* da duração da monitorização), prevista com as primeiras 24 horas; a carga de dessaturação futura, escolhida no Business Understanding, ficou como análise complementar.

A modelação decorreu em duas iterações. A primeira revelou que o holdout 80/20 era instável com esta dimensão de amostra e que a classificação em seis patologias não era avaliável. A segunda adotou validação cruzada repetida, validação cruzada aninhada e testes de permutação, e reformulou o alvo de classificação em grupos clínicos de patologias. Os resultados mostram dois perfis fisiológicos interpretáveis (estável e com dessaturações recorrentes, sem validação clínica de risco), uma associação exploratória e retrospetiva fraca entre perfil fisiológico e grupos de patologias (Kappa 0,26 com hiperparâmetros fixos, 0,19 em *nested CV*, p = 0,040 nominal, não significativo após correção de Bonferroni), e a impossibilidade de prever, acima de um modelo de referência, tanto a duração do internamento como a magnitude da dessaturação futura. Na classificação em seis patologias, os sinais vitais só reconhecem a Doença das Membranas Hialinas. A oxigenação, em particular a SpO₂ mínima, é a informação dominante nos três objetivos, o que a importância por permutação confirma; parte da diferença entre perfis e da discriminação respiratória acompanha, no entanto, a duração da monitorização. A fase de Evaluation conclui que o ON1 é atingido em grande parte (perfis fisiológicos identificados, validação clínica de risco pendente), o ON3 parcialmente e o ON2 não, aprova dois modelos para o sistema de Business Intelligence do Projeto 2 (com uso estritamente exploratório e retrospetivo), mantém três resultados como candidatos experimentais e propõe reformular a previsão da severidade como uma triagem binária às 24 horas.

**Palavras-chave:** CRISP-DM, prospeção de dados, neonatologia, sinais vitais, agrupamento, regressão, classificação, validação cruzada, avaliação de modelos

## Abstract

This report documents the Modeling and Evaluation phases of the AASE project – Analysis of Clinical Signs and Episodes, developed within the curricular unit of Machine Learning in Business Systems following the CRISP-DM methodology. Starting from the datasets built in the Data Preparation phase, covering 47 neonatal hospitalisation episodes, models were built and evaluated for the three objectives defined in Business Understanding: grouping patients into physiological profiles, regression and classification of the predominant pathology. To align with the assignment brief, the main regression target became the length of stay (measured by the monitoring-duration proxy), predicted from the first 24 hours; the future desaturation load chosen in Business Understanding was kept as a complementary analysis.

Modeling was carried out in two iterations. The first showed that the 80/20 holdout was unstable for this sample size and that classification into six pathologies could not be evaluated. The second adopted repeated cross-validation, nested cross-validation and permutation tests, and reformulated the classification target into clinical groups of pathologies. The results show two interpretable physiological profiles (stable and with recurrent desaturations, without clinical risk validation), a weak exploratory and retrospective association between physiological profile and pathology groups (Kappa 0.26 with fixed hyperparameters, 0.19 in nested CV, nominal p = 0.040, not significant after Bonferroni correction), and no ability to predict either the length of stay or the magnitude of future desaturation better than a baseline model. In the six-pathology classification, vital signs only recognise Hyaline Membrane Disease. Oxygenation, in particular minimum SpO₂, is the dominant information across the three objectives, as permutation importance confirms; part of the difference between profiles and of the respiratory discrimination, however, follows the length of monitoring. The Evaluation phase concludes that BO1 is largely achieved (physiological profiles identified, clinical risk validation pending), BO3 partially and BO2 not achieved, approves two models for the Business Intelligence system of Project 2 (for strictly exploratory and retrospective use), keeps three results as experimental candidates and proposes reformulating the severity prediction as a binary triage at 24 hours.

**Keywords:** CRISP-DM, data mining, neonatology, vital signs, clustering, regression, classification, cross-validation, model evaluation

---

## Abreviaturas, siglas e acrónimos

**Tabela 1 - Abreviaturas, siglas e acrónimos**

| Abreviatura / Sigla | Designação |
| --- | --- |
| AASE | Análise de Sinais e Episódios Clínicos |
| AUC | *Area Under the Curve* - área sob a curva ROC |
| BalAcc | *Balanced Accuracy* - média do recall de cada classe |
| BI | *Business Intelligence* |
| BU | *Business Understanding* |
| CMV | Citomegalovírus |
| CRISP-DM | *Cross-Industry Standard Process for Data Mining* - metodologia de referência para projetos de prospeção de dados |
| CS-DM | Critério de Sucesso de Mineração de Dados |
| CS-N | Critério de Sucesso de Negócio |
| CSV | *Comma-Separated Values* - formato de ficheiro de dados tabulares separados por delimitadores |
| CV | *Cross-Validation* - validação cruzada |
| DBP | Displasia Broncopulmonar |
| DM | *Data Mining* - prospeção de dados |
| DMH | Doença das Membranas Hialinas |
| DP | Desvio-padrão |
| DU / DP | *Data Understanding* / *Data Preparation* |
| F1-macro | Média não ponderada das pontuações F1 calculadas individualmente para cada classe |
| FC | Frequência cardíaca |
| IP | Índice de perfusão |
| kNN | *k-Nearest Neighbours* - k vizinhos mais próximos |
| LOO | *Leave-One-Out* - validação cruzada deixando um episódio de fora |
| LogReg | Regressão logística |
| MAE | *Mean Absolute Error* - erro absoluto médio |
| MAPE | *Mean Absolute Percentage Error* - erro percentual absoluto médio |
| NMAE | MAE normalizado pela média do alvo |
| ODM | Objetivo de Mineração de Dados |
| ON | Objetivo de Negócio |
| PCA (patologia) | Persistência do Canal Arterial |
| PR | *Precision-Recall* |
| R² | Coeficiente de determinação |
| RF | *Random Forest* - floresta aleatória |
| RMSE | *Root Mean Squared Error* - raiz do erro quadrático médio |
| ROC | *Receiver Operating Characteristic* |
| SpO₂ | Saturação periférica de oxigénio |

## Glossário

**Tabela 2 - Glossário**

| Termo | Definição |
| --- | --- |
| Carga de dessaturação futura | Soma dos défices de SpO₂ inferiores a 90% registados a partir das 24 horas após o início da monitorização válida do episódio. Constitui a variável-alvo do modelo de regressão. A unidade corresponde à soma de pontos percentuais de défice por registo. |
| Fuga de informação (*data leakage*) | Utilização, durante a preparação ou avaliação de um modelo, de informação que não estaria legitimamente disponível no momento em que a previsão deveria ser realizada, podendo produzir resultados excessivamente otimistas. |
| Kappa de Cohen | Medida de concordância entre a classe prevista e a real que desconta a concordância esperada ao acaso. Vale 0 para um classificador que não acrescenta nada face ao acaso e 1 para concordância perfeita; entre 0,21 e 0,40 considera-se "razoável". |
| Modelo de referência (*baseline*) | Modelo simples utilizado como termo de comparação para avaliar se um modelo mais complexo acrescenta valor preditivo. |
| Modelo em duas partes (*hurdle*) | Modelo que separa a previsão em duas etapas: primeiro, se o evento ocorre (parte 1); depois, a sua magnitude quando ocorre (parte 2). |
| *Nested cross-validation* | Validação cruzada aninhada: um ciclo interno escolhe os hiperparâmetros e um ciclo externo, com dados nunca usados nessa escolha, mede o desempenho. Evita o otimismo de afinar e avaliar nos mesmos dados. |
| Otimismo de seleção | Sobrestimação do desempenho que resulta de testar muitas configurações e reportar a melhor. |
| Patologia predominante | Diagnóstico com maior número de dias registados no episódio; em caso de empate, o primeiro por ordem alfabética. |
| Perfil fisiológico | Conjunto de características derivadas dos sinais vitais de um episódio, utilizado para descrever padrões fisiológicos. |
| Silhueta | Medida de qualidade de um agrupamento, entre −1 e 1, que compara a proximidade de cada episódio ao seu grupo com a proximidade ao grupo vizinho. |
| Teste de permutação | Teste de significância que repete a avaliação com a variável-alvo baralhada, para estimar a probabilidade de obter o desempenho observado só por acaso. |
| Validação cruzada | Procedimento de avaliação em que os dados são divididos repetidamente em conjuntos de treino e de teste, permitindo estimar o desempenho do modelo em observações não utilizadas no respetivo treino. |
| Zero-inflated | Distribuição com uma proporção de zeros muito superior à esperada pelo restante da distribuição. |

---

## 1. Introdução

### 1.1 CRISP-DM

O CRISP-DM organiza um projeto de prospeção de dados em seis fases iterativas. Este relatório cobre as fases 4 e 5, que se apoiam nos resultados das três fases anteriores, documentadas no relatório de Business Understanding, Data Understanding e Data Preparation.

**Fase 4: Modeling**

Selecionar as técnicas de modelação adequadas a cada objetivo, definir um plano de teste antes de construir os modelos, construí-los com parâmetros justificados e avaliá-los tecnicamente face aos critérios de sucesso de mineração de dados (CS-DM). É frequente regressar à Data Preparation durante esta fase, quando a modelação revela que os dados precisam de outra formulação.

**Fase 5: Evaluation**

Verificar se os resultados respondem às perguntas de negócio originais, face aos critérios de sucesso de negócio (CS-N1 a CS-N4). Inclui a revisão de todo o processo seguido e uma decisão explícita sobre como prosseguir: avançar para o Deployment, repetir uma fase anterior ou iniciar um novo ciclo.

### 1.2 Enquadramento do Projeto

O projeto analisa registos de internamento neonatal de janeiro a abril de 2024: sinais vitais horários (SpO₂, frequência cardíaca, índice de perfusão) e patologias diárias. Após a Data Preparation, os dados correspondem a 47 episódios com sinais vitais válidos, 39 dos quais com patologia registada e 40 elegíveis para a regressão (com registos suficientes nas primeiras 24 horas e depois delas). A Tabela 3 recorda os objetivos e critérios definidos no Business Understanding, que servem de referência a todo este relatório.

**Tabela 3 - Objetivos de negócio, objetivos de mineração de dados, critérios de sucesso e dados de cada objetivo**

| ON | ODM | Critério de sucesso técnico (CS-DM, conservador / ambicioso) | Dados |
| --- | --- | --- | --- |
| ON1 - Identificar perfis fisiológicos distintos | ODM1 - Agrupamento | Silhueta > 0,20 / > 0,40 com grupos validados clinicamente | `dataset_final.csv`, 47 episódios |
| ON2 - Antecipar o percurso clínico (enunciado: *length of stay*) | **ODM2 (principal)** - Regressão da duração do internamento com as primeiras 24 horas | Mesma regra do CS-DM2: MAE ≤ 0,90 × baseline e R² > 0,15 / MAE ≤ 0,75 × baseline e R² > 0,35 | `dataset_los_24h.csv`, 40 episódios |
| ON2 - Antecipar a severidade do percurso clínico (BU) | ODM2 (complementar) - Regressão da carga de dessaturação futura | MAE ≤ 0,90 × baseline e R² > 0,15 / MAE ≤ 0,75 × baseline e R² > 0,35 | `dataset_regressao_24h.csv`, 40 episódios |
| ON3 - Apoiar o diagnóstico diferencial | ODM3 - Classificação da patologia predominante | F1-macro > 0,35 e BalAcc > 45% / F1-macro > 0,55 e BalAcc > 60% | `dataset_final.csv`, 39 episódios |

**Alinhamento com o enunciado.** O enunciado pede *"Regression: predict length of stay"* e *"Classification: predict pathology"*. O BU entregue escolheu outro alvo de regressão (a carga de dessaturação futura) e a Iteração 2 agrupou as patologias. Para que o projeto responda às perguntas do enunciado, este relatório trata a **duração do internamento** como ODM2 principal e a **classificação nas 6 patologias** (formulação A) como resposta direta ao ODM3. A carga de dessaturação e os grupos de patologias (formulações C e D) mantêm-se como análises complementares, porque foram o que o BU planeou e porque explicam os resultados. O BU não definiu um critério para a duração do internamento; aplica-se a mesma regra do CS-DM2, fixada antes de correr os modelos.

Os critérios de sucesso de negócio são: **CS-N1**, subgrupos clinicamente interpretáveis e distinguíveis; **CS-N2**, estimativa quantitativa da carga de dessaturação futura; **CS-N2b**, estimativa quantitativa da duração do internamento a partir das primeiras 24 horas (por exemplo, para planear camas); **CS-N3**, discriminação entre patologias superior à prevalência histórica; **CS-N4**, resultados em linguagem acessível a profissionais de saúde.

### 1.3 Estrutura

O presente documento está organizado em cinco capítulos e três anexos.

**Capítulo 1 – Introdução:** enquadra as fases de Modeling e Evaluation no CRISP-DM e recorda os objetivos e critérios definidos nas fases anteriores.

**Capítulo 2 – Modeling:** a Secção 2.1 apresenta as técnicas de modelação, os pressupostos verificados nos dados e as técnicas excluídas. A Secção 2.2 descreve o plano de teste e a prevenção de fuga de informação. A Secção 2.3 apresenta os parâmetros, a reformulação do alvo de classificação, os modelos produzidos e a sua descrição. A Secção 2.4 avalia os modelos (comparação de métodos dentro de cada objetivo, estimativa conservadora, critérios CS-DM, passagem entre iterações, ressalvas e explicabilidade). A Secção 2.5 regista as alterações às fases anteriores motivadas pela modelação. A Secção 2.6 sintetiza esta fase.

**Capítulo 3 – Evaluation:** a Secção 3.1 avalia os resultados face aos critérios de negócio, interpreta-os clinicamente, identifica os modelos aprovados, as outras descobertas e os novos objetivos. A Secção 3.2 revê o processo seguido e inclui a errata ao relatório das fases anteriores. A Secção 3.3 apresenta as ações possíveis e a decisão sobre como prosseguir. A Secção 3.4 sintetiza esta fase.

**Capítulo 4 – Conclusão:** reúne os principais resultados das duas fases.

**Capítulo 5 – Próximos Passos:** apresenta as atividades previstas para o Deployment (Projeto 2).

**Anexo A:** resumo dos resultados para a equipa de neonatologia, em linguagem clínica (CS-N4).

**Anexo B:** comparação dos protocolos de validação (LOO, holdout 80/20 e K-Fold) que fundamenta o plano de teste.

**Anexo C:** classificação multi-rótulo e explicações locais por episódio (SHAP).

---

## 2. Modeling

A fase de Modeling decorreu em **duas iterações**, como prevê o carácter cíclico do CRISP-DM:

- **Iteração 1 (04/11/2026):** aplicou diretamente a formulação do Business Understanding: 6 classes de patologia, divisão holdout 80/20 e 14 a 16 features por episódio. Falhou os critérios CS-DM2 e CS-DM3 e revelou problemas metodológicos de avaliação.
- **Iteração 2 (22/11/2026):** corrigiu esses problemas com base nos materiais das aulas (*Precision ML Flow*, *Taxonomia da Confiança*, *Guia de Feature Engineering*) e incluiu um **regresso à Data Preparation** para reformular o alvo de classificação.
- **Alinhamento com o enunciado (03/12/2026):** a duração do internamento passou a ODM2 principal, com um novo regresso ao Business Understanding e à Data Preparation.

As alterações às fases anteriores estão reunidas na secção 2.5.

Salvo indicação em contrário, os resultados apresentados neste capítulo são os da Iteração 2. A passagem entre iterações é documentada na secção 2.4.4.

### 2.1 Selecionar Técnicas de Modelação

#### 2.1.1 Técnicas de Modelação

A seleção partiu do universo de técnicas lecionadas e foi restringida por duas condições do problema: a **dimensão muito reduzida da amostra** (39 a 47 episódios) e a necessidade de **interpretabilidade clínica** (CS-N4). Para cada objetivo foi escolhida uma técnica principal e técnicas de comparação, todas confrontadas com um modelo de referência (*baseline*).

**Tabela 4 - Técnicas de modelação por objetivo de mineração de dados**

| ODM | Técnicas | Justificação |
| --- | --- | --- |
| ODM1 - Agrupamento | **k-Means** (principal); **Ward** (confirmação) | O k-Means é o algoritmo previsto no BU. O agrupamento hierárquico de Ward confirma a partição por outro princípio e sem inicialização aleatória. |
| ODM2 (principal) - Regressão da *length of stay* | Baseline mediana; Ridge (com e sem `log1p`); Poisson; kNN; Árvore de regressão; **Random Forest** | As mesmas famílias da regressão da carga, para as duas regressões serem comparáveis. O `log1p` corrige a assimetria do alvo (1,2 → 0,1). |
| ODM2 (complementar) - Regressão da carga | Baseline mediana; OLS; **Ridge** (com `log1p` do alvo); Poisson; Árvore de regressão; Random Forest | O Ridge controla a colinearidade (10 pares de features com \|r\| > 0,8). O Poisson respeita um alvo não negativo. Os modelos de árvore captam relações não lineares. |
| ODM3 - Classificação | Baseline maioritária; **kNN**; **Árvore de decisão**; Naive Bayes; Regressão logística; **Random Forest** | A árvore produz regras legíveis (CS-N4). O kNN é não paramétrico. O Random Forest é robusto com poucas observações e mede a importância das variáveis. |

#### 2.1.2 Pressupostos de Modelação

Os pressupostos de cada técnica foram verificados nos dados, e não apenas assumidos. A Tabela 5 resume a verificação e a consequência para a modelação.

**Tabela 5 - Pressupostos das técnicas e verificação nos dados**

| Técnica | Pressuposto | Verificação nos dados | Consequência |
| --- | --- | --- | --- |
| kNN, k-Means, Ridge, LogReg | Variáveis na mesma escala | DP de 0,23 (perfusão) a 10,9 (FC) | Normalização Z-score ajustada dentro de cada fold |
| Naive Bayes | Independência condicional e normalidade | `sat_o2_min` e `sat_o2_std` com r = −0,88; `desat_pct` e `sat_o2_std` não normais (Shapiro p < 0,05) | Pressuposto violado; usado só como referência |
| OLS / Ridge | Linearidade; resíduos aproximadamente normais | Alvo com 70% de zeros e assimetria 5,3 (2,6 após `log1p`) | OLS descartado; Ridge com transformação `log1p` do alvo |
| Poisson | Média ≈ variância | Média 3,45 vs variância 191 | Sobredispersão; testado mas fora do pressuposto |
| Stratified K-Fold | Pelo menos K episódios em cada classe | 6 classes: mínimo 1; formulação C: mínimo 7; formulação D: mínimo 14 | Só viável após o agrupamento das patologias (secção 2.3.2) |

#### 2.1.3 Técnicas Excluídas

Algumas técnicas foram excluídas deliberadamente:

- **Redes neuronais (MLP) como modelo final:** teriam mais parâmetros do que episódios e não são interpretáveis. Foram testadas apenas como comparação (uma camada de 8 neurónios, α = 1, sem afinação; Tabelas 13 e 15), por serem usadas nas demos das aulas, e ficam atrás do melhor modelo em todos os problemas.
- **SMOTE:** criaria doentes sintéticos a partir de 1 ou 2 casos reais. Em vez disso, usou-se `class_weight="balanced"`.
- **PCA como entrada dos modelos:** perderia a leitura clínica das variáveis. Foi usada apenas para descrever a variância.
- **SVM e Gradient Boosting:** sem vantagem esperada com esta dimensão de amostra.
- **OLS como modelo final:** R² = −1,10 em LOO.

### 2.2 Gerar o Plano de Teste

#### 2.2.1 Estratégia de Validação

O plano de teste foi definido por objetivo, de acordo com o tipo de problema e a dimensão de cada conjunto de dados.

**Tabela 6 - Plano de teste por objetivo de mineração de dados**

| ODM | Protocolo de validação | Métrica principal | Teste contra o acaso |
| --- | --- | --- | --- |
| ODM1 | Silhueta, Davies-Bouldin e método do cotovelo para k = 2 a 10; validação externa por cruzamento perfil × grupo de patologia | Silhueta | Teste exato de Fisher |
| ODM2 (principal, *length of stay*) | **Stratified 5-Fold × 10 repetições**, estratificado por tercis da duração; holdout 80/20 e LOO só como comparação | MAE em dias (+ RMSE, NMAE, MAPE, R²) | Baseline mediana, *nested CV* e teste de permutação |
| ODM2 (complementar, carga) | **Stratified 5-Fold × 10 repetições** (seeds 0 a 9), estratificado por "carga futura > 0"; R² calculado sobre as previsões out-of-fold agregadas, conforme definido no Business Understanding (relatório DU/DP, secção 2.3.2). LOO calculado apenas como verificação (Anexo B) | MAE (+ RMSE, NMAE, R²) | Comparação com a baseline mediana |
| ODM3 | **Stratified 5-Fold × 10 repetições** (seeds 0 a 9); LOO apenas para a formulação com 6 classes | **Kappa de Cohen** (+ BalAcc, F1-macro, AUC; na formulação D, sensibilidade da classe respiratória) | Teste de permutação (300 permutações) |
| Todos | **Nested CV**: ciclo interno 4/5-Fold escolhe os hiperparâmetros; ciclo externo (Stratified 5-Fold) avalia | Igual à principal | — |

**Erro crítico.** Na formulação D, o erro mais grave é não identificar um episódio respiratório (falso negativo), porque levaria a menor vigilância da oxigenação. Por isso, além do Kappa, reporta-se a **sensibilidade da classe respiratória**, e o limiar de decisão é escolhido sobre as probabilidades out-of-fold de forma a garantir uma sensibilidade mínima de 80% (secção 2.4.1).

**Métricas das regressões.** Na carga de dessaturação, o erro perigoso é subestimar o EP026, o que apontaria para o RMSE. Mantém-se o MAE como métrica principal porque o RMSE (≈ 14) é dominado por um único episódio (EP026, 62% da carga) e não permitiria comparar modelos no resto da amostra; o RMSE é reportado como complementar. Na duração do internamento acrescenta-se o **MAPE**, que está bem definido porque `los_dias` é sempre maior do que zero e é mais fácil de comunicar ao serviço; na carga não se usa, porque 70% dos episódios têm alvo igual a zero.

#### 2.2.2 Abandono do Holdout 80/20

Na Iteração 1, a avaliação principal usava uma única divisão holdout 80/20. Para medir a fiabilidade desta estratégia, o holdout foi repetido em 500 divisões aleatórias do conjunto de regressão.

O MAE da própria baseline variou entre **0,03 e 12,5** (percentis 5 e 95). Em 45% das divisões ficou abaixo de 1, porque o conjunto de teste não incluía nenhum episódio com carga elevada. Com validação cruzada (Stratified 5-Fold ou LOO), o valor é 3,45. Com cerca de 40 episódios, uma única divisão mede sobretudo a sorte da divisão e não o modelo. Por isso, o holdout foi substituído por validação cruzada estratificada repetida (Figura 1).

![Figura 1 - Instabilidade do holdout 80/20](figuras/fig01_holdout_instavel.png)

**Figura 1 - Distribuição do MAE da baseline em 500 divisões holdout 80/20 do conjunto de regressão, face ao valor em validação cruzada (Stratified 5-Fold × 10 = LOO = 3,45)**

#### 2.2.3 Escolha do Protocolo: Stratified 5-Fold em vez de LOO

Numa primeira versão da Iteração 2, a regressão usava **Leave-One-Out (LOO)** como protocolo principal, por usar 39 dos 40 episódios em cada treino. O LOO treina, porém, um modelo por episódio, e os slides das aulas (*Precision ML Flow*, "Espectro viés-variância na escolha do K") classificam-no como de "custo computacional massivo", recomendando **K = 5 a 10** como "padrão da indústria" e reservando o holdout para cenários de *Big Data*.

Para escolher o protocolo com base em evidência, e não pelo resultado mais favorável, **comparámos seis protocolos** (LOO, holdout 80/20 simples e estratificado, 5-Fold simples e estratificado, e 10-Fold estratificado), com 100 repetições cada, nos mesmos modelos. O critério de escolha foi a **estabilidade da estimativa face ao custo** (Anexo B, Tabela 32 e Figura 17):

- O **Stratified 5-Fold** dá o mesmo MAE do que o LOO (Ridge + `log1p`: 3,80 vs 3,79), com dispersão mínima entre repetições (P5–P95 de 3,66 a 3,98), e é **8 vezes mais barato** (0,8 s vs 6,2 s por avaliação do Random Forest).
- O **holdout 80/20**, mesmo estratificado, inverte a conclusão do ODM2 (o Ridge pareceria bater a baseline) em 4% a 15% das divisões.
- A **estratificação por "carga futura > 0"** é necessária: sem ela, algumas divisões deixam o treino quase sem episódios positivos e a inversa do `log1p` produz previsões absurdas.

O Stratified 5-Fold × 10 passou por isso a ser o protocolo principal da regressão, igual ao da classificação. O LOO mantém-se como coluna de verificação; a mudança não altera nenhuma conclusão.

#### 2.2.4 Prevenção de Fuga de Informação e de Otimismo

Foram aplicadas três salvaguardas:

- **Sem fuga entre treino e teste:** a normalização, a imputação e a transformação `log1p` são ajustadas dentro de cada fold, através de *pipelines* `scikit-learn`.
- **Sem fuga temporal na regressão:** os preditores usam apenas a janela das primeiras 24 horas e o alvo apenas a janela posterior, o que é verificado por asserções automáticas.
- **Controlo do otimismo de seleção:** a *nested CV* separa a escolha dos hiperparâmetros da avaliação, e o teste de permutação compara o desempenho com o que se obteria ao acaso.

### 2.3 Construir os Modelos

#### 2.3.1 Definição de Parâmetros

**Tabela 7 - Parâmetros dos modelos selecionados e respetiva justificação**

| Modelo | Parâmetros | Justificação |
| --- | --- | --- |
| k-Means | k = 2, `n_init=20`, `random_state=12345` | k escolhido pela silhueta entre 2 e 10; 20 inicializações evitam mínimos locais |
| Random Forest + `log1p` (duração do internamento) | 300 árvores; `max_depth=3`; `min_samples_leaf=3`; `log1p` do alvo | Os mesmos valores do RF da carga, fixados a priori; árvores rasas limitam o sobreajuste com 40 episódios |
| Ridge + `log1p` | λ = 10; `TransformedTargetRegressor(log1p, expm1)`; previsões limitadas a ≥ 0 | Colinearidade entre features; assimetria do alvo |
| Regressão logística (parte 1 do modelo em duas partes) | C = 0,5; `class_weight="balanced"`; 5 features | 12 episódios positivos contra 28 negativos |
| kNN (formulações A e C) | k = 5; Z-score | Suaviza o ruído. Na formulação C a classe mais pequena tem 7 episódios; na A há classes com 1 ou 2 episódios, que o kNN com k = 5 não consegue prever, o que contribui para a A não ser aprovada |
| Árvore de decisão (formulação D) | `max_depth=3`; `class_weight="balanced"` | No máximo 8 regras legíveis; limita o sobreajuste |
| Random Forest (formulação D) | 300 árvores; `max_depth=4`; `class_weight="balanced"` | Importâncias estáveis; profundidade limitada pela dimensão da amostra |

Na Iteração 2, as features foram reduzidas por **critério clínico**, fixado antes de correr os modelos:

- **Agrupamento e classificação (6 features):** `sat_o2_mean`, `sat_o2_min`, `sat_o2_std`, `desat_pct`, `puls_rate_mean`, `perfusion_mean`.
- **Regressões (só primeiras 24 horas):** foram comparados dois conjuntos, o clínico de 5 features (`sat_o2_mean`, `sat_o2_min`, `sat_o2_std`, `carga_desat_janela`, `puls_rate_mean`) e o completo de 16 (Tabelas 13 e 14). Os modelos guardados para a duração (`reg_los_rf`) e para a carga (`reg_ridge_log1p`) usam as 16; a regressão logística do modelo em duas partes usa as 5.

A seleção combina um filtro por conhecimento do domínio com um método *filter* (exclusão de pares com |r| > 0,8); o Ridge e o Random Forest fazem ainda seleção *embedded* (regularização e importância das variáveis).

#### 2.3.2 Reformulação do Alvo de Classificação

A Iteração 1 confirmou o risco já identificado no Business Understanding (risco R1) e na Data Preparation (relatório DU/DP, Figura 9): com 6 classes, três delas com 1 ou 2 episódios, o modelo não consegue aprender essas classes nem ser avaliado nelas. No split 80/20, Anemia, DBP e Persistência do Canal Arterial não aparecem no conjunto de teste.

Aplicou-se por isso a contingência prevista no BU: **agrupar as patologias por critério clínico**. Este passo constitui um regresso à fase de Data Preparation.

**Tabela 8 - Formulações do alvo de classificação**

| Formulação | Classes | Episódios por classe |
| --- | --- | --- |
| A (original) | 6 patologias | DMH 24 · Icterícia 7 · CMV 4 · Anemia 2 · DBP 1 · PCA 1 |
| C | 3 grupos | Respiratória (DMH + DBP) 25 · Icterícia 7 · Outras (CMV + Anemia + PCA) 7 |
| D | 2 grupos | Respiratória 25 · Não respiratória 14 |

O agrupamento tem uma justificação estatística (classes avaliáveis) e outra clínica: os preditores disponíveis (SpO₂, FC, perfusão) só podem plausivelmente distinguir doença respiratória, e a DBP é uma complicação da prematuridade e da DMH. Tem também consequências que são assumidas:

- O ODM3 passa de "prever a patologia" para "**distinguir grupos de patologia**". É uma revisão do objetivo.
- O agrupamento foi fixado antes de correr a Iteração 2, mas depois de ver a Iteração 1 falhar.
- A classe "Outras" junta doenças sem relação fisiológica entre si, pelo que o desempenho na formulação C reflete sobretudo a separação Respiratória vs restantes.
- A formulação A **não foi abandonada**: é a resposta direta ao enunciado e é reportada na secção 2.4.1, com LOO (as classes com 1 episódio impedem o Stratified 5-Fold) e com um modelo fixado a priori (kNN k = 5, o mesmo tipo do modelo aprovado na formulação C).

#### 2.3.3 Modelos Produzidos

Os modelos selecionados foram treinados com todos os episódios disponíveis e guardados para reutilização no Projeto 2 (BI). Cada modelo tem um ficheiro `.joblib` e um ficheiro `.json` de metadados (features, classes, métricas de validação, versão do `scikit-learn`).

**Tabela 9 - Modelos guardados em `04_modeling/modelos/`**

| Ficheiro | Tarefa | Episódios de treino |
| --- | --- | --- |
| `clu_kmeans_k2` | Agrupamento | 47 |
| `reg_los_rf` | Regressão da duração do internamento, ODM2 principal (não aprovado) | 40 |
| `cls_A_knn5` | Classificação, formulação A: 6 patologias (não aprovado) | 39 |
| `cls_C_knn5` | Classificação, formulação C | 39 |
| `cls_D_rf` | Classificação, formulação D | 39 |
| `cls_D_arvore` | Classificação, formulação D (regras) | 39 |
| `reg_hurdle_parte1_logreg` | Ocorrência de dessaturação futura (parte 1 do modelo em duas partes) | 40 |
| `reg_ridge_log1p` | Regressão da carga de dessaturação futura (não aprovado) | 40 |

#### 2.3.4 Descrição dos Modelos

**Agrupamento (ODM1).**
O k-Means com k = 2 separa um **perfil estável** (36 episódios) de um **perfil com dessaturações** (11 episódios). A silhueta por episódio (Figura 2) mostra que, com k = 2, nenhum episódio fica mal encaixado no seu grupo. Com k = 3 ou 4, o grupo estável é partido ao longo de um contínuo de SpO₂ mínima e surgem episódios com silhueta negativa.

![Figura 2 - Silhueta por episódio para k = 2, 3 e 4](figuras/fig02_silhueta_por_k.png)

**Figura 2 - Silhueta de cada episódio para k = 2, 3 e 4 (k-Means, 6 features)**

**Tabela 10 - Perfis fisiológicos obtidos pelo k-Means (centroides)**

| Variável | Perfil estável (n = 36) | Perfil com dessaturações (n = 11) |
| --- | --- | --- |
| SpO₂ média (%) | 96,7 | 94,8 |
| SpO₂ mínima (%) | 92,4 | 87,2 |
| Variabilidade da SpO₂ (DP) | 1,43 | 2,21 |
| % de horas com SpO₂ < 90% | 0,04 | 2,52 |
| FC média (bpm) | 139 | 151 |
| Perfusão média | 1,21 | 1,18 |

![Figura 3 - Perfis e grupo de patologia](figuras/fig03_perfis_dispersao.png)

**Figura 3 - Episódios por SpO₂ mínima e FC média, com o perfil (cor) e o grupo de patologia (forma)**

**Regressão da duração do internamento (ODM2 principal).**
A duração varia entre 1,2 e 35,4 dias (mediana 6,9). Nenhum preditor das primeiras 24 horas tem uma correlação de Spearman superior a 0,3 com ela; o mais associado é a perfusão média (ρ = −0,28, p = 0,08). O melhor modelo, um Random Forest com `log1p` e os 16 preditores, prevê quase sempre entre 5 e 10 dias, à volta da mediana, e não acompanha os internamentos longos (Figura 4, à esquerda). As variáveis que o RF mais usa são as de perfusão (Figura 4, à direita), mas o efeito é fraco.

![Figura 4 - Duração do internamento: real vs previsto e importância das variáveis](figuras/fig16_length_of_stay.png)

**Figura 4 - Duração do internamento (out-of-fold, média das 10 repetições do Stratified 5-Fold): real vs prevista pelo Random Forest e pela baseline (esquerda) e importância das variáveis das primeiras 24 horas (direita)**

**Regressão da carga de dessaturação (ODM2 complementar).**
O Ridge com `log1p` produz previsões quase sempre próximas de zero e não acompanha os episódios com carga elevada; o EP026, com a carga mais alta, é fortemente subestimado (Figura 5, à esquerda). Como resultado complementar, a parte 1 de um modelo em duas partes (*hurdle*) prevê apenas **se** haverá dessaturação futura: a regressão logística obtém AUC 0,64 em validação cruzada (Stratified 5-Fold × 10), enquanto a regra univariada exploratória "SpO₂ mínima nas primeiras 24 horas" obtém AUC 0,75 *in-sample* sobre os 40 episódios (sem validação cruzada, não diretamente comparável à AUC em CV; Figura 5, à direita). A parte 2 (magnitude entre os 12 casos positivos) não foi construída, por haver demasiado poucos casos.

![Figura 5 - Regressão: real vs previsto e ocorrência de dessaturação futura](figuras/fig04_regressao_loo.png)

**Figura 5 - Regressão (out-of-fold, média das 10 repetições do Stratified 5-Fold): carga real vs prevista (esquerda) e curvas ROC da ocorrência de dessaturação futura (direita)**

**Classificação (ODM3).**
A árvore de decisão da formulação D, treinada com os 39 episódios, produz as regras da Tabela 11. A raiz, `SpO₂ mínima ≤ 93,98%`, é a mesma em 74% dos folds; os ramos de FC e perfusão abaixo dela não são estáveis.

**Tabela 11 - Regras da árvore de decisão (formulação D; precisão *in-sample*)**

| # | Regra | Classe prevista | Episódios | Precisão |
| --- | --- | --- | --- | --- |
| R1 | SpO₂ mín. ≤ 93,98 E FC > 143,2 E FC ≤ 161,9 | Respiratória | 14 | 100% |
| R2 | SpO₂ mín. ≤ 93,98 E FC ≤ 143,2 E perfusão > 1,10 | Não respiratória | 11 | 55% |
| R3 | SpO₂ mín. > 93,98 E perfusão ≤ 1,26 | Não respiratória | 7 | 100% |
| R4 | SpO₂ mín. ≤ 93,98 E FC ≤ 143,2 E perfusão ≤ 1,10 | Respiratória | 5 | 100% |
| R5 | SpO₂ mín. ≤ 93,98 E FC > 161,9 | Não respiratória | 1 | 100% |
| R6 | SpO₂ mín. > 93,98 E perfusão > 1,26 | Respiratória | 1 | 100% |

![Figura 6 - Cobertura e precisão das regras da árvore](figuras/fig05_regras_arvore.png)

**Figura 6 - Cobertura (% de episódios) e precisão *in-sample* de cada regra da árvore de decisão (formulação D)**

A importância das variáveis no Random Forest (por impureza; a importância por permutação está na secção 2.4.6) confirma o mesmo padrão: `sat_o2_min` 0,22 · `sat_o2_std` 0,21 · `puls_rate_mean` 0,20 · `sat_o2_mean` 0,16 · `perfusion_mean` 0,13 · `desat_pct` 0,08.

**Padrão transversal:** a **oxigenação** (SpO₂ mínima e variabilidade da SpO₂) é a informação dominante nos três objetivos.

### 2.4 Avaliar os Modelos

#### 2.4.1 Comparação de Métodos dentro de cada Objetivo

**Regra de comparação.** Só se comparam métodos que resolvem o mesmo problema com as mesmas regras: o mesmo alvo, a mesma formulação, a mesma métrica e o mesmo protocolo de validação. Modelos de objetivos diferentes não se comparam entre si, porque a silhueta, o MAE em dias, o MAE da carga e o Kappa medem coisas diferentes. Também não se comparam as formulações A, C e D da classificação: têm 6, 3 e 2 classes, logo outro nível de acaso, e a formulação A usa LOO em vez de Stratified 5-Fold × 10. Cada objetivo é avaliado contra a sua própria baseline e o seu próprio critério.

A Figura 7 mostra a comparação dos métodos testados em cada problema, pela respetiva métrica principal, com um painel independente por problema. As Tabelas 12 a 15 resumem os primeiros lugares de cada comparação.

![Figura 7 - Comparação de métodos dentro de cada objetivo](figuras/fig06_comparacao_metodos.png)

**Figura 7 - Comparação de métodos dentro de cada objetivo de mineração de dados, um painel por problema: silhueta (ODM1), MAE em dias da duração do internamento (ODM2 principal), MAE da carga de dessaturação (ODM2 complementar) e Kappa de Cohen nas formulações A (LOO), C e D (Stratified 5-Fold × 10) do ODM3, com a baseline e os limiares CS-DM de cada problema. Os painéis não se comparam entre si**

**Tabela 12 - Comparação de métodos de agrupamento (ODM1), 6 features**

| # | Modelo | Silhueta |
| --- | --- | --- |
| 1 | k-Means k = 2 | **0,355** |
| 2 | Ward k = 2 | 0,353 |
| 3 | k-Means k = 4 | 0,244 |
| 4 | k-Means k = 3 | 0,240 |

**Tabela 13 - Comparação de métodos na regressão da duração do internamento (ODM2 principal), MAE em dias, Stratified 5-Fold × 10**

| # | Modelo | MAE (dias) | MAPE | R² |
| --- | --- | --- | --- | --- |
| 1 | Random Forest + `log1p` (16 features) | **6,30** | 115% | −0,121 |
| 2 | **Baseline (mediana = 6,9 dias)** | 6,35 | 101% | −0,129 |
| 3 | Random Forest + `log1p` (5 features) | 6,48 | 115% | −0,184 |
| 4 | Árvore d = 2 + `log1p` (16 features) | 7,01 | 141% | −0,275 |
| … | MLP (8 neurónios) + `log1p` (16 features) | 8,99 | 190% | −1,956 |
| … | Poisson (16 features) | 9,64 | 258% | −10,170 |

O melhor modelo fica 1% abaixo da baseline, longe do critério (MAE ≤ 5,72). Pelo MAPE, nenhum modelo bate a baseline: os internamentos curtos (mínimo 1,2 dias) recebem previsões de vários dias e o erro relativo ultrapassa 100%. Com outros protocolos a conclusão é a mesma: LOO 6,44 vs 6,48; holdout 80/20 (seed 42) 8,65 vs 8,79, mas em 41% de 100 divisões 80/20 o modelo fica pior do que a baseline.

**Tabela 14 - Comparação de métodos na regressão da carga de dessaturação (ODM2 complementar), MAE em Stratified 5-Fold × 10 (com o LOO como verificação)**

| # | Modelo | MAE | R² | MAE em LOO |
| --- | --- | --- | --- | --- |
| 1 | **Baseline (mediana = 0)** | **3,452** | −0,062 | 3,452 |
| 2 | Ridge + `log1p` (16 features) | 3,802 | −0,039 | 3,751 |
| 3 | Ridge + `log1p` (5 features) | 3,802 | −0,043 | 3,790 |
| 4 | Random Forest + `log1p` (5 features) | 3,850 | −0,052 | 3,846 |
| … | Ridge sem `log1p` (16 features) | 5,987 | −0,064 | 6,104 |

**Tabela 15 - Comparação de métodos na classificação (ODM3), formulações C e D, Kappa em Stratified 5-Fold × 10, 6 features (duas comparações independentes)**

*Formulação C (3 grupos de patologia)*

| # | Método | Kappa |
| --- | --- | --- |
| 1 | **kNN k = 5** | **+0,261** |
| 2 | MLP (8 neurónios) | +0,200 |
| 3 | Random Forest | +0,162 |
| 4 | Árvore d = 3 | +0,112 |
| — | Baseline maioritária | 0,000 |

*Formulação D (respiratória vs não respiratória)*

| # | Método | Kappa | AUC |
| --- | --- | --- | --- |
| 1 | **Random Forest** | **+0,303** | 0,639 |
| 2 | kNN k = 5 | +0,268 | 0,654 |
| 3 | Árvore d = 3 | +0,260 | 0,678 |
| 4 | MLP (8 neurónios) | +0,102 | 0,602 |
| — | Baseline maioritária | 0,000 | 0,500 |
| — | Só `n_registos` (sem modelo) | — | 0,65 |

Os valores de C e D não se comparam entre si: com 2 classes, o acaso e a dificuldade do problema são diferentes dos de 3 classes. A segunda baseline da formulação D usa só o número de registos do episódio; é calculada na amostra completa, sem validação cruzada, e por isso está ligeiramente favorecida face ao AUC do Random Forest (secção 2.4.5).

**Limiar de decisão da formulação D.** Com o limiar 0,5, o Random Forest tem sensibilidade de 75% para a classe respiratória e especificidade de 55% (média das 10 repetições, probabilidades out-of-fold). O maior limiar que garante uma sensibilidade média de pelo menos 80% (secção 2.2.1) é **0,47**: sensibilidade **81%** e especificidade **51%**. Para não falhar episódios respiratórios, o modelo passa a classificar como respiratória cerca de metade dos não respiratórios. O limiar foi escolhido nos mesmos dados em que é avaliado e terá de ser confirmado com dados novos.

As linhas do MLP vêm de `05_evaluation/07_comparacoes_adicionais.ipynb`, com o mesmo protocolo e as mesmas features.

**Formulação A (6 patologias, resposta direta ao enunciado), LOO, 6 features.** O kNN k = 5, fixado a priori, é o único modelo acima da baseline: Kappa **+0,17**, BalAcc 0,21 (baseline 0,17), F1-macro 0,20. O teste de permutação (300) dá p = 0,04, mas o recall por patologia mostra de onde vem o sinal: DMH 96%, icterícia 29%, e 0% para CMV, anemia, DBP e PCA. Os restantes modelos ficam com Kappa entre −0,09 e −0,01. É este resultado que justifica os grupos C e D: com 1 a 4 episódios por classe, 4 das 6 patologias não são aprendíveis com estes dados. Uma formulação alternativa, multi-rótulo (um classificador binário por patologia presente no episódio), também não tem sinal (Anexo C).

As matrizes de confusão (Figura 8) mostram onde os classificadores erram: na formulação D, cerca de 6 em cada 14 episódios não respiratórios são classificados como respiratórios. As curvas ROC, Precision-Recall e de ganho cumulativo da formulação D (Figura 9) ficam acima do acaso, mas com margem modesta.

![Figura 8 - Matrizes de confusão](figuras/fig07_matrizes_confusao.png)

**Figura 8 - Matrizes de confusão dos três classificadores candidatos (Stratified 5-Fold, seed 0), com o valor p do teste de permutação**

![Figura 9 - Curvas ROC, Precision-Recall e ganho cumulativo](figuras/fig08_roc_pr_ganho.png)

**Figura 9 - Curvas ROC, Precision-Recall e ganho cumulativo da formulação D (out-of-fold, 10 repetições)**

#### 2.4.2 Estimativa Conservadora: Nested CV e Teste de Permutação

Os valores das Tabelas 12 a 15 usam hiperparâmetros fixados à partida. Como foram testadas dezenas de configurações, esses valores são **otimistas**. A *nested CV* dá a estimativa conservadora (Figura 10): os Kappa descem para **0,19** (C-kNN), **0,20** (D-kNN), **0,15** (D-RF) e **0,14** (D-Árvore). Na regressão (ciclo externo Stratified 5-Fold), a *nested CV* escolhe a regularização máxima (λ = 100 ou 1000 em 9 dos 10 folds externos; MAE 3,74–3,76), o que confirma que não há sinal aproveitável para a magnitude. Na duração do internamento, com os hiperparâmetros escolhidos no ciclo interno, todos os modelos ficam pior do que a mediana (RF 6,46 e Ridge 6,62 a 9,15 dias, contra 6,35), e o teste de permutação do RF dá p = 0,14: a diferença para a baseline é compatível com o acaso. O MAE real no teste de permutação (6,24) difere do da Tabela 13 (6,30) por usar outras divisões; a conclusão não muda.

O teste de permutação dá p = 0,040 para C-kNN, p = 0,123 para D-RF e p = 0,286 para D-Árvore. Só o primeiro é significativo a 5%, e nenhum o é após correção de Bonferroni para três comparações (limiar 0,017).

![Figura 10 - Kappa com hiperparâmetros fixos vs nested CV](figuras/fig09_nested_cv.png)

**Figura 10 - Kappa de Cohen com hiperparâmetros fixos a priori vs nested CV, formulações C e D**

#### 2.4.3 Avaliação face aos Critérios de Sucesso de Mineração de Dados

**Tabela 16 - Avaliação dos modelos face aos critérios CS-DM**

| Critério | Limiar | Resultado | Veredicto |
| --- | --- | --- | --- |
| CS-DM1 conservador | Silhueta > 0,20 | 0,355 | ✅ Atingido |
| CS-DM1 ambicioso | Silhueta > 0,40 e grupos validados clinicamente | 0,355; associação a patologia só como tendência (Fisher p = 0,12) | ❌ |
| ODM2 principal (*length of stay*), conservador | MAE ≤ 5,72 dias e R² > 0,15 | MAE 6,30 (baseline 6,35); R² −0,12; permutação p = 0,14 | ❌ |
| ODM2 principal, ambicioso | MAE ≤ 4,76 dias e R² > 0,35 | — | ❌ |
| CS-DM2 conservador (carga) | MAE ≤ 3,107 e R² > 0,15 | MAE 3,80 (LOO 3,75); R² −0,04 | ❌ |
| CS-DM2 ambicioso | MAE ≤ 2,589 e R² > 0,35 | — | ❌ |
| CS-DM3 conservador, 6 patologias (enunciado) | F1-macro > 0,35 e BalAcc > 45% | A: 0,20 / 21% (Kappa 0,17, p = 0,04) | ❌ Acima do acaso, mas só reconhece a DMH |
| CS-DM3 conservador (original) | F1-macro > 0,35 e BalAcc > 45% | C: 0,50 / 49% · D: 0,65 / 65% | ✅ Com a formulação revista (secção 2.3.2) |
| CS-DM3 ambicioso (original) | F1-macro > 0,55 e BalAcc > 60% | D: 0,65 / 65% | ✅ Nominal, mas não significativo e pouco informativo com 2 classes |
| CS-DM3 revisto | Kappa > 0,20 (conservador) / > 0,40 (ambicioso) | 0,26–0,30 com hiperparâmetros fixos; 0,15–0,20 em nested CV | No limite do conservador; ambicioso ❌ |

**Revisão do CS-DM3.** Os critérios originais foram definidos para 6 classes com F1-macro e BalAcc. Com 2 classes, um classificador ao acaso com pesos balanceados já obtém F1-macro ≈ 0,49, pelo que o "ambicioso atingido" da formulação D não significa bom desempenho. Acrescentou-se por isso o Kappa como critério revisto. Como esta revisão foi feita depois de ver os resultados, os dois veredictos são sempre apresentados lado a lado.

#### 2.4.4 Parâmetros Revistos: da Iteração 1 à Iteração 2

**Tabela 17 - Alterações introduzidas na Iteração 2 (*revised parameter settings*)**

| Aspeto | Iteração 1 | Iteração 2 | Motivo |
| --- | --- | --- | --- |
| Alvo do ODM3 | 6 patologias | 6 patologias (resposta ao enunciado) + grupos clínicos C (3) e D (2) | Classes com 1 ou 2 episódios não são avaliáveis; a formulação A mantém-se para responder ao enunciado |
| Alvo do ODM2 | Carga de dessaturação futura | *Length of stay* (principal) + carga (complementar) | Alinhamento com o enunciado |
| Validação | Holdout 80/20 + LOO | Stratified 5-Fold × 10 nos dois objetivos supervisionados (LOO só como verificação) + permutação + nested CV | Variância do holdout (secção 2.2.2) e custo do LOO (secção 2.2.3) |
| Métricas | Accuracy, F1, MAE, RMSE, R² | + Kappa, BalAcc, AUC, Recall, NMAE | A accuracy é enganadora com classes desequilibradas |
| Features | 14 (classificação) / 16 (regressão) | 6 / 5 escolhidas por critério clínico | Demasiadas features para cerca de 40 episódios |
| Alvo do ODM2 | Em bruto | Transformação `log1p` | Assimetria 5,3 → 2,6 |
| Algoritmos | kNN k = 3, Árvore, Naive Bayes · OLS, Ridge · k-Means k = 2 a 5 | + Random Forest, LogReg · + Poisson, Árvore, Random Forest · k = 2 a 10 e Ward | Cobrir as alternativas das aulas; o BU previa 2 ≤ k ≤ 6, alargado a 2–10 como na demo de clustering das aulas; o k escolhido (2) está dentro do intervalo original |

Os resultados do holdout da Iteração 1 não devem ser citados: o kNN k = 3 obteve Accuracy 0,86 e F1 0,64 nos 7 episódios de teste, mas 0,56 e 0,15 em LOO; na regressão, o MAE da baseline foi 0,57 no teste e 3,45 em LOO.

#### 2.4.5 Ressalvas aos Resultados

As ressalvas seguintes condicionam a interpretação de **todos** os números deste capítulo:

- **Dimensão da amostra:** 47 episódios no agrupamento, 40 na regressão (12 com alvo > 0) e 39 na classificação, de um só serviço e de quatro meses. O DP do Kappa entre repetições é 0,07 a 0,11, pelo que diferenças de 0,02 a 0,05 entre modelos não são distinguíveis. Não há conjunto de teste externo nem validação temporal.
- **Duração do internamento medida pela monitorização:** a *length of stay* é o tempo entre o primeiro e o último registo de sinais vitais do episódio, e não as datas de admissão e alta, que não constam dos dados. Três episódios têm intervalos sem registos superiores a 24 horas. Faltam também as variáveis que, na literatura, mais explicam a duração em neonatologia (idade gestacional, peso ao nascer, suporte ventilatório).
- **Alvo de regressão dominado por um episódio:** o EP026 concentra cerca de 62% da carga total; sem ele, o MAE da baseline passa de 3,45 para 1,35. O erro clinicamente perigoso, subestimar um doente com carga elevada, é precisamente o que nenhum modelo evita.
- **Alvo de regressão dependente da duração:** a carga acumulada cresce com o número de registos observados (Spearman ρ = 0,46, p = 0,003), misturando gravidade com tempo de monitorização.
- **Preditores do agrupamento e da classificação dependentes da duração da monitorização:** as 6 features são calculadas sobre o episódio completo, e os episódios mais longos têm mais oportunidades de registar valores extremos (Spearman ρ = −0,47 entre `sat_o2_min` e `n_registos`; ρ = +0,61 entre `puls_rate_mean` e `n_registos`, nos 47 episódios). O perfil com dessaturações tem uma mediana de 21 dias de monitorização, contra 5,5 no perfil estável. O número de registos sozinho separa a patologia respiratória da não respiratória com AUC 0,65, próximo do Random Forest da formulação D (0,64 em validação cruzada; os AUC de uma só variável são calculados na amostra completa e estão por isso ligeiramente favorecidos). A SpO₂ mínima sozinha tem AUC 0,69, pelo que o sinal não se reduz à duração. Uma verificação de sensibilidade restrita a uma janela fixa comum (primeiras 24 horas, n = 33 episódios com patologia e dados elegíveis às 24 horas: 20 respiratórios vs 13 não respiratórios), calculada como análise univariada exploratória sobre a amostra completa (sem validação cruzada), reforça este diagnóstico: o número de registos na janela perde o poder discriminativo (AUC 0,51) e a frequência cardíaca enfraquece (AUC 0,55), enquanto a oxigenação mantém sinal (`sat_o2_min` AUC 0,70; `sat_o2_mean` AUC 0,72; `sat_o2_std` AUC 0,71). Por serem AUC univariadas *in-sample* em n = 33, servem apenas como diagnóstico de confundimento e **não** como estimativa independente de desempenho preditivo generalizável. Ainda assim, nos modelos treinados sobre o episódio completo, os perfis e a classificação refletem em parte o tempo de monitorização.
- **Duplicados exatos na tabela de patologias:** o ficheiro bruto `3_patologias_por_dia-1.csv` (696 registos) contém 15 linhas duplicadas exatas na chave `(episodio, data, patologia)` distribuídas por 13 episódios (681 registos únicos). Verificou-se sistematicamente que a deduplicação por dia único não altera a `pat_predominante` de **nenhum** dos 39 episódios, pelo que todos os datasets e métricas de classificação são invariantes a esta escolha (ver Errata E7). Permanece, contudo, a limitação conceptual de a patologia predominante refletir a frequência de registo diário e não necessariamente o diagnóstico clínico principal.
- **Preditores da classificação calculados sobre o episódio completo:** como já assumido na Data Preparation (relatório DU/DP, secção 4.5.3), a classificação e o agrupamento são análises de associação retrospetiva, não ferramentas de diagnóstico precoce.
- **Otimismo de seleção:** as features clínicas, o agrupamento das patologias e o Kappa foram definidos depois de ver a Iteração 1. A *nested CV* e o teste de permutação mitigam este efeito, mas não o eliminam.
- **Instabilidade das regras:** a precisão *in-sample* da árvore (87%) contrasta com a BalAcc out-of-fold (64%). As regras servem para explicar o modelo, não como protocolo clínico.
- **Limiar de decisão sem custos validados:** na formulação D, o limiar do Random Forest foi fixado em 0,47 para garantir uma sensibilidade de 81% na classe respiratória, à custa de uma especificidade de 51% (secção 2.4.1). Os restantes classificadores usam o limiar 0,5 com pesos balanceados. Os custos dos dois tipos de erro não foram validados por um neonatologista.
- **Sem validação por especialista:** não houve neonatologista disponível para rever os perfis e as regras.

#### 2.4.6 Explicabilidade dos Modelos

A importância por impureza do Random Forest (`feature_importances_`, secção 2.3.4) é calculada no treino e fica enviesada quando há features correlacionadas, como `sat_o2_min` e `sat_o2_std` (r = −0,88). O kNN da formulação C não tinha nenhuma explicação. Calculou-se por isso a **importância por permutação out-of-fold**: em cada fold de teste do Stratified 5-Fold × 10, baralha-se uma variável de cada vez (20 vezes) e mede-se a perda de desempenho do modelo treinado nos restantes folds (`05_evaluation/06_explicabilidade.ipynb`). A Figura 11 e a Tabela 18 mostram os resultados.

![Figura 11 - Importância por permutação out-of-fold](figuras/fig17_explicabilidade.png)

**Figura 11 - Importância por permutação out-of-fold (Stratified 5-Fold × 10): queda do Kappa no kNN da formulação C, queda da AUC no Random Forest da formulação D e aumento do MAE no Random Forest da duração do internamento. A azul, as variáveis com importância superior a duas vezes o erro-padrão**

**Tabela 18 - Importância por permutação out-of-fold e por impureza**

| Variável | kNN, formulação C (queda do Kappa) | RF, formulação D (queda da AUC) | RF, formulação D (impureza) |
| --- | --- | --- | --- |
| `sat_o2_min` | +0,10 | **+0,07** | 0,22 |
| `sat_o2_std` | +0,05 | +0,03 | 0,21 |
| `puls_rate_mean` | +0,01 | +0,03 | 0,20 |
| `sat_o2_mean` | **+0,15** | −0,02 | 0,16 |
| `perfusion_mean` | +0,10 | 0,00 | 0,13 |
| `desat_pct` | +0,01 | +0,01 | 0,08 |

No Random Forest da formulação D, a **SpO₂ mínima é a única variável claramente importante**. A importância por impureza repartia o mérito quase por igual entre `sat_o2_min`, `sat_o2_std` e `puls_rate_mean` e dava 0,16 à `sat_o2_mean`, que na permutação não contribui. A diferença explica-se pela correlação entre as variáveis de SpO₂: a impureza divide a importância entre variáveis correlacionadas e favorece as contínuas com muitos pontos de corte, enquanto a permutação mede o que o modelo perde em episódios que não viu. O kNN da formulação C depende sobretudo das variáveis de SpO₂ (`sat_o2_mean`, `sat_o2_min`) e da perfusão média, que pesa mais do que no RF porque, depois do Z-score, todas as variáveis contam por igual na distância. Na duração do internamento, só a perfusão aumenta o MAE de forma visível quando é baralhada (0,25 dias para a `perfusion_mean`), um efeito pequeno face ao MAE de 6,3 dias e coerente com o modelo empatar com a mediana. As explicações locais por episódio (SHAP), necessárias para o dashboard do Projeto 2, estão no Anexo C.

### 2.5 Revisões às Fases Anteriores

A modelação obrigou a regressar ao Business Understanding e à Data Preparation, como prevê o carácter iterativo do CRISP-DM. O relatório de Business Understanding, Data Understanding e Data Preparation já entregue não é reescrito: as alterações ficam registadas na Tabela 19 e aplicam-se a todo este relatório.

**Tabela 19 - Alterações ao Business Understanding e à Data Preparation decorrentes da Fase 4**

| Fase e secção do relatório entregue | O que estava definido | O que muda | Motivo |
| --- | --- | --- | --- |
| BU, §2.1.3 e §2.3.1 (ON2, ODM2) | Regressão da carga de dessaturação futura | **ODM2 principal:** regressão da duração do internamento (`los_dias`), com preditores das primeiras 24 horas. A carga de dessaturação passa a análise complementar | O enunciado pede *"Regression: predict length of stay"* |
| BU, §2.3.2 (critérios CS-DM) | Sem critério para a duração do internamento | Aplica-se a regra do CS-DM2, fixada antes de correr os modelos: MAE ≤ 0,90 × baseline e R² > 0,15 (conservador) / MAE ≤ 0,75 × baseline e R² > 0,35 (ambicioso), com a mediana como baseline | O BU não definiu um critério para este alvo |
| BU, §2.1.4 (critérios de sucesso de negócio) | CS-N2 só para a carga de dessaturação | Acrescenta-se o CS-N2b: estimativa quantitativa da duração do internamento às 24 horas | O BU não definiu um critério de negócio para este alvo |
| BU, §2.3.1 e §2.3.2 (ODM3, CS-DM3) | 6 patologias, avaliadas por F1-macro e BalAcc | A formulação A (6 patologias) mantém-se como resposta direta ao enunciado. Acrescentam-se as formulações C (3 grupos) e D (2 grupos) e o Kappa como critério revisto (secções 2.3.2 e 2.4.3) | Classes com 1 ou 2 episódios, risco R1 já previsto no BU |
| BU, §2.4.2 e §6 (plano de teste) | *Leave-one-out* na regressão e na classificação | Stratified 5-Fold × 10. O LOO fica como verificação e é usado só na formulação A, onde há classes com 1 episódio | Custo do LOO e *"most efficient way"* do enunciado (secções 2.2.2 e 2.2.3) |
| DP, §4.3.4 e §4.5.2 (novo alvo e novo dataset) | `duracao_dias` (n.º de dias de calendário distintos com registos em `dataset_final.csv`) apenas como variável descritiva; não existia dataset de LOS | `dataset_los_24h.csv` (40 episódios × 23 colunas): os mesmos preditores das primeiras 24 horas do `dataset_regressao_24h.csv` e o alvo `los_dias`, igual ao intervalo contínuo entre o primeiro e o último registo de sinais vitais (em horas, + 1) a dividir por 24. É um *proxy* da duração da monitorização (e não do internamento confirmado), porque os dados não têm datas de admissão e alta; reconcilia-se explicitamente com `duracao_dias` (`dias_calendario` no ficheiro, r = 0,996), distinguindo contagem de dias distintos vs intervalo contínuo entre timestamps | Necessário para o ODM2 principal e reconciliação de definições |
| DP, §4.1.4 (elegibilidade) | Critério definido para a carga: ≥ 5 SpO₂ válidas nas primeiras 24 horas e ≥ 3 depois | O mesmo critério aplica-se à duração, para que os dois alvos de regressão sejam avaliados nos mesmos 40 episódios. A exclusão dos 4 episódios sem registos depois das 24 horas (EP010, EP024, EP029, EP030) é coerente com uma previsão feita às 24 horas. O EP028 (2 registos depois das 24 horas) fica excluído só por coerência entre alvos, o que é uma limitação | Comparabilidade entre os dois alvos de regressão |
| DP, §4.5.2, §4.6 e §4.7 (split treino/teste) | `train.csv` e `test.csv` (32/7) e `normalisation_params.csv` como datasets finais da classificação | Ficam como registo da Iteração 1. A avaliação usa validação cruzada sobre o `dataset_final.csv`, com a normalização ajustada dentro de cada fold | Instabilidade do holdout com 7 episódios de teste (secção 2.2.2) |
| DP, §4.3.4 (alvo de classificação) | Só a patologia predominante (6 classes) | Construção das formulações C e D a partir da patologia predominante | Secção 2.3.2 |

### 2.6 Síntese da Fase de Modeling

A fase de Modeling produziu e avaliou modelos para os três objetivos, em duas iterações. A Iteração 2 corrigiu a avaliação da Iteração 1 e reformulou o alvo de classificação. Os principais resultados são:

- **Agrupamento:** dois perfis fisiológicos interpretáveis (estável e com dessaturações), com silhueta 0,355, confirmados pelo método de Ward. Cumpre o CS-DM1 conservador.
- **Regressão da duração do internamento (enunciado):** os sinais vitais das primeiras 24 horas não preveem a duração (medida pelo *proxy* `los_dias` da monitorização); o melhor modelo empata com a mediana (MAE 6,30 vs 6,35 dias; permutação p = 0,14).
- **Regressão da carga (complementar):** nenhum modelo bate a baseline "prever zero" (MAE 3,80 vs 3,45). Não cumpre o CS-DM2. A ocorrência de dessaturação futura tem sinal modesto em validação cruzada (LogReg AUC 0,64) e na regra exploratória *in-sample* da SpO₂ mínima às 24h (AUC 0,75 em n = 40, sem CV).
- **Classificação:** com as patologias agrupadas, há discriminação acima do acaso, mas fraca (Kappa 0,26 a 0,30; 0,15 a 0,20 em *nested CV*). Nas 6 patologias, o kNN fica acima do acaso (Kappa 0,17, p = 0,04), mas só reconhece a DMH.
- **Padrão transversal:** a oxigenação (SpO₂ mínima e variabilidade) é a informação dominante, o que a importância por permutação confirma (a SpO₂ mínima é a única variável claramente importante no Random Forest da formulação D). Os perfis e a classificação dependem em parte da duração da monitorização.

Os oito modelos selecionados estão guardados com metadados em `04_modeling/modelos/` e são todos reprodutíveis (seeds fixas, versões em `requirements.txt`, 33 testes automáticos).

---

## 3. Evaluation

A fase de Evaluation distingue-se da avaliação técnica da secção 2.4: aqui avaliam-se os **resultados do projeto face aos objetivos de negócio** (ON1 a ON3) e aos **critérios de sucesso de negócio** (CS-N1 a CS-N4), revê-se todo o processo seguido e decide-se como prosseguir. Segundo o CRISP-DM, os resultados incluem os modelos e também as descobertas (*findings*) que não são modelos.

### 3.1 Avaliar os Resultados

#### 3.1.1 Avaliação face aos Critérios de Sucesso de Negócio

A Figura 12 mostra cada objetivo face ao seu próprio critério técnico e à sua baseline, num painel separado, e a Tabela 20 traduz esses resultados em critérios de negócio. Os objetivos não se ordenam entre si: cada um é avaliado só contra o seu critério.

![Figura 12 - Resultados face aos critérios de sucesso técnicos](figuras/fig10_criterios_sucesso.png)

**Figura 12 - Métrica principal de cada objetivo face à sua baseline e aos seus limiares CS-DM, um painel por problema (a duração do internamento e a carga de dessaturação em painéis separados, por terem unidades diferentes); na classificação, Kappa com hiperparâmetros fixos e em nested CV, com o valor p do teste de permutação e as formulações C e D separadas**

**Tabela 20 - Avaliação dos resultados face aos critérios de sucesso de negócio**

| Objetivo | Critério de negócio | Evidência | Veredicto |
| --- | --- | --- | --- |
| **ON1** - perfis fisiológicos distintos | **CS-N1:** subgrupos interpretáveis e distinguíveis, com significado assistencial viável | Dois perfis (silhueta 0,355; Ward 0,353). Perfil com dessaturações: SpO₂ mínima 87,2% vs 92,4%, FC 151 vs 139 bpm. 89% dos seus episódios com patologia são respiratórios, contra 57% no perfil estável (Fisher p = 0,12) | **Atingido em grande parte.** Os perfis são interpretáveis e distinguíveis. Falta a validação por um clínico; a associação a risco não é demonstrada, como o próprio CS-N1 prevê. Parte da diferença entre perfis acompanha a duração da monitorização (mediana de 21 vs 5,5 dias) |
| **ON2** - antecipar a duração do internamento (enunciado) | **CS-N2b:** estimativa quantitativa da *length of stay* às 24 horas | O melhor modelo empata com a mediana (MAE 6,30 vs 6,35 dias; R² −0,12; nested 6,46; p = 0,14). Nenhum preditor com \|ρ\| > 0,3 | **Não atingido.** Os sinais vitais das primeiras 24 horas não contêm a informação que determina a duração |
| **ON2** - antecipar a severidade (BU) | **CS-N2:** estimativa quantitativa da carga de dessaturação futura | Nenhum modelo bate a baseline (MAE 3,80 vs 3,45 em Stratified 5-Fold × 10; 3,75 em LOO; R² −0,04). Alvo com 70% de zeros e dominado pelo EP026 | **Não atingido.** Resultado complementar: a **ocorrência** de dessaturação futura tem sinal modesto em CV (LogReg AUC 0,64; Kappa 0,28) e a SpO₂ mínima das primeiras 24 horas tem AUC 0,75 *in-sample* (exploratório univariado em n = 40, sem CV) |
| **ON3** - apoiar o diagnóstico diferencial | **CS-N3:** discriminação acima da prevalência histórica | 6 patologias: Kappa 0,17, BalAcc 0,21 vs 0,17, p = 0,04, mas recall de 0% em 4 das 6 patologias. Formulação C: Kappa 0,26 (nested 0,19), BalAcc 0,49 vs 0,33 da baseline, permutação p = 0,04. Formulação D: Kappa 0,30 (nested 0,15), AUC 0,64, p = 0,12, equivalente ao número de registos sozinho (AUC 0,65) | **Parcialmente atingido**, e só com patologias agrupadas: há discriminação acima da prevalência, mas fraca |
| Transversal | **CS-N4:** linguagem acessível a profissionais de saúde | Resumo para a equipa clínica (Anexo A) | **Atingido**, com confirmação por um profissional de saúde pendente |

#### 3.1.2 Interpretação Clínica dos Resultados

**ON1 - Perfis fisiológicos.**
Com os sinais vitais que o serviço já recolhe, é possível distinguir um grupo de recém-nascidos que **dessatura de forma recorrente**, cerca de 1 em cada 4 episódios. As variáveis que mais separam os dois perfis são a SpO₂ mínima, a percentagem de horas em dessaturação e a variabilidade da SpO₂; a perfusão quase não contribui (Figura 13). É uma etiqueta descritiva útil para vigilância, mas **não** uma escala de risco: sem outcomes clínicos (eventos adversos, ventilação, mortalidade), não se sabe se este grupo tem pior evolução.

![Figura 13 - O que distingue os dois perfis](figuras/fig11_perfis_centroides.png)

**Figura 13 - Diferença entre os centroides do perfil com dessaturações e do perfil estável, em desvios-padrão da amostra, com os valores de cada perfil**

**ON2 - Duração do internamento.**
Com as primeiras 24 horas de SpO₂, FC e perfusão **não se consegue antecipar quantos dias** o recém-nascido vai ficar internado: o modelo prevê quase sempre perto da mediana (cerca de 7 dias) e erra em média mais de 6 dias. É clinicamente plausível. A duração depende sobretudo da idade gestacional, do peso ao nascer, do suporte respiratório e dos critérios de alta, nenhum dos quais está nos dados.

**ON2 - Severidade futura (complementar).**
Com 24 horas de monitorização **não se consegue estimar quanto** um recém-nascido vai dessaturar depois. A Figura 14 explica porquê: 70% dos episódios não voltam a dessaturar, um único episódio (EP026) concentra 62% da carga total, e a carga acumulada depende do tempo de monitorização. Consegue-se, com fiabilidade modesta, estimar **se** é provável que o recém-nascido volte a dessaturar. O melhor indicador é simples: a SpO₂ mínima nas primeiras 24 horas (Figura 15). Neste conjunto, o ponto de corte de 92,3% teria sensibilidade de 83% e especificidade de 68%; como foi escolhido nos mesmos dados, este valor é descritivo e terá de ser validado com dados novos.

![Figura 14 - Características do alvo de regressão](figuras/fig12_alvo_regressao.png)

**Figura 14 - Carga de dessaturação futura por episódio (esquerda) e relação com o número de registos observados após as 24 horas (direita)**

![Figura 15 - Triagem às 24 horas pela SpO₂ mínima](figuras/fig13_triagem_24h.png)

**Figura 15 - Curva ROC da SpO₂ mínima nas primeiras 24 horas como indicador de dessaturação futura, com o ponto de corte de maior índice de Youden**

**ON3 - Diagnóstico diferencial.**
O perfil fisiológico global de um episódio é **compatível** com doença respiratória vs não respiratória, mas o modelo erra em cerca de 1 de cada 3 episódios. Não distingue patologias específicas: icterícia, CMV e anemia não têm assinatura própria em SpO₂, FC ou perfusão. Como já previsto no BU, trata-se de uma associação **retrospetiva**, não de um diagnóstico precoce.

#### 3.1.3 Comparação com o Conhecimento Existente

**Tabela 21 - Resultados: confirmação do conhecimento clínico ou novidade**

| Resultado | Confirmação ou novidade |
| --- | --- |
| SpO₂ baixa e variável associada a doença respiratória (DMH, DBP) | **Confirmação.** É o esperado clinicamente, porque a DMH compromete as trocas gasosas. Dá credibilidade aos modelos, mas não acrescenta conhecimento clínico |
| FC mais elevada no perfil com dessaturações (151 vs 139 bpm) | **Confirmação plausível:** taquicardia compensatória em hipoxemia |
| Quem dessatura nas primeiras 24 horas tende a voltar a dessaturar | **Confirmação** da prática clínica. O contributo do projeto é **quantificar** este sinal (LogReg AUC 0,64 em CV; indicador univariado SpO₂ mínima às 24h com AUC 0,75 *in-sample* em n = 40, exploratório e não diretamente comparável à AUC em CV) |
| Os sinais vitais agregados não distinguem icterícia, CMV ou anemia | **Confirmação negativa:** estas patologias não têm uma assinatura esperada em SpO₂ ou FC |
| A carga de dessaturação acumulada depende do tempo de monitorização (ρ = 0,46) | **Novo para o projeto** (metodológico): o indicador definido no BU mistura gravidade com duração da observação |
| A estrutura dos dados é essencialmente binária (dessatura / não dessatura) | **Novo para o projeto:** com estes sinais não há mais do que uma fronteira clara entre doentes |

#### 3.1.4 Declaração Final

**Tabela 22 - Cumprimento dos objetivos iniciais do projeto**

| Objetivo | O projeto cumpre o objetivo inicial? |
| --- | --- |
| ON1 | **Sim, com reservas:** perfis identificados, interpretáveis e estáveis entre algoritmos; validação clínica pendente |
| ON2 | **Não**, nem na formulação do enunciado (*length of stay*) nem na do BU (magnitude da carga). Há um resultado parcial que sugere reformular o objetivo (secção 3.1.7) |
| ON3 | **Parcialmente:** discriminação acima da prevalência apenas entre grupos de patologias, não entre patologias; sinal fraco |

Em resumo, os sinais vitais agregados de um internamento neonatal contêm **algum** sinal clínico, relacionado com a oxigenação, suficiente para descrever perfis e associá-los modestamente a doença respiratória. **Não** são suficientes, com 39 a 47 episódios, para previsões quantitativas ou diagnósticos específicos.

#### 3.1.5 Modelos Aprovados

**Tabela 23 - Modelos aprovados e respetivo uso**

| Modelo | Ficheiro | Estatuto | Uso aprovado | Justificação |
| --- | --- | --- | --- | --- |
| k-Means k = 2, 6 features | `clu_kmeans_k2` | ✅ Aprovado (exploratório) | Etiqueta descritiva de perfil fisiológico por episódio | Cumpre o CS-DM1 conservador e o CS-N1 na parte que depende dos dados; confirmado pelo Ward |
| kNN k = 5, formulação C | `cls_C_knn5` | ✅ Aprovado (apoio retrospetivo) | Grupo de patologia compatível com o perfil, com aviso de incerteza; importância por permutação (secção 2.4.6) | Único resultado com p < 0,05 nominal (p = 0,040; não significativo após correção de Bonferroni, limiar 0,017) e Kappa > 0,20 com hiperparâmetros fixos (0,19 em *nested CV*); uso estritamente exploratório e retrospetivo |
| Random Forest, formulação D | `cls_D_rf` | 🟡 Candidato | Probabilidade de perfil respiratório (experimental), com o limiar 0,47; importância por permutação (secção 2.4.6) | AUC 0,64, equivalente ao do número de registos sozinho (0,65); permutação p = 0,12 |
| Árvore d = 3, formulação D | `cls_D_arvore` | 🟡 Só como explicação | Mostrar a regra da raiz (SpO₂ mínima ≤ 94%) | Ramos abaixo da raiz instáveis |
| Regressão logística (parte 1) | `reg_hurdle_parte1_logreg` | 🟡 Candidato | Indicador experimental de risco de dessaturação após 24 horas | Sinal modesto (AUC 0,64); não responde ao CS-N2 tal como formulado |
| Regra "SpO₂ mínima nas 24 horas" | — | 🟡 Hipótese a validar | Idem | AUC 0,75 *in-sample* (univariada, n = 40, sem CV; não comparável diretamente a métricas em CV), encontrada depois de ver os dados |
| Random Forest + `log1p`, *length of stay* | `reg_los_rf` | ❌ Não aprovado | — | Empata com a mediana; não significativo (p = 0,14) |
| kNN k = 5, 6 patologias | `cls_A_knn5` | ❌ Não aprovado | — | Só reconhece a DMH; não cumpre o CS-DM3 |
| Ridge + `log1p` (carga) | `reg_ridge_log1p` | ❌ Não aprovado | — | Não bate a baseline |

![Figura 16 - Modelos aprovados para o deployment](figuras/fig14_modelos_aprovados.png)

**Figura 16 - Modelos aprovados e candidatos para o deployment no Projeto 2, com a métrica de validação, o estatuto e o uso previsto no BI**

Todos os modelos aprovados ficam sujeitos a quatro condições:

1. Uso **exploratório e retrospetivo**, nunca como decisão clínica automática.
2. Apresentação sempre acompanhada da incerteza (Kappa em *nested CV* 0,15 a 0,20 nos classificadores; 39 a 47 episódios).
3. Reconstrução com uma janela inicial antes de qualquer uso prospetivo.
4. Revalidação com dados de outra época antes de qualquer generalização.

#### 3.1.6 Outras Descobertas

**Tabela 24 - Descobertas do projeto que não são modelos (*findings*)**

| # | Descoberta | Impacto |
| --- | --- | --- |
| F1 | Alvo de regressão zero-inflated: 28 de 40 episódios (70%) sem dessaturação futura | Explica a dificuldade em bater "prever zero" e sugere uma formulação binária |
| F2 | O EP026 concentra 62% da carga futura; sem ele, o MAE da baseline passa de 3,45 para 1,35 | O RMSE (cerca de 14) é quase só o erro nesse episódio |
| F3 | O alvo depende da cobertura de registos (Spearman ρ = 0,46, p = 0,003) | Propor um indicador normalizado por hora monitorizada |
| F4 | Reconciliação de identificadores: 58 IDs brutos → 47 episódios; 8 sem patologia → 39 na classificação; 7 sem cobertura suficiente → 40 na regressão | Confirma o risco de integração identificado no BU e reduz a amostra |
| F5 | Empate na patologia predominante do EP001, resolvido como DBP após corrigir o mapeamento de nomes | A harmonização de nomes teve impacto real num rótulo |
| F6 | Holdout 80/20 instável: MAE da baseline entre 0,03 e 12,5 em 500 divisões | Justificou a validação cruzada estratificada repetida (Stratified 5-Fold × 10) |
| F7 | F1-macro ≈ 0,49 ao acaso num problema binário balanceado | Os critérios com F1 são pouco informativos com 2 classes; o Kappa é a métrica adequada |
| F8 | A oxigenação é a informação dominante nos três objetivos; a perfusão quase não contribui | Orienta os indicadores do BI no Projeto 2 |
| F9 | Três das 6 patologias com 1 ou 2 episódios | Classificação a 6 classes não avaliável; o agrupamento já estava previsto como contingência no BU |

#### 3.1.7 Novos Objetivos de Negócio

A avaliação fez surgir três objetivos que respondem melhor às necessidades do serviço do que as formulações originais:

1. **Triagem de risco de dessaturação às 24 horas** ("vai voltar a dessaturar?"), em vez da magnitude. Há sinal modesto em CV (LogReg AUC 0,64) e na regra exploratória *in-sample* da SpO₂ mínima às 24h (AUC 0,75, sem CV), sendo clinicamente mais útil para priorizar a vigilância.
2. **Indicador de carga normalizado** (carga por hora monitorizada), para separar gravidade de duração da observação.
3. **Perfil respiratório vs não respiratório** como leitura de apoio, em vez da patologia específica.

Para futuros projetos de prospeção de dados, recomenda-se:

- mais episódios (várias épocas ou vários serviços);
- outcomes clínicos (eventos adversos, ventilação, mortalidade, *length of stay*) para transformar perfis em categorias de risco;
- dados de contexto hoje ausentes (idade gestacional, peso ao nascer, FiO₂ e suporte ventilatório);
- features temporais intra-episódio (tendências, tempo até à primeira dessaturação);
- validação temporal (treinar num período e testar no seguinte);
- validação por um neonatologista e definição dos custos dos erros, para escolher limiares de decisão.

### 3.2 Rever o Processo

#### 3.2.1 Visão Geral do Processo Seguido

O projeto seguiu a sequência BU → DU → DP → Modeling, com uma iteração explícita entre Modeling e Data Preparation:

1. **Business Understanding** (setembro–outubro): objetivos, critérios de sucesso e riscos.
2. **Data Understanding:** análise exploratória completa, qualidade e cobertura cruzada dos dados.
3. **Data Preparation:** `dataset_final.csv` (47 episódios) e `dataset_regressao_24h.csv` (40 episódios).
4. **Modeling - Iteração 1** (04/11): 6 classes, holdout 80/20 e 14 a 16 features; falha os CS-DM2 e CS-DM3.
5. **Análise crítica** com os materiais das aulas.
6. **Regresso à Data Preparation:** agrupamento clínico das patologias (formulações C e D).
7. **Modeling - Iteração 2** (22/11): validação cruzada repetida, *nested CV*, permutação, features clínicas e modelos guardados.
8. **Alinhamento com o enunciado** (03/12): *length of stay* como ODM2 principal (novo `dataset_los_24h.csv`, regresso à Data Preparation) e formulação A (6 patologias) reportada como resposta ao ODM3.
9. **Evaluation** (este capítulo) → Projeto 2 (BI).

O regresso da Modeling à Data Preparation é uma iteração prevista pelo CRISP-DM e não um desvio.

#### 3.2.2 Revisão Fase a Fase

**Tabela 25 - Revisão do processo por fase**

| Fase | Era necessária? | Foi bem executada? | Como podia ter sido melhor? |
| --- | --- | --- | --- |
| Business Understanding | Sim | Sim, no essencial. Os riscos de patologias raras (agregar) e de amostra pequena (validação cruzada) foram corretamente antecipados | O ON2 divergia do objetivo do enunciado (*length of stay*); foi corrigido na Fase 4 com a regressão da duração (secção 2.5). O CS-DM3 foi escrito para 6 classes e devia incluir o Kappa desde o início. O plano não previa testes contra o acaso |
| Data Understanding | Sim | Sim: análise exploratória completa, qualidade, cobertura cruzada e co-variação | O alerta "3 das 6 patologias têm 1 ou 2 episódios" devia ter acionado logo a contingência do BU. Não se analisou a dependência entre a duração da monitorização e as variáveis agregadas por episódio (carga de dessaturação, SpO₂ mínima, FC média), que afeta a regressão, o agrupamento e a classificação |
| Data Preparation | Sim | Sim: normalização de identificadores, limpeza por limiares clínicos, separação temporal verificada e testes automáticos | O EP001 foi corrigido tarde. O agrupamento de patologias só foi feito na Fase 4. O alvo de regressão não foi normalizado pela cobertura |
| Modeling | Sim | Iteração 1: **não** (holdout instável, métricas insuficientes, demasiadas features). Iteração 2: **sim** (pipelines por fold, validação repetida, *nested CV*, permutação, ROC/PR, modelos com metadados, seeds fixas) | O protocolo da Iteração 2 devia ter sido o da Iteração 1. Faltam a estabilidade dos clusters por bootstrap e a correção para comparações múltiplas. O limiar de decisão só foi definido na Evaluation e sem custos validados |
| Evaluation | Sim | Sim, com as limitações indicadas | Sem clínico validador, a avaliação face ao CS-N1 e ao CS-N4 fica incompleta |

#### 3.2.3 Garantia de Qualidade

**Tabela 26 - Questões transversais de garantia de qualidade**

| Questão | Resposta |
| --- | --- |
| Usaram-se apenas atributos disponíveis no momento da previsão? | **Regressão: sim**, só a janela das primeiras 24 horas, verificado por asserções. **Classificação e agrupamento: não**, usam o episódio completo. É coerente com o ON3 retrospetivo, mas impede o uso prospetivo |
| Os dados foram tratados corretamente? | Sim: normalização, imputação e `log1p` ajustados dentro de cada fold, sem fuga entre treino e teste |
| Os modelos foram bem construídos? | Sim na Iteração 2: pipelines por fold, seeds e versões fixas, modelos e metadados guardados, 33 testes automáticos |
| Há otimismo de seleção? | Sim: muitas configurações testadas e decisões tomadas depois da Iteração 1. Mitigado com *nested CV* e teste de permutação; após correção de Bonferroni nenhum resultado é significativo |
| Houve passos enganadores? | Sim, todos corrigidos: o holdout da Iteração 1 (Accuracy 0,86 em 7 episódios), um coeficiente de Spearman calculado sem tratar empates (0,34 → 0,46) e um texto que afirmava que a *nested CV* confirmava os hiperparâmetros |
| Os resultados são reprodutíveis? | Sim (secção 3.2.5) |

#### 3.2.4 Atividades em Falta e Atividades a Repetir

**Tabela 27 - Atividades em falta**

| # | Atividade | Fase | Prioridade |
| --- | --- | --- | --- |
| M1 | Validação dos perfis e das regras por um neonatologista | Evaluation | Alta (CS-N1, CS-N4) |
| M2 | Estabilidade dos clusters por bootstrap | Modeling | Média |
| M3 | Alvo de regressão normalizado pela cobertura (carga por hora) | Data Preparation / Modeling | Média |
| M4 | Limiar de decisão com custos clínicos dos erros | Modeling / Evaluation | ✅ Feita (secções 2.2.1 e 2.4.1): limiar 0,47 para sensibilidade ≥ 80%; os custos ficam por validar com um neonatologista (M1) |
| M5 | Classificação com features de uma janela inicial (uso prospetivo) | Data Preparation / Modeling | Média: os perfis e a classificação dependem em parte da duração da monitorização (secção 2.4.5) |

As atividades a repetir são duas:

- reportar sempre o CS-DM3 pelos limiares originais **e** pelos revistos;
- re-executar todos os notebooks e testes imediatamente antes da entrega, confirmando que os números do relatório coincidem com os dos notebooks.

#### 3.2.5 Reprodutibilidade

Em 02/12/2026, todo o pipeline foi re-executado do zero num ambiente limpo (`.venv` com as versões de `requirements.txt`):

- **Data Understanding e Data Preparation:** os datasets gerados são idênticos byte a byte aos usados na modelação.
- **Modeling:** os outputs dos quatro notebooks são idênticos aos reportados; nos metadados dos modelos muda apenas a data.
- **Testes automáticos:** os 33 testes passam (incluindo a integridade do `dataset_los_24h.csv`). Importa distinguir quatro níveis independentes de garantia de qualidade: os testes automáticos verificam a **integridade dos dados** e o **funcionamento técnico do pipeline**, mas não substituem a **validação estatística** (avaliada por validação cruzada repetida, *nested CV* e testes de permutação) nem a **validação clínica** (ainda pendente de revisão por especialista e de outcomes).

A re-execução revelou dois notebooks com outputs desatualizados, ambos corrigidos: um ainda mostrava o EP001 com a classificação antiga e outro tinha uma secção sem output.

#### 3.2.6 Errata ao Relatório de Business Understanding, Data Understanding e Data Preparation

A revisão do processo detetou erros no relatório já entregue. As correções ficam na Tabela 28 e não alteram nenhum resultado.

**Tabela 28 - Errata ao relatório de Business Understanding, Data Understanding e Data Preparation**

| # | Secção | Onde se lê | Deve ler-se |
| --- | --- | --- | --- |
| E1 | §2.2.1 (Equipa e infraestrutura) e §1.1 | "Um analista de dados responsável pelo projeto" | "Um grupo de quatro elementos responsável pelo projeto" |
| E2 | §1.1 (Fase 4) | "dada a dimensão reduzida da amostra (58 episódios), a estratégia indicada é a validação cruzada leave-one-out" | 58 é o número de episódios nos ficheiros de origem; após a preparação ficam 47 com sinais vitais válidos (39 com patologia, 40 elegíveis para a regressão). A estratégia adotada é o Stratified 5-Fold × 10 (secção 2.2) |
| E3 | §2.3 | "os três objetivos clínicos (Secção 2.1.2)" | "os três objetivos clínicos (Secção 2.1.3)" |
| E4 | §2.4.2 | "a carga de dessaturação é uma variável numérica (contagem de horas)" | "a carga de dessaturação é uma variável numérica contínua e não negativa (soma de pontos percentuais de défice de SpO₂), que não representa horas (§2.2.4)" |
| E5 | Glossário e §2.2.4 | Duas definições diferentes de "patologia predominante" | "Patologia com mais registos diários no episódio; em caso de empate, a primeira por ordem alfabética (§4.3.4)" |
| E6 | §4.2.3, Tabela 23 | "rge, refluxo gastroesofagico → Refluxo Gastroesofágico" | "refluxo gastroesofagico → Refluxo Gastroesofágico". A sigla "rge" não é mapeada: o único registo com essa sigla (EP001, 18/02/2024) fica como uma patologia à parte |
| E7 | §4.3.4, nota sobre o EP001 e tabela de patologias | O empate de 25–25 resulta da remoção do registo duplicado de 15/02/2024 | O ficheiro `3_patologias_por_dia-1.csv` (696 registos) contém 15 linhas duplicadas exatas na chave `(episodio, data, patologia)` distribuídas por 13 episódios (681 registos únicos), que o pipeline atual não remove. No EP001, sem remover o duplicado e sem mapear a sigla "rge", ficam 25 registos de Refluxo Gastroesofágico e 25 de Displasia Broncopulmonar (empate alfabético → **Displasia Broncopulmonar**); removendo o duplicado fica 25 DBP vs 24 RGE (ou 25–25 com "rge" mapeado). Verificou-se sistematicamente que deduplicar todos os 15 registos repetidos não altera a `pat_predominante` de **nenhum** dos 39 episódios, pelo que todas as métricas e datasets finais permanecem idênticos |
| E8 | §3.4.3 | "Formato DD/MM/YYYY (maioritário)" | O formato maioritário é AAAA-MM-DD (9 842 registos); o DD/MM/AAAA aparece em apenas 15 dos 9 857 |
| E9 | §2.3.2, CS-DM2 conservador, justificação | "R² > 0,15. Exige uma redução mínima…" | "Exige uma redução mínima…" (o "R² > 0,15." está repetido) |
| E10 | §3.4.5 e §4.2.1 | "Consolidação pela mediana" dos 60 timestamps duplicados | Os 60 pares são cópias exatas (os três sinais iguais), por isso a mediana equivale a manter um dos registos |
| E11 | §1.1 (Fase 6) e Tabela 7 | Deployment = "relatório em linguagem clínica acessível, apresentação final" e "Produzir relatório final" | No enunciado, o Deployment é o Projeto 2: um sistema de BI com base de dados/DW, ETL, componente analítica com os modelos do Projeto 1 e dashboards de KPI, com demonstração entre 11 e 16/01/2027 e relatório até 17/01/2027 |
| E12 | §2.3.1 (ODM1) e Terminologia, "Perfil de risco" | "Identificar perfis clínicos de risco"; perfil que permite "antecipar a probabilidade de eventos adversos" | "Identificar perfis fisiológicos"; a associação dos perfis a risco não é estabelecida pelo agrupamento e requer validação com outcomes (ON1, CS-N1). A definição da Terminologia contradiz também a do Glossário |
| E13 | §2.2.1 e §3.1.1 | "As Diretrizes do projeto preveem três ficheiros (…) não foi disponibilizado pelo serviço" | O documento `Diretrizes-1.docx` da unidade curricular refere efetivamente três ficheiros (`1_sinais_vitais_por_hora.csv`, `2_sinais_vitais_por_dia.csv` e `3_patologias_por_dia.csv`), mas apenas dois (`1_sinais_vitais_por_hora-1.csv` e `3_patologias_por_dia-1.csv`) foram disponibilizados para o projeto; a ausência do ficheiro diário de sinais vitais constitui uma limitação documental da informação recebida |
| E14 | §2.2.1 e §2.2.5 | "Computador pessoal"; esforço de "40 a 60 horas" | Completa a E1: "computadores pessoais dos quatro elementos"; o esforço de 40 a 60 horas foi estimado para uma pessoa e não reflete o trabalho de um grupo de quatro |
| E15 | Capa | "2026/27 - Outubro de 2026" | "2026/27 - Novembro de 2026": o relatório inclui o Data Understanding e o Data Preparation, entregues em novembro |
| E16 | §3.4 e §4.2.1 (qualidade dos dados) | "242 registos excluídos por limites fisiológicos" | Os 242 registos excluídos (2,5% de 9 857) repartem-se em **149 com valores em falta** (64 FC, 44 SpO₂, 42 perfusão; 1 com dois campos em falta), **78 fora dos intervalos definidos** (27 SpO₂, 23 perfusão, 20 FC, 8 horas inválidas) e **15 não numéricos** (7 FC, 5 perfusão, 3 SpO₂) |

Duas passagens do relatório entregue não estão erradas, mas precisam de ser clarificadas face ao enunciado:

- **Classificação retrospetiva.** O enunciado pede para prever a patologia. O modelo prevê-a, mas com preditores do episódio completo, por isso não serve para antecipar o diagnóstico. É uma escolha para evitar fuga de informação temporal (§4.5.3 do relatório entregue) e não uma redução do objetivo do enunciado.
- **Agrupamento "em termos de condições clínicas".** As condições clínicas são representadas pelo perfil fisiológico (SpO₂, frequência cardíaca e perfusão), e os grupos obtidos são depois comparados com a patologia (secção 3.1.1).

### 3.3 Determinar os Próximos Passos

#### 3.3.1 Ações Possíveis

**Tabela 29 - Ações possíveis, com vantagens e desvantagens**

| # | Ação | Vantagens | Desvantagens |
| --- | --- | --- | --- |
| A | Avançar para o deployment (Projeto 2) com os modelos aprovados | Cumpre o enunciado (pelo menos um modelo no BI); perfis e leitura respiratória interpretáveis num dashboard | Desempenho modesto; exige avisos claros de uso exploratório |
| B | Nova iteração de modelação com features temporais intra-episódio | Pode melhorar o ON2 e o ON3 | Pouco tempo até à entrega; aumenta o otimismo de seleção com 39 a 40 episódios |
| C | Reformular o ON2 como triagem binária | Há sinal (LogReg AUC 0,64 em CV; SpO₂ mínima AUC 0,75 *in-sample*, sem CV); clinicamente mais útil | Altera um objetivo já entregue; a regra da SpO₂ mínima é exploratória *in-sample* e encontrada depois de ver os dados |
| D | Novo projeto com mais episódios e outcomes clínicos | Resolve a limitação estrutural | Fora do âmbito e do calendário |

#### 3.3.2 Potencial de Deployment

**Tabela 30 - Resultados a integrar no BI do Projeto 2**

| Resultado | Vai para o BI? | Aviso a apresentar |
| --- | --- | --- |
| Perfil fisiológico (`clu_kmeans_k2`) | Sim | "Perfil descritivo; não é uma escala de risco" |
| Grupo de patologia compatível (`cls_C_knn5`) | Sim, como leitura de apoio | "Associação retrospetiva; erra em cerca de 1 em cada 3 episódios" |
| Probabilidade de perfil respiratório (`cls_D_rf`) | Opcional, marcado como experimental | "Não supera o número de registos do episódio (AUC 0,64 vs 0,65); não significativo (p = 0,12)" |
| Regra da raiz da árvore (SpO₂ mínima ≤ 94%) | Sim, como explicação | "Não é um protocolo clínico" |
| Risco de dessaturação futura (parte 1 / SpO₂ mínima nas 24 horas) | Opcional, marcado como experimental | "Hipótese a validar prospetivamente" |
| Duração do internamento (`reg_los_rf`) | Não | — |
| Regressão da magnitude (`reg_ridge_log1p`) | Não | — |

#### 3.3.3 Decisão

A decisão é **avançar para o deployment (A) e recomendar a reformulação do ON2 (C)**:

1. **A - Avançar para o Projeto 2** com os modelos aprovados na secção 3.1.5. Cumprem o mínimo de negócio no ON1 e, parcialmente, no ON3, e o enunciado exige pelo menos um modelo no BI.
2. **C - Recomendar** a reformulação do ON2 como triagem binária, sem reescrever o BU entregue. Fica como novo objetivo de negócio e, se houver tempo, como indicador experimental no BI.
3. **B e D não avançam agora:** a B aumentaria o otimismo de seleção sem resolver a dimensão da amostra, e a D fica como recomendação para futuros projetos.

**Justificação:** os resultados não justificam outra iteração completa, porque o limite é a dimensão da amostra e não a técnica, e os modelos aprovados já têm um uso possível com os avisos adequados. A reformulação do ON2 aproveita o único sinal encontrado na regressão.

O BU planeava a Fase 6 (Deployment) para 07/12 a 19/12/2026. No enunciado, esta fase corresponde ao Projeto 2 (sistema de BI), com entrega a 17/01/2027, e o plano foi ajustado em conformidade.

### 3.4 Síntese da Fase de Evaluation

- **ON1** é atingido em grande parte: os perfis são interpretáveis e estáveis entre algoritmos, faltando a validação clínica.
- **ON3** é atingido parcialmente, apenas com as patologias agrupadas e com sinal fraco.
- **ON2** não é atingido: nem a duração do internamento (pedida no enunciado e medida pelo *proxy* `los_dias` da monitorização) nem a magnitude da carga são previsíveis com as primeiras 24 horas. A avaliação identificou, no entanto, uma reformulação com sinal: a triagem binária às 24 horas.
- **CS-N4** é cumprido com o resumo para a equipa clínica (Anexo A).
- Foram aprovados dois modelos para o Projeto 2 (k-Means e kNN da formulação C), com uso exploratório e avisos de incerteza, e três resultados como candidatos experimentais (Random Forest da formulação D, parte 1 do modelo em duas partes e regra da SpO₂ mínima). O Random Forest da formulação D passou a candidato porque não supera o número de registos sozinho e não é significativo (p = 0,12).
- Os perfis e a classificação dependem em parte da duração da monitorização (mediana de 21 vs 5,5 dias entre perfis). A importância por permutação confirma a SpO₂ mínima como a variável mais informativa, e o limiar da formulação D foi fixado para uma sensibilidade de 81% na classe respiratória.
- A revisão do processo identificou as principais fragilidades (validação da Iteração 1, otimismo de seleção, decisões tardias de reformulação) e confirmou a reprodutibilidade integral do pipeline.

---

## 4. Conclusão

Este relatório desenvolveu as fases de Modeling e Evaluation do CRISP-DM, concluindo o Projeto 1 do AASE. Os principais resultados são:

- **Iteração como parte do método:** a primeira iteração de modelação falhou e revelou problemas de avaliação; a segunda corrigiu-os e incluiu um regresso à Data Preparation para reformular o alvo de classificação.
- **Avaliação robusta para uma amostra pequena:** validação cruzada estratificada repetida (escolhida depois de comparar seis protocolos, incluindo o LOO), *nested CV*, testes de permutação e métricas adequadas ao desequilíbrio (Kappa, BalAcc, AUC) substituíram o holdout único, que se mostrou instável.
- **ON1 atingido em grande parte (validação clínica pendente):** dois perfis fisiológicos interpretáveis, um estável e um com dessaturações recorrentes, este último mais associado a doença respiratória; sem outcomes clínicos nem revisão por neonatologista, representam perfis fisiológicos descritivos e não uma escala validada de risco clínico.
- **ON2 não atingido:** a duração do internamento, alvo do enunciado (medida pelo *proxy* `los_dias` da monitorização), não é previsível com os sinais vitais das primeiras 24 horas (MAE 6,30 vs 6,35 dias da mediana). A magnitude da dessaturação futura não é previsível acima de "prever zero", por causa de um alvo zero-inflated, dominado por um episódio e dependente da duração da monitorização. A ocorrência de dessaturação futura tem sinal modesto e simples de explicar (SpO₂ mínima nas primeiras 24 horas, hipótese exploratória a validar).
- **ON3 parcialmente atingido (exploratório e retrospetivo):** com as patologias agrupadas, os sinais vitais apresentam associação fraca acima do acaso (C-kNN Kappa 0,26 com hiperparâmetros fixos, 0,19 em *nested CV*, p = 0,040 nominal, não significativo após correção de Bonferroni); não distinguem patologias específicas (nas 6 patologias só a DMH é reconhecida).
- **A oxigenação é o sinal dominante:** a SpO₂ mínima e a sua variabilidade são as variáveis mais informativas nos três objetivos; a importância por permutação confirma a SpO₂ mínima. Parte do sinal acompanha, no entanto, a duração da monitorização.
- **Modelos aprovados para o BI:** o k-Means e o kNN da formulação C seguem para o Projeto 2, com uso exploratório e retrospetivo e com a incerteza sempre visível. O Random Forest da formulação D, a parte 1 do modelo em duas partes e a regra da SpO₂ mínima ficam como candidatos experimentais.
- **Limitação estrutural:** todos os resultados estão condicionados pela dimensão da amostra (39 a 47 episódios), pela ausência de outcomes clínicos e pela falta de validação por um especialista.

## 5. Próximos Passos

A fase seguinte do CRISP-DM é o Deployment, desenvolvido no Projeto 2 (sistema de BI, entrega a 17/01/2027):

- **Deployment dos modelos aprovados:** integrar o perfil fisiológico e o grupo de patologia compatível na componente analítica do BI, com os avisos da Tabela 30.
- **Indicador experimental de triagem:** se houver tempo, incluir o risco de dessaturação após 24 horas, marcado como hipótese a validar.
- **Indicadores (KPI) orientados pela oxigenação:** carga de dessaturação normalizada por hora monitorizada, percentagem de horas com SpO₂ < 90% e SpO₂ mínima por episódio.
- **Validação clínica:** apresentar os perfis e as regras a um neonatologista e registar o seu parecer (CS-N1, CS-N4).
- **Monitorização e manutenção:** reavaliar os modelos com dados de novas épocas (validação temporal) antes de qualquer generalização.

---

## Anexo A - Resumo para a Equipa de Neonatologia (CS-N4)

> Este resumo destina-se a profissionais de saúde sem formação em análise de dados. Os resultados são **exploratórios**: baseiam-se em 47 internamentos de um só serviço e **não devem ser usados para decisões clínicas individuais**.

**O que fizemos.** Analisámos os registos horários de saturação de oxigénio (SpO₂), frequência cardíaca e índice de perfusão de 47 internamentos entre janeiro e abril de 2024, e as patologias registadas em 39 deles. Fizemos quatro perguntas: há grupos de recém-nascidos com perfis diferentes? As primeiras 24 horas permitem prever quanto tempo um recém-nascido vai ficar internado? E quanto vai dessaturar depois? O perfil de sinais vitais é compatível com a patologia registada?

**1. Há dois perfis de recém-nascidos.**

**Tabela 31 - Os dois perfis de recém-nascidos, em linguagem clínica**

| | Perfil estável | Perfil com dessaturações |
| --- | --- | --- |
| Internamentos | 36 (cerca de 3 em cada 4) | 11 (cerca de 1 em cada 4) |
| SpO₂ média | 96,7% | 94,8% |
| SpO₂ mais baixa registada (média) | 92,4% | 87,2% |
| Horas com SpO₂ < 90% | quase nunca (0,04%) | 2,5% das horas |
| Frequência cardíaca média | 139 bpm | 151 bpm |
| Com patologia respiratória (DMH, DBP) | 57% | 89% |

Existe um grupo de recém-nascidos que dessatura repetidamente, com frequência cardíaca mais alta e mais frequentemente com doença respiratória. É o que seria de esperar clinicamente, e a análise confirma-o nos nossos dados. Isto **não** é uma escala de risco: não tivemos acesso a complicações, ventilação ou evolução clínica. Os recém-nascidos deste perfil estiveram também mais tempo monitorizados (mediana de 21 dias, contra 5,5), o que explica parte das diferenças.

**2. Não é possível prever a duração do internamento com as primeiras 24 horas.** Nenhum modelo foi melhor do que assumir a duração típica (cerca de 7 dias). A duração depende de fatores que não estão nos dados, como a idade gestacional, o peso ao nascer ou o suporte respiratório. A duração foi medida pelo tempo de monitorização, porque os dados não têm datas de admissão e alta.

**3. Não é possível prever *quanto* um recém-nascido vai dessaturar.** Com as primeiras 24 horas, nenhum modelo foi melhor do que assumir "não vai dessaturar". 7 em cada 10 recém-nascidos não voltaram a dessaturar depois das 24 horas, um único internamento concentrou cerca de 60% de todas as dessaturações, e quanto mais tempo um recém-nascido esteve monitorizado, mais dessaturações acumulou. O que se encontrou de útil: é possível estimar, com fiabilidade modesta, **se** um recém-nascido vai voltar a dessaturar, e o melhor indicador é **a SpO₂ mais baixa nas primeiras 24 horas**. É uma hipótese a confirmar com novos dados, não uma regra validada.

**4. O perfil distingue doença respiratória, mas não a patologia específica.** Não é possível distinguir DMH, icterícia, CMV, anemia, DBP ou PCA: há casos demasiado raros e várias destas doenças não alteram a saturação nem a frequência cardíaca. Agrupando em respiratória vs não respiratória, o perfil acerta melhor do que o acaso, mas erra em cerca de 1 em cada 3 internamentos. A regra mais estável é: **SpO₂ mais baixa ≤ 94%** associada a doença respiratória. Trata-se de uma associação observada a posteriori, útil para rever casos semelhantes, e não de um diagnóstico precoce.

**Mensagem principal.** Os sinais vitais que o serviço já recolhe contêm informação sobre a **oxigenação** que separa um grupo de recém-nascidos que dessatura repetidamente e que está associado a doença respiratória. Com o número de internamentos disponível, **não** são suficientes para prever a gravidade futura nem para identificar a patologia. Para ir mais longe seriam necessários mais internamentos, dados de evolução clínica, idade gestacional, peso ao nascer, suporte respiratório e a revisão destes perfis por um neonatologista da equipa.

---

## Anexo B - Comparação de Protocolos de Validação

Comparação feita na regressão (ODM2), com os mesmos modelos e as 5 features clínicas, n = 40 (12 com dessaturação futura). Os protocolos aleatórios foram repetidos 100 vezes com seeds diferentes. O objetivo foi escolher **o protocolo mais fiável para o menor custo**, e não o que dá o MAE mais baixo. Script: `05_evaluation/comparar_protocolos_validacao.py`.

**Tabela 32 - MAE, dispersão e custo de cada protocolo de validação**

| Modelo | Protocolo | Treinos | Tempo por avaliação | MAE médio | P5 – P95 |
| --- | --- | ---: | ---: | ---: | --- |
| Baseline (mediana) | LOO | 40 | 20 ms | 3,45 | 3,45 – 3,45 |
| | Holdout 80/20 | 1 | 0,4 ms | 3,89 | 0,01 – 12,35 |
| | Holdout 80/20 estratificado | 1 | 0,6 ms | 2,83 | 0,12 – 11,00 |
| | **Stratified 5-Fold** | 5 | 2 ms | **3,45** | 3,45 – 3,45 |
| Ridge + `log1p` | LOO | 40 | 82 ms | 3,79 | 3,79 – 3,79 |
| | Holdout 80/20 | 1 | 2 ms | 50,54* | 0,65 – 12,44 |
| | Holdout 80/20 estratificado | 1 | 2 ms | 3,32 | 0,59 – 11,64 |
| | 5-Fold sem estratificação | 5 | 10 ms | 104,18* | 3,68 – 3,99 |
| | **Stratified 5-Fold** | 5 | 11 ms | **3,80** | 3,66 – 3,98 |
| | Stratified 10-Fold | 10 | 20 ms | 3,79 | 3,70 – 3,91 |
| Random Forest + `log1p` | LOO | 40 | **6,18 s** | 3,85 | 3,85 – 3,85 |
| | Holdout 80/20 estratificado | 1 | 0,15 s | 3,30 | 0,68 – 11,67 |
| | **Stratified 5-Fold** | 5 | **0,76 s** | **3,85** | 3,72 – 4,03 |
| | Stratified 10-Fold | 10 | 1,54 s | 3,83 | 3,76 – 3,90 |

\* Média puxada por uma única divisão (em 100) em que o treino quase não tinha episódios positivos e a inversa do `log1p` gerou previsões absurdas (MAE máximo de 4 626 no holdout e 9 118 no 5-Fold). A estratificação elimina este problema.

Percentagem das avaliações em que o Ridge + `log1p` parece melhor do que a baseline, ou seja, em que a conclusão do ODM2 se inverte: **15%** no holdout 80/20, **4%** no holdout estratificado e **0%** no LOO e em todas as variantes de K-Fold.

![Figura 17 - Estabilidade e custo dos protocolos de validação](figuras/fig15_protocolos_validacao.png)

**Figura 17 - MAE em 100 repetições de cada protocolo (esquerda) e tempo por avaliação completa do Random Forest (direita)**

**Conclusão.** O Stratified 5-Fold reproduz o resultado do LOO com 8 vezes menos custo e com uma medida de incerteza; o holdout 80/20 depende da divisão ao ponto de inverter a conclusão. A escolha segue a recomendação das aulas (K = 5 a 10 para datasets pequenos) e torna o plano de teste uniforme entre a regressão e a classificação.

---

## Anexo C - Classificação Multi-rótulo e Explicações Locais

### C.1 Classificação multi-rótulo

Um episódio pode ter várias patologias ao longo do internamento: 22 dos 39 episódios com patologia têm mais do que uma. A icterícia, por exemplo, aparece em 21 episódios, mas só é a predominante em 7. Testou-se por isso uma formulação que responde diretamente a *"predict pathology"*: **um classificador binário por patologia** ("este episódio teve esta patologia?"). As regras foram fixadas antes de correr (`05_evaluation/07_comparacoes_adicionais.ipynb`):

- só patologias com pelo menos 8 episódios positivos e 8 negativos, o que deixa a DMH (28) e a icterícia (21);
- as 6 features clínicas do ODM3;
- *nested CV*: o ciclo interno (Stratified 4-Fold) escolhe entre regressão logística (C ∈ {0,1; 1}) e Random Forest (profundidade ∈ {2; 4}) pela AUC; o ciclo externo (Stratified 5-Fold × 5 repetições) mede a AUC;
- comparação com o número de registos sozinho, por causa da dependência da duração da monitorização (secção 2.4.5). Esta AUC é calculada na amostra completa e independentemente do sentido (o maior de AUC e 1 − AUC), por isso está favorecida face à do modelo.

**Tabela 33 - Classificação multi-rótulo: AUC por patologia**

| Patologia | Episódios positivos | AUC em *nested CV* (DP) | Só `n_registos` (amostra completa, independentemente do sentido) |
| --- | --- | --- | --- |
| Doença das Membranas Hialinas | 28 | 0,39 (0,04) | 0,53 |
| Icterícia Neonatal | 21 | 0,38 (0,09) | 0,73 |

![Figura 18 - Classificação multi-rótulo](figuras/fig18_multirrotulo.png)

**Figura 18 - AUC de um classificador binário por patologia (nested CV) face ao acaso e ao número de registos sozinho (amostra completa, independentemente do sentido)**

Nenhum dos dois classificadores tem sinal: as AUC ficam abaixo de 0,5, um efeito conhecido da validação cruzada com amostras muito pequenas, quando não há relação entre as variáveis e o alvo. A presença de icterícia está associada à **duração da monitorização** (AUC 0,73 só com o número de registos; os episódios com icterícia são mais curtos), e não ao perfil de SpO₂, FC e perfusão. Confirma-se a conclusão da formulação A: com estes sinais e esta amostra, as patologias específicas não são previsíveis.

### C.2 Explicações locais por episódio (SHAP)

A importância por permutação (secção 2.4.6) explica os modelos em média. O dashboard do Projeto 2 precisa de explicar **cada previsão** ("porque é que este episódio foi classificado como respiratório?"). Para isso calcularam-se os valores SHAP, que decompõem a probabilidade prevista numa soma de contribuições das variáveis a partir da probabilidade média do modelo: `TreeExplainer` (exato) para o `cls_D_rf` e `KernelExplainer` (aproximado, com 10 protótipos como fundo) para o `cls_C_knn5`. Os valores de todos os episódios estão em `05_evaluation/shap_por_episodio.csv`, pronto a ser lido pelo BI.

![Figura 19 - SHAP do Random Forest da formulação D](figuras/fig19_shap.png)

**Figura 19 - Valores SHAP do Random Forest da formulação D: todos os episódios, com a cor a indicar o valor da variável (esquerda), e decomposição da previsão de um episódio, o EP026, de 0,50 para 0,89 (direita)**

No EP026, a probabilidade de perfil respiratório sobe de 0,50 para 0,89 sobretudo pela FC média elevada (152,6 bpm), pela percentagem de horas em dessaturação (7,8%) e pela SpO₂ mínima baixa (84,4%). No conjunto dos episódios, valores baixos de SpO₂ mínima empurram para a classe respiratória e valores altos para a não respiratória, o que é coerente com a regra da raiz da árvore (Tabela 11).

Os modelos explicados são os finais, treinados com os 39 episódios, por isso o SHAP descreve o que o modelo **usa** e não o que **generaliza**. Por isso a ordem das variáveis no SHAP (média de |SHAP|: `sat_o2_min` 0,08, `puls_rate_mean` 0,07, `sat_o2_std` 0,07) se aproxima da importância por impureza e não da importância por permutação, em que só a `sat_o2_min` se destaca. No BI, as explicações SHAP devem ser apresentadas com o mesmo aviso de incerteza dos modelos (secção 3.1.5).

