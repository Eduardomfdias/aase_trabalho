# AASE — O que fizemos nas Fases 4 (Modeling) e 5 (Evaluation)

**Grupo 2** · Apresentação ao professor · dezembro de 2026
Detalhe completo: [`AASE_Modeling_Evaluation.md`](AASE_Modeling_Evaluation.md)

> Cada passo do CRISP-DM está descrito em três linhas: **o que fizemos**, **porquê** e **output**. Os resultados estão resumidos no fim.
>
> **Contexto:** 3 objetivos (agrupamento, regressão, classificação) e só **39 a 47 episódios**. Quase todas as decisões vêm desta limitação.

---

## Fase 4 — Modeling

### 4.1 Selecionar técnicas

- **O que fizemos:** usámos modelos simples para cada objetivo:
  - agrupamento: k-Means, confirmado por Ward;
  - regressão: Ridge, Poisson, árvores;
  - classificação: kNN, árvore de decisão, Random Forest.

  Verificámos nos dados os pressupostos de cada técnica (escala, normalidade, colinearidade).
- **Porquê:** com cerca de 40 episódios, modelos complexos (redes neuronais) teriam mais parâmetros do que dados. Além disso, os clínicos precisam de perceber o modelo (CS-N4), por isso preferimos árvores com regras e perfis legíveis.
- **Output:** uma técnica principal por objetivo, a tabela de pressupostos verificados e a lista de técnicas excluídas com justificação (MLP, SMOTE, PCA).

### 4.2 Gerar o plano de teste

- **O que fizemos:** trocámos o holdout 80/20 por **LOO** na regressão e por **Stratified 5-Fold repetido 10 vezes** na classificação. Medimos sempre contra uma **baseline** e acrescentámos **nested CV** e **teste de permutação**.
- **Porquê:** na Iteração 1, o holdout tinha 7 a 8 episódios de teste e os números dependiam da sorte da divisão. Repetindo-o 500 vezes, só a baseline varia entre MAE 0 e 15 (gráfico abaixo). O LOO usa todos os episódios para testar. A nested CV evita o otimismo de escolher a melhor configuração e avaliá-la nos mesmos dados. A permutação diz se o resultado é melhor do que o acaso.
- **Output:** um protocolo de teste por objetivo, com métrica principal (silhueta, MAE, Kappa) e teste contra o acaso.

![Instabilidade do holdout](figuras/fig01_holdout_instavel.png)

### 4.3 Construir os modelos

- **O que fizemos:**
  - Reduzimos as features de 14–16 para **5–6 escolhidas por critério clínico**.
  - **Voltámos à Data Preparation** para agrupar as 6 patologias em grupos clínicos: 3 grupos (C) ou respiratória vs não respiratória (D).
  - Fixámos os parâmetros com justificação, por exemplo k = 2, árvore com profundidade 3 e pesos balanceados.
- **Porquê:**
  - 16 features para 40 episódios, muito correlacionadas entre si, levam a sobreajuste.
  - 3 das 6 patologias tinham 1 ou 2 episódios: não dá para aprender nem para avaliar. O agrupamento já estava previsto como contingência no BU.
  - Rejeitámos o SMOTE porque inventaria "bebés sintéticos" a partir de 1 ou 2 casos reais.
- **Output:** 6 modelos guardados (`.joblib` + metadados) em `04_modeling/modelos/`, prontos para o Projeto 2, e a descrição de cada um (perfis, regras da árvore, importância das variáveis).

### 4.4 Avaliar os modelos

- **O que fizemos:** ordenámos todos os modelos de cada objetivo pela métrica principal e comparámo-los com os critérios técnicos do BU (CS-DM). Na classificação, acrescentámos o **Kappa** como critério revisto.
- **Porquê:**
  - Os critérios do BU foram definidos antes de modelar, como "claramente melhor do que uma estratégia ingénua" (por exemplo, MAE 10% abaixo de "prever sempre zero").
  - O Kappa entrou porque, com 2 classes, o acaso já dá F1 ≈ 0,49, e o critério com F1 deixou de distinguir.
  - Como o Kappa foi acrescentado depois de vermos os resultados, mostramos sempre os dois critérios lado a lado.
- **Output:** um ranking de modelos por objetivo (gráfico abaixo), o veredicto face aos CS-DM e a documentação da passagem da Iteração 1 para a Iteração 2.

![Ranking dos modelos](figuras/fig06_ranking_modelos.png)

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
- **Output:** os resultados reproduzem-se de forma idêntica e os 30 testes passam. Ficou também uma lista de atividades em falta e uma autocrítica: o protocolo da Iteração 2 devia ter sido usado desde o início.

### 5.3 Determinar os próximos passos

- **O que fizemos:** listámos as ações possíveis, com prós e contras, e decidimos.
- **Porquê:** o limite é a dimensão da amostra e não a técnica. Mais uma iteração de modelação só aumentaria o otimismo de seleção.
- **Output:** a decisão é **avançar para o Projeto 2 (BI)** com os modelos aprovados e propor reformular o ON2 como triagem binária. A competição Kaggle fica por decidir.

---

## Resultados (resumo)

| Objetivo | Resultado |
|---|---|
| ON1: perfis fisiológicos | ✅ Em grande parte: dois perfis claros, estável e com dessaturações (silhueta 0,355) |
| ON2: severidade futura | ❌ Não se prevê *quanto* vai dessaturar, mas a SpO₂ mínima às 24h indica *se* vai voltar a dessaturar (AUC 0,75) |
| ON3: apoio ao diagnóstico | 🟡 Parcial: distingue respiratória de não respiratória acima do acaso, mas de forma fraca (Kappa 0,26–0,30) |

**Conclusão:** há sinal clínico nos sinais vitais, e está na **oxigenação**. Chega para descrever perfis, mas não para prever a gravidade nem a patologia específica com tão poucos episódios.

---

## Perguntas

1. **Kaggle:** o enunciado pede *length of stay* e a patologia, e o nosso BU usa a carga de dessaturação e grupos de patologia. Fazemos um modelo à parte só para a submissão?
2. É aceitável acrescentar o **Kappa** como critério revisto, apresentando sempre também o original?
3. O **agrupamento das patologias** é aceitável como resposta ao ON3?
4. Podemos propor a **triagem às 24h** como novo objetivo, sem reescrever o BU já entregue?
