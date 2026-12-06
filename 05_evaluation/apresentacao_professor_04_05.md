# AASE — O que fizemos nas Fases 4 (Modeling) e 5 (Evaluation)

> **Documento de trabalho.** A referência é `05_evaluation/AASE_Modeling_Evaluation.md`.

**Grupo 2** · Apresentação ao professor · dezembro de 2026
Detalhe completo: [`AASE_Modeling_Evaluation.md`](AASE_Modeling_Evaluation.md)

> Cada passo do CRISP-DM está descrito em três linhas: **o que fizemos**, **porquê** e **output**. Os resultados estão resumidos no fim.
>
> **Contexto:** 3 objetivos (agrupamento, regressão, classificação) e só **39 a 47 episódios**. Quase todas as decisões vêm desta limitação.
>
> **Alinhamento com o enunciado:** a regressão principal é a **duração do internamento** (*length of stay*) e a classificação principal são as **6 patologias**, como pede o enunciado. A carga de dessaturação (escolha do nosso BU) e os grupos de patologias ficam como análises complementares.

---

## Fase 4 — Modeling

### 4.1 Selecionar técnicas

- **O que fizemos:** usámos modelos simples para cada objetivo:
  - agrupamento: k-Means, confirmado por Ward;
  - regressão (duração do internamento e carga de dessaturação): Ridge, Poisson, árvores, Random Forest;
  - classificação: kNN, árvore de decisão, Random Forest.

  Verificámos nos dados os pressupostos de cada técnica (escala, normalidade, colinearidade).
- **Porquê:** com cerca de 40 episódios, modelos complexos (redes neuronais) teriam mais parâmetros do que dados. Além disso, os clínicos precisam de perceber o modelo (CS-N4), por isso preferimos árvores com regras e perfis legíveis.
- **Output:** uma técnica principal por objetivo, a tabela de pressupostos verificados e a lista de técnicas excluídas com justificação (MLP, SMOTE, PCA).

### 4.2 Gerar o plano de teste

- **O que fizemos:** trocámos o holdout 80/20 por **Stratified 5-Fold repetido 10 vezes** na regressão e na classificação. Antes de escolher, **comparámos seis protocolos** (LOO, holdout 80/20 simples e estratificado, 5-Fold e 10-Fold), com 100 repetições cada, e escolhemos o mais fiável pelo menor custo. O LOO fica como verificação. Medimos sempre contra uma **baseline** e acrescentámos **nested CV** e **teste de permutação**.
- **Porquê:** na Iteração 1, o holdout tinha 7 a 8 episódios de teste e os números dependiam da sorte da divisão. Repetindo-o 500 vezes, só a baseline varia entre MAE 0 e 15 (gráfico abaixo). O LOO usa todos os episódios para testar. A nested CV evita o otimismo de escolher a melhor configuração e avaliá-la nos mesmos dados. A permutação diz se o resultado é melhor do que o acaso.
- **Output:** um protocolo de teste por objetivo, com métrica principal (silhueta, MAE, Kappa) e teste contra o acaso.

![Instabilidade do holdout](figuras/fig01_holdout_instavel.png)

**Porquê Stratified 5-Fold e não LOO nem 80/20?** O LOO dá o mesmo resultado (MAE 3,79 vs 3,80), mas treina 40 modelos: é 8× mais caro (6,2 s vs 0,8 s com Random Forest). O 80/20, mesmo estratificado, inverte a conclusão (o Ridge pareceria bater a baseline) em 4–15% das divisões. O 5-Fold é o "padrão da indústria" (K = 5 a 10) dos slides das aulas. Detalhe: relatório §2.2.3 e Anexo B.

![Comparação de protocolos de validação](figuras/fig15_protocolos_validacao.png)

### 4.3 Construir os modelos

- **O que fizemos:**
  - Reduzimos as features de 14–16 para **5–6 escolhidas por critério clínico**.
  - **Voltámos à Data Preparation** duas vezes: para criar o dataset da **duração do internamento** (preditores só das primeiras 24 h, sem fuga de informação) e para agrupar as 6 patologias em grupos clínicos: 3 grupos (C) ou respiratória vs não respiratória (D).
  - Mantivemos a classificação nas **6 patologias** (formulação A), com um modelo fixado a priori (kNN k = 5) e LOO, porque é a pergunta do enunciado.
  - Fixámos os parâmetros com justificação, por exemplo k = 2, árvore com profundidade 3 e pesos balanceados.
- **Porquê:**
  - 16 features para 40 episódios, muito correlacionadas entre si, levam a sobreajuste.
  - 3 das 6 patologias tinham 1 ou 2 episódios: o modelo de 6 classes só reconhece a DMH. O agrupamento já estava previsto como contingência no BU.
  - Na duração do internamento, usámos só as primeiras 24 h: prever a duração com dados de todo o internamento seria batota (o nº de registos tem r = 0,998 com a duração).
  - Rejeitámos o SMOTE porque inventaria "bebés sintéticos" a partir de 1 ou 2 casos reais.
- **Output:** 8 modelos guardados (`.joblib` + metadados) em `04_modeling/modelos/`, prontos para o Projeto 2, e a descrição de cada um (perfis, regras da árvore, importância das variáveis).

### 4.4 Avaliar os modelos

- **O que fizemos:** comparámos os métodos **dentro de cada objetivo** (mesmo alvo, mesma métrica, mesma validação) e avaliámos o melhor contra o critério técnico do BU (CS-DM) desse objetivo. Não comparamos modelos de objetivos ou formulações diferentes, porque seguem regras diferentes. Na classificação, acrescentámos o **Kappa** como critério revisto.
- **Porquê:**
  - Os critérios do BU foram definidos antes de modelar, como "claramente melhor do que uma estratégia ingénua" (por exemplo, MAE 10% abaixo de "prever sempre zero").
  - O Kappa entrou porque, com 2 classes, o acaso já dá F1 ≈ 0,49, e o critério com F1 deixou de distinguir.
  - Como o Kappa foi acrescentado depois de vermos os resultados, mostramos sempre os dois critérios lado a lado.
- **Output:** uma comparação de métodos por objetivo, com um painel independente por problema (gráfico abaixo), o veredicto face aos CS-DM e a documentação da passagem da Iteração 1 para a Iteração 2.

![Comparação de métodos dentro de cada objetivo](figuras/fig06_comparacao_metodos.png)

---

## Fase 5 — Evaluation

### 5.1 Avaliar os resultados

- **O que fizemos:** avaliámos os resultados face aos **objetivos de negócio** (CS-N1 a CS-N4), e não só às métricas. Escolhemos os modelos aprovados e listámos as outras descobertas (por exemplo: o alvo de regressão é 70% zeros e um único episódio concentra 62% da carga).
- **Porquê:** é o que distingue a Fase 5 da Fase 4. A pergunta deixa de ser "a métrica passa?" e passa a ser "o serviço de neonatologia consegue usar isto?". Para cumprir o CS-N4, escrevemos também um resumo em linguagem clínica.
- **Output:** um veredicto por objetivo, a lista de modelos aprovados com o respetivo uso no BI (gráfico abaixo), as descobertas e um resumo para a equipa clínica.

![Modelos aprovados](figuras/fig14_modelos_aprovados.png)

### 5.2 Rever o processo

- **O que fizemos:** revimos cada fase com as três perguntas do CRISP-DM: era necessária, foi bem feita, como podia ter sido melhor? Também corremos todo o pipeline do zero (DU → DP → Modeling) num ambiente limpo.
- **Porquê:** para garantir que os números do relatório são reprodutíveis e para identificar erros do próprio processo.
- **Output:** os resultados reproduzem-se de forma idêntica e os 33 testes passam (garantem integridade dos dados e do pipeline, sem substituir a validação estatística ou clínica). Ficou também uma lista de atividades em falta e uma autocrítica: o protocolo da Iteração 2 devia ter sido usado desde o início.

### 5.3 Determinar os próximos passos

- **O que fizemos:** listámos as ações possíveis, com prós e contras, e decidimos.
- **Porquê:** o limite é a dimensão da amostra e não a técnica. Mais uma iteração de modelação só aumentaria o otimismo de seleção.
- **Output:** a decisão é **avançar para o Projeto 2 (BI)** com os modelos aprovados e propor reformular o ON2 como triagem binária.

---

## Resultados (resumo)

| Objetivo | Resultado |
|---|---|
| ON1: perfis fisiológicos | ✅ Em grande parte: dois perfis descritivos, estável e com dessaturações (silhueta 0,355; sem validação clínica de risco; parte da diferença acompanha a duração da monitorização) |
| ON2: duração do internamento (enunciado) | ❌ As primeiras 24 h não preveem a duração (*proxy* da monitorização, `los_dias`): o melhor modelo (RF) empata com a mediana (MAE 6,30 vs 6,35 dias; p = 0,14) |
| ON2: severidade futura (complementar) | ❌ Não se prevê *quanto* vai dessaturar; a ocorrência binária tem sinal modesto em CV (LogReg AUC 0,64, Stratified 5-Fold × 10) e na regra univariada exploratória da SpO₂ mínima às 24h (AUC 0,75 *in-sample* em n = 40, sem CV — não comparável diretamente com métricas em CV) |
| ON3: 6 patologias (enunciado) | ❌ Acima do acaso (Kappa 0,17, p = 0,04), mas só reconhece a DMH (96%); 0% em CMV, anemia, DBP e PCA |
| ON3: grupos de patologias (retrospetivo) | 🟡 Parcial e exploratório: C-kNN Kappa 0,26 fixo, 0,19 em *nested CV* (p = 0,040 nominal, n.s. após Bonferroni); D-RF p = 0,12, equivalente a `n_registos` |

**Conclusão:** há sinal clínico nos sinais vitais, e está na **oxigenação**. Chega para descrever perfis, mas não para prever a duração do internamento, a gravidade nem a patologia específica com tão poucos episódios. A duração depende de variáveis que não temos (idade gestacional, peso ao nascer, suporte ventilatório).

---

## Perguntas

1. **Ranking entre grupos:** os melhores modelos de cada grupo são comparados com que métrica e que protocolo? Para as duas perguntas do enunciado temos `reg_los_rf` (*length of stay*, MAE em dias) e `cls_A_knn5` (6 patologias, Kappa/F1-macro).
2. É aceitável acrescentar o **Kappa** como critério revisto, apresentando sempre também o original?
3. O **agrupamento das patologias** é aceitável como análise complementar, ao lado das 6 patologias?
4. Podemos propor a **triagem às 24h** como novo objetivo, sem reescrever o BU já entregue?
