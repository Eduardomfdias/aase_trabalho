# AASE — Fases 4 e 5 · VERSÃO EXPLICADA (guião para responder ao professor)

> **Documento de trabalho.** A referência é `05_evaluation/AASE_Modeling_Evaluation.md`.

**Grupo 2** · dezembro de 2026
Versão de estudo de [`apresentacao_professor_04_05.md`](apresentacao_professor_04_05.md). Mesma estrutura, com:

- 🗣️ **Como explicar**: o que dizer em voz alta em cada passo;
- 📊 **Como ler o gráfico**: eixos, cores, linhas e a conclusão;
- ❓ **Se o professor perguntar…**: respostas curtas às perguntas mais prováveis.

No fim há uma **cábula de conceitos** (silhueta, Kappa, LOO, nested CV…) e os **números a saber de cor**.

> **A frase-chave para tudo:** temos só **39 a 47 episódios**. Quase todas as decisões (modelos simples, validação cruzada em vez de holdout, agrupar patologias, rejeitar SMOTE) vêm daí.
>
> Porquê 39, 40 e 47? → 47 episódios únicos no total (agrupamento); 40 com cobertura suficiente para a janela de 24h (regressão); 39 com patologia registada (classificação). Os 58 IDs brutos passaram a 47 depois de normalizar os identificadores.
>
> **Alinhamento com o enunciado (alteração de 03/12):** o enunciado pede *"Regression: predict length of stay"* e *"Classification: predict pathology"*. Por isso:
> - **Regressão principal = duração do internamento** (prevista com as primeiras 24 h); a carga de dessaturação, escolha do nosso BU, fica como complementar.
> - **Classificação principal = as 6 patologias** (formulação A); os grupos C e D ficam como reformulação justificada.
>
> 🗣️ *"O BU escolheu outro alvo de regressão. Quando confrontámos com o enunciado, acrescentámos a duração do internamento como objetivo principal e mantivemos a carga como análise complementar, porque explica os resultados."*

---

## Fase 4 — Modeling

### 4.1 Selecionar técnicas

- **O que fizemos:** um conjunto de modelos simples por objetivo:
  - agrupamento: k-Means, confirmado por Ward (hierárquico);
  - regressão: Ridge, Poisson, árvores (e baseline "prever a mediana" = prever zero);
  - classificação: kNN, árvore de decisão, Random Forest (+ Naive Bayes, LogReg, baseline maioritária).

  Verificámos os pressupostos de cada técnica nos dados.
- **Porquê:** com ~40 episódios, um modelo complexo (rede neuronal) tem mais parâmetros do que dados. E os clínicos têm de perceber o modelo (CS-N4).
- **Output:** técnica principal por objetivo, tabela de pressupostos, técnicas excluídas (MLP, SMOTE, PCA).

🗣️ **Como explicar:** "Escolhemos modelos que se conseguem explicar a um neonatologista e que não sobreajustam com 40 casos. Antes de os usar, confirmámos nos dados se os pressupostos se verificavam."

❓ **Se o professor perguntar…**

| Pergunta | Resposta |
|---|---|
| Que pressupostos verificaram? | **Escala:** o DP vai de 0,23 (perfusão) a 10,9 (FC), por isso normalizámos com Z-score **dentro de cada fold** (para não haver fuga de informação). **Colinearidade:** 10 pares de features com \|r\| > 0,8 → usámos Ridge em vez de OLS. **Normalidade:** o alvo tem 70% de zeros e assimetria 5,3 → OLS descartado, aplicámos `log1p` (assimetria desce para 2,6). **Poisson:** média 3,45 vs variância 191 → sobredispersão, testado mas fora do pressuposto. |
| Porque não SMOTE? | Criava "bebés sintéticos" interpolando entre 1 ou 2 doentes reais. Usámos `class_weight="balanced"`, que dá mais peso às classes pequenas sem inventar dados. |
| Porque não PCA? | As componentes perdem o significado clínico (deixa de ser "SpO₂ mínima"). Usámos PCA só para descrever a variância, não como entrada dos modelos. |
| Porque Ward além do k-Means? | Para confirmar que os grupos não são um artefacto de um algoritmo. Dois métodos diferentes deram praticamente a mesma silhueta (0,355 vs 0,353). |

---

### 4.2 Gerar o plano de teste

- **O que fizemos:** trocámos o holdout 80/20 por **Stratified 5-Fold × 10 repetições** (regressão e classificação), depois de compararmos seis protocolos, LOO incluído (ver a Figura 15 abaixo). Sempre contra uma **baseline**, mais **nested CV** e **teste de permutação**.
- **Porquê:** na Iteração 1 o teste tinha só 7–8 episódios e o resultado dependia da sorte da divisão (gráfico).
- **Output:** um protocolo por objetivo, com métrica principal (silhueta, MAE, Kappa) e teste contra o acaso.

![Instabilidade do holdout](figuras/fig01_holdout_instavel.png)

📊 **Como ler o gráfico (Figura 1 — holdout instável)**

- **O que fizemos para o gerar:** repetimos 500 vezes uma divisão aleatória 80/20 dos 40 episódios da regressão. Em cada uma, calculámos o MAE da **baseline** (prever sempre zero) nos 8 episódios de teste.
- **Eixo X:** o MAE da baseline nesse conjunto de teste. **Eixo Y:** em quantas das 500 divisões saiu esse valor.
- **Linha vermelha contínua (3,45):** o MAE da mesma baseline em **validação cruzada** (Stratified 5-Fold × 10 e LOO dão ambos 3,45), usando os 40 episódios. É o valor de referência.
- **Linha laranja tracejada (0,00):** o holdout que usámos na **Iteração 1** (seed 42). Calhou um teste só com episódios sem dessaturação, e a baseline parecia perfeita (MAE 0).
- **Porque há três "montes"?**
  - **Perto de 0:** o teste não apanhou nenhum episódio com carga alta (45% das divisões ficam abaixo de 1).
  - **Entre 3 e 5:** apanhou alguns episódios com carga moderada.
  - **Entre 11 e 16:** o teste incluiu o **EP026**, que sozinho tem carga 85,6 (≈ 62% do total). 85,6 / 8 episódios ≈ **10,7**, que é exatamente onde começa o terceiro monte.
- **Conclusão:** o **mesmo modelo** (que nem aprende nada) dá MAE entre 0,03 e 12,5 (P5–P95) consoante a divisão. Com 40 episódios, um holdout mede a sorte da divisão, não o modelo. Daí o LOO.

🗣️ **Frase para dizer:** "Este gráfico mostra porque abandonámos o holdout: só mudando a divisão, o erro da baseline vai de 0 a 15. No nosso caso, a Iteração 1 apanhou a divisão em que a baseline tinha erro zero, o que tornava qualquer comparação inútil."

![Comparação de protocolos](figuras/fig15_protocolos_validacao.png)

📊 **Como ler o gráfico (Figura 15 — comparação de protocolos)**

- **À esquerda:** cada caixa mostra o MAE em 100 repetições de cada protocolo, com uma seed diferente em cada. Vermelho = baseline, azul = Ridge, verde = RF.
  - **LOO:** é só um traço, porque não tem aleatoriedade.
  - **Holdout 80/20 (simples ou estratificado):** caixas enormes, de 0 a 15. O resultado depende da divisão.
  - **5-Fold e 10-Fold:** caixas quase planas à volta do mesmo valor do LOO, ou seja, estáveis.
- **À direita:** o tempo de cada avaliação com o Random Forest. O LOO (6,2 s) é 8× mais lento do que o 5-Fold (0,8 s).
- **Conclusão:** o 5-Fold estratificado tem a estabilidade do LOO com o custo próximo do holdout. Foi o critério de escolha: estabilidade face ao custo, **não** o MAE mais baixo.

🗣️ **Frase para dizer:** "Não escolhemos a validação que dava melhor resultado. Comparámos seis protocolos e escolhemos o que dá uma estimativa estável com menor custo. O 5-Fold estratificado dá o mesmo do que o LOO, 8× mais rápido, e o 80/20 inverte a conclusão em até 15% das divisões."

❓ **Se o professor perguntar…**

| Pergunta | Resposta |
|---|---|
| O que é o LOO? | *Leave-One-Out*: treina com 39 episódios e testa no que ficou de fora, 40 vezes. Todos os episódios são testados uma vez e o resultado não depende de nenhuma divisão aleatória. |
| ⚠️ **"O LOO tem custo computacional muito grande, não quero."** (objeção já feita pelo professor) | "Tem razão: com o Random Forest, o LOO demora 8× mais do que um 5-Fold (6,2 s vs 0,8 s), e na nested CV esse custo multiplica-se. Testámos as alternativas: o **Stratified 5-Fold × 10** dá o mesmo MAE do que o LOO (3,80 vs 3,79), com uma dispersão mínima, e é o padrão de K = 5 a 10 que vem nos slides. Passa a ser o protocolo principal; o LOO fica em anexo. Não voltámos ao 80/20 porque, com 40 episódios, uma única divisão inverteria a conclusão (o Ridge pareceria bater a baseline) em 4–15% dos casos." → Ver [`analise_critica_loo_vs_holdout.md`](analise_critica_loo_vs_holdout.md) e `figuras/fig15_protocolos_validacao.png` |
| Porque é que antes usavam LOO na regressão e K-Fold na classificação? | Na classificação é preciso **estratificar** (manter a proporção das classes em cada fold) e calcular Kappa/AUC por fold, o que não faz sentido com 1 episódio de teste. Repetimos 10 vezes (seeds 0–9) para reduzir a variância da divisão. |
| O que é a nested CV? | Dois ciclos: o **interno** escolhe os hiperparâmetros e o **externo** avalia com dados que não foram usados nessa escolha. Testámos dezenas de configurações; avaliar a melhor nos mesmos dados seria otimista. A nested CV dá a estimativa honesta. |
| O que é o teste de permutação? | Baralhamos o alvo (300 vezes) e voltamos a treinar e avaliar. Se o modelo com o alvo verdadeiro for melhor do que quase todas as versões baralhadas, o resultado não é acaso. O p é a proporção de permutações que igualam ou superam o resultado real. |
| Porque uma baseline? | Para saber se o modelo acrescenta alguma coisa. Os critérios do BU são relativos à baseline (ex.: MAE ≤ 0,9 × baseline). |

---

### 4.3 Construir os modelos

- **O que fizemos:**
  - Reduzimos as features de 14–16 para **5–6 escolhidas por critério clínico**, antes de correr os modelos.
  - **Voltámos à Data Preparation** para criar o `dataset_los_24h.csv` (duração do internamento, preditores só das primeiras 24 h) e para agrupar as patologias: 3 grupos (C) ou respiratória vs não respiratória (D).
  - Mantivemos as **6 patologias** (formulação A) com kNN k = 5 fixado a priori e LOO.
  - Fixámos parâmetros com justificação (k = 2, árvore com profundidade 3, pesos balanceados).
- **Porquê:** 16 features muito correlacionadas para 40 episódios → sobreajuste. 3 das 6 patologias tinham 1–2 episódios → impossível aprender ou avaliar. O agrupamento já estava previsto como contingência no BU (risco R1).
- **Output:** 8 modelos guardados (`.joblib` + `.json` de metadados) em `04_modeling/modelos/`, para o Projeto 2.

📊 **Como ler o gráfico (`fig16_length_of_stay.png`, Figura 4 do relatório — duração do internamento)**

![Duração do internamento](figuras/fig16_length_of_stay.png)

- **Esquerda, real vs previsto:** cada ponto azul é um episódio (eixo x = duração real, eixo y = duração prevista pelo RF). A diagonal pontilhada seria a previsão perfeita. Os traços vermelhos são a baseline (prever sempre a mediana, ≈ 7 dias).
- Os pontos azuis ficam **todos numa faixa horizontal entre 5 e 12 dias**, quer o bebé tenha ficado 1 dia ou 35. O modelo não sabe distinguir internamentos curtos de longos: comporta-se quase como a mediana.
- **Direita, importância das variáveis:** o RF usa sobretudo a **perfusão** das primeiras 24 h, mas a correlação mais forte com a duração é só ρ = −0,28 (p = 0,08).
- **Conclusão:** MAE 6,30 vs 6,35 dias da baseline (−1%), R² −0,12, permutação p = 0,14 → **não há sinal** nas primeiras 24 h para prever a duração.

❓ **Se o professor perguntar…**

| Pergunta | Resposta |
|---|---|
| Como definiram a *length of stay*? | Tempo entre o 1.º e o último registo de sinais vitais do episódio, em dias (horas / 24). Os dados não têm datas de admissão e alta. Coincide com os dias de calendário (r = 0,996). |
| Porque só as primeiras 24 h? | Para ser uma **previsão**: com o episódio completo, o nº de registos tem r = 0,998 com a duração, seria fuga de informação. Asserções no notebook garantem que nenhuma coluna do fim do episódio entra. |
| Porque não funciona? | A duração em neonatologia depende de idade gestacional, peso ao nascer, suporte ventilatório e critérios de alta. Nada disso está nos dados; a SpO₂, a FC e a perfusão de um dia não chegam. |
| E com 80/20? | Mesma conclusão: na divisão da seed 42, 8,65 vs 8,79; mas em 41% das 100 divisões o RF fica pior do que a baseline. LOO: 6,44 vs 6,48. |
| E as 6 patologias? | kNN k = 5 (LOO): Kappa 0,17, p = 0,04, mas reconhece a DMH em 96% e a icterícia em 29%; **0%** em CMV, anemia, DBP e PCA (1 a 4 episódios cada). Por isso os grupos C/D. |

🗣️ **Como explicar:** "Simplificámos o problema para o tamanho dos dados: menos variáveis, escolhidas por sentido clínico, e classes com episódios suficientes para serem avaliadas."

**Ter à mão:**

| | Detalhe |
|---|---|
| 6 features (agrupamento e classificação) | `sat_o2_mean`, `sat_o2_min`, `sat_o2_std`, `desat_pct`, `puls_rate_mean`, `perfusion_mean` |
| 5 features (regressão, só primeiras 24h) | `sat_o2_mean`, `sat_o2_min`, `sat_o2_std`, `carga_desat_janela`, `puls_rate_mean` |
| Formulação A (original) | DMH 24 · Icterícia 7 · CMV 4 · Anemia 2 · DBP 1 · PCA 1 |
| Formulação C (3 grupos) | Respiratória (DMH + DBP) 25 · Icterícia 7 · Outras (CMV + Anemia + PCA) 7 |
| Formulação D (2 grupos) | Respiratória 25 · Não respiratória 14 |

❓ **Se o professor perguntar…**

| Pergunta | Resposta |
|---|---|
| Agrupar patologias não é "batota"? | É uma revisão assumida do objetivo: passa de "prever a patologia" para "distinguir grupos". Tem justificação estatística (classes avaliáveis) e clínica (SpO₂/FC/perfusão só podem distinguir doença respiratória; a DBP é complicação da prematuridade e da DMH). Fixámos o agrupamento antes da Iteração 2, mas reconhecemos que foi depois de ver a Iteração 1 falhar. |
| A classe "Outras" faz sentido? | Clinicamente não: junta CMV, anemia e PCA, que não têm relação. Por isso o desempenho em C reflete sobretudo "respiratória vs resto". Dizemo-lo no relatório. |
| Porque k = 2? | Maior silhueta (0,355) e nenhum episódio mal encaixado. Com k = 3 ou 4, o grupo estável é partido ao longo de um contínuo de SpO₂ mínima e aparecem episódios com silhueta negativa. |
| Porque `log1p` no alvo? | O alvo é muito assimétrico (70% zeros, um episódio com 85,6). O `log1p` = log(1 + y) comprime os valores grandes e aceita o zero. Depois volta-se à escala original com `expm1`. |
| Como ficam os dois perfis? | **Estável** (n = 36): SpO₂ mín. 92,4%, FC 139, 0,04% das horas em dessaturação. **Com dessaturações** (n = 11): SpO₂ mín. 87,2%, FC 151, 2,5% das horas. A perfusão é quase igual (1,21 vs 1,18). |

---

### 4.4 Avaliar os modelos

- **O que fizemos:** comparámos os métodos **dentro de cada objetivo** (mesmo alvo, métrica e validação) e avaliámos o melhor contra o critério técnico do BU (CS-DM) desse objetivo. Não comparamos modelos de objetivos diferentes nem formulações diferentes, porque seguem regras diferentes. Na classificação acrescentámos o **Kappa** como critério revisto.
- **Porquê:** os critérios foram definidos antes de modelar, como "claramente melhor do que uma estratégia ingénua". O Kappa entrou porque, com 2 classes, o acaso já dá F1 ≈ 0,49. Como foi acrescentado depois de ver os resultados, mostramos sempre os dois critérios.
- **Output:** comparação de métodos por objetivo (gráfico), veredicto face aos CS-DM e documentação da passagem da Iteração 1 para a 2.

![Comparação de métodos dentro de cada objetivo](figuras/fig06_comparacao_metodos.png)

📊 **Como ler o gráfico (Figura 6 — comparação de métodos dentro de cada objetivo)**

São seis painéis **independentes**: um para o agrupamento, dois para a regressão (duração do internamento e carga) e três para a classificação (formulações A, C e D). Cada barra é um método. Só se comparam barras do **mesmo** painel: entre painéis mudam o alvo, a métrica ou as classes. As **linhas tracejadas** são o critério conservador do BU e as **pontilhadas** o ambicioso.

**Painel 1: ODM1, Clustering (silhueta, maior é melhor)**
- A silhueta vai de −1 a 1: mede se cada episódio está mais perto do seu grupo do que do grupo vizinho.
- **k-Means k = 2 (0,355)** e **Ward k = 2 (0,353)** estão no topo e quase iguais → os dois perfis são robustos ao algoritmo.
- Com k = 3, 4 ou 7 a silhueta cai para ~0,24: forçar mais grupos parte grupos que não existem naturalmente.
- Todos passam o **conservador (0,20)**, nenhum chega ao **ambicioso (0,40)**.
- "(6 clínicas)" = as 6 features clínicas.

**Painel 2: ODM2 principal, duração do internamento (MAE em dias, menor é melhor)**
- A **barra vermelha** é a baseline (mediana, 6,35 dias). Só o **RF + log1p (16)** fica à frente, com 6,30: 1% de diferença, dentro do ruído (p = 0,14).
- A linha tracejada (5,72) é o critério: MAE ≤ 0,9 × baseline. Ninguém lá chega.
- O Poisson com 16 features dispara para 9,6: com 40 episódios e 16 variáveis correlacionadas sobreajusta.

**Painel 3: ODM2 complementar, carga de dessaturação (MAE em Stratified 5-Fold × 10, menor é melhor)**
- ⚠️ Atenção: aqui **barra mais curta = melhor**.
- A **barra vermelha** é a baseline (prever sempre zero) com MAE 3,45, e é a **mais curta de todas**: **nenhum modelo bate a baseline**.
- A linha tracejada (3,11) é o critério conservador: MAE ≤ 0,9 × 3,45. Nenhum modelo lá chega.
- O número entre parênteses é o nº de features (16 ou 5).
- Os modelos com `log1p` (3,80–4,1) ficam muito melhor do que sem ele (Ridge e Poisson sem `log1p`, 5,5–6,1). O `log1p` ajuda, mas não chega.
- **Conclusão:** não há sinal para prever *quanto* um bebé vai dessaturar. R² ≈ −0,04 (pior do que prever a média).

**Painéis 4, 5 e 6: ODM3, Classificação (Kappa, maior é melhor), um painel por formulação**
- **Painel 4 (amarelo) = formulação A** (6 patologias, LOO). Só o **kNN k = 5 (0,17)** fica acima de 0; os outros ficam negativos (pior do que o acaso).
- **Painel 5 (verde) = formulação C** (3 grupos). O melhor é o **kNN k = 5 (0,26)**.
- **Painel 6 (azul) = formulação D** (respiratória vs não respiratória). Os melhores são o **Random Forest (0,30)**, o **kNN (0,27)** e a **Árvore (0,26)**. A LogReg fica ligeiramente **negativa** e o Naive Bayes perto de 0.
- Kappa 0 = acaso. As baselines maioritárias ficam em 0 por definição (barra invisível).
- ⚠️ **Os três painéis não se comparam entre si:** com 6, 3 ou 2 classes o acaso e a dificuldade são diferentes, e a A usa LOO. Só se comparam os métodos **dentro** de cada painel.
- **Conclusão:** em C e D há discriminação acima do acaso, mas fraca ("razoável" na escala de Landis & Koch: 0,21–0,40).

🗣️ **Frase para dizer:** "No agrupamento passamos o critério; nas duas regressões a baseline empata ou ganha a todos os modelos; nas 6 patologias só reconhecemos a DMH; na classificação estamos acima do acaso, no limite do critério conservador."

❓ **Se o professor perguntar…**

| Pergunta | Resposta |
|---|---|
| O que é o Kappa de Cohen? | Mede a concordância entre previsão e realidade **descontando a que se obteria por acaso**. 0 = acaso, 1 = perfeito, negativo = pior do que o acaso. Ao contrário da accuracy ou do F1, não é inflacionado pelo desequilíbrio de classes. |
| Porque acrescentaram o Kappa? | Com 2 classes, um classificador ao acaso já tem F1-macro ≈ 0,49, e o critério original (F1 > 0,35) passava sem significar nada. Como o Kappa entrou depois de ver resultados, mostramos sempre o critério original ao lado. |
| Esses Kappa são fiáveis? | São **otimistas**, porque os hiperparâmetros foram escolhidos entre várias configurações. Em nested CV descem para **0,19** (C-kNN), **0,20** (D-kNN), **0,15** (D-RF) e **0,14** (D-Árvore). |
| São estatisticamente significativos? | Permutação: **C-kNN p = 0,04** (único < 0,05), D-RF p = 0,12, D-Árvore p = 0,29. Com correção de Bonferroni para 3 comparações (limiar 0,017), nenhum é significativo. Somos honestos sobre isso. |
| Porque a baseline de regressão é tão difícil de bater? | 70% dos episódios têm carga futura zero, por isso "prever zero" acerta a maioria. O erro está quase todo no EP026. Sem ele, o MAE da baseline passa de 3,45 para 1,35. |
| Porque não usaram RMSE? | Reportamos, mas o RMSE (~14) é quase só o erro no EP026. O MAE é mais representativo do episódio típico. |
| O que mudou da Iteração 1 para a 2? | Holdout → Stratified 5-Fold × 10 (LOO testado e mantido só como verificação); 16 → 5–6 features clínicas; 6 patologias → 6 patologias + grupos C/D; carga → duração do internamento (principal) + carga; nested CV e permutação novos; Kappa como critério revisto. |

---

## Fase 5 — Evaluation

### 5.1 Avaliar os resultados

- **O que fizemos:** avaliámos face aos **objetivos de negócio** (CS-N1 a CS-N4), não só às métricas. Escolhemos os modelos aprovados e listámos as outras descobertas (*findings*).
- **Porquê:** a pergunta deixa de ser "a métrica passa?" e passa a ser "o serviço consegue usar isto?". Para o CS-N4, escrevemos um resumo clínico.
- **Output:** veredicto por objetivo, modelos aprovados com o uso no BI (gráfico), *findings* e resumo para a equipa clínica.

![Modelos aprovados](figuras/fig14_modelos_aprovados.png)

📊 **Como ler o gráfico (Figura 14 — modelos aprovados)**

É uma tabela com 4 colunas: **modelo**, **métrica de validação**, **estatuto** (✓ aprovado, ~ só explicação, ? candidato, ✗ não aprovado) e **uso no BI** do Projeto 2.

| Linha | O que dizer |
|---|---|
| ✓ **k-Means k = 2** · silhueta 0,36 | Aprovado: dá a cada episódio uma etiqueta "estável / com dessaturações". É **descritivo**, não uma escala de risco (não temos outcomes clínicos para o provar). |
| ✓ **kNN k = 5 · grupos C** · Kappa 0,26 | Aprovado como apoio retrospetivo: é o **único com p < 0,05** no teste de permutação. Mostra o grupo de patologia "compatível" com o perfil. |
| ✓ **Random Forest · grupos D** · Kappa 0,30 · AUC 0,64 | Aprovado: dá a **probabilidade de perfil respiratório** e a importância das variáveis. Leitura clínica mais direta, mas p = 0,12 → sempre com ressalva. |
| ~ **Árvore d = 3 · grupos D** · AUC 0,68 | Só para **explicar**: a regra da raiz "SpO₂ mín. ≤ 94% → respiratória" é estável e intuitiva. Os ramos de baixo mudam de fold para fold, por isso não serve como protocolo. |
| ? **LogReg · parte 1 hurdle** · AUC 0,64 | Candidato: prevê **se** vai voltar a dessaturar depois das 24h (não quanto). Sinal modesto, experimental. |
| ✗ **Ridge + log1p** · MAE 3,80 vs 3,45 | Não aprovado: pior do que prever zero. A nested CV escolhe a regularização máxima (λ 100–1000), ou seja, "não uses as features" → não há sinal. |

- **Rodapé do gráfico:** todos os aprovados são para uso **exploratório / retrospetivo**, sempre com a incerteza visível (Kappa nested 0,15–0,20; n = 39–47), **nunca** como decisão clínica automática.

🗣️ **Frase para dizer:** "Aprovámos três modelos para o BI, todos com aviso de uso exploratório. O de regressão não foi aprovado porque não bate a baseline."

❓ **Se o professor perguntar…**

| Pergunta | Resposta |
|---|---|
| O que é um modelo *hurdle*? | Um modelo em duas partes para alvos com muitos zeros: **parte 1** = classificador "vai haver dessaturação? (sim/não)"; **parte 2** = regressão "quanto?", só nos positivos. Fizemos só a parte 1, porque a parte 2 teria apenas 12 casos. |
| De onde vem a AUC 0,75? | É a regra simples "SpO₂ mínima nas primeiras 24h" como preditor de dessaturação futura. Corte ≤ 92,3%: sensibilidade 83%, especificidade 68%. **Mas** é *in-sample* e foi encontrada depois de ver os dados (R15) → é uma hipótese a validar, não um resultado confirmado. |
| O que é a AUC? | A probabilidade de o modelo dar uma pontuação mais alta a um caso positivo escolhido ao acaso do que a um negativo escolhido ao acaso. 0,5 = acaso, 1 = perfeito. |
| Quais os *findings* principais? | (1) Alvo 70% zeros; (2) EP026 ≈ 62% da carga total; (3) a carga depende do tempo de monitorização (Spearman ρ = 0,46, p = 0,003), ou seja, mistura gravidade com duração; (4) a **oxigenação** (SpO₂ mínima e variabilidade) domina nos três objetivos e a perfusão quase não contribui; (5) a estrutura dos dados é essencialmente binária (dessatura / não dessatura). |
| Os perfis estão associados à patologia? | Tendência: 89% dos episódios do perfil "com dessaturações" (com patologia registada) são respiratórios, contra 57% no estável. Fisher p = 0,12, não significativo. |
| Qual a variável mais importante? | No Random Forest: `sat_o2_min` 0,22 · `sat_o2_std` 0,21 · `puls_rate_mean` 0,20 · `sat_o2_mean` 0,16 · `perfusion_mean` 0,13 · `desat_pct` 0,08. |
| Isto é clinicamente novo? | Sobretudo **confirma** o esperado (SpO₂ baixa ↔ doença respiratória; taquicardia compensatória; quem dessatura cedo volta a dessaturar). O contributo é **quantificar**: uma regra simples (AUC 0,75) supera modelos multivariáveis com este n. |

---

### 5.2 Rever o processo

- **O que fizemos:** revimos cada fase com as três perguntas do CRISP-DM (era necessária? foi bem feita? como podia ser melhor?) e corremos o pipeline do zero (DU → DP → Modeling) num ambiente limpo.
- **Porquê:** garantir que os números são reprodutíveis e encontrar erros do processo.
- **Output:** resultados idênticos e os 33 testes passam. Autocrítica: o protocolo da Iteração 2 devia ter sido usado desde o início.

🗣️ **Como explicar:** "Apagámos os resultados, corremos tudo outra vez num ambiente novo e os números saíram iguais. A principal lição é que devíamos ter começado logo com validação cruzada, em vez de holdout."

❓ **Se o professor perguntar…**

| Pergunta | Resposta |
|---|---|
| Que erros encontraram? | O holdout da Iteração 1 (resultado dependia da divisão); um empate na patologia predominante do EP001, resolvido como DBP depois de corrigir o `MAPA_PAT`; e o alvo de regressão depender do tempo de monitorização. |
| O que fariam diferente? | Usar desde o início o protocolo da Iteração 2 (CV repetida, nested, permutação) e definir uma carga **por hora monitorizada**. |

---

### 5.3 Determinar os próximos passos

- **O que fizemos:** listámos as ações possíveis com prós e contras e decidimos.
- **Porquê:** o limite é a dimensão da amostra, não a técnica. Outra iteração só aumentaria o otimismo de seleção.
- **Output:** **avançar para o Projeto 2 (BI)** com os modelos aprovados e propor o ON2 como triagem binária.

🗣️ **Como explicar:** "Tínhamos 4 opções: (A) avançar para o BI, (B) outra iteração de modelação, (C) reformular o ON2 como triagem, (D) novo projeto com mais dados. Escolhemos A + C. Não fizemos B porque mais tentativas com 40 episódios só aumentam o risco de encontrar um bom resultado por acaso."

❓ **Se o professor perguntar…**

| Pergunta | Resposta |
|---|---|
| O que é o "otimismo de seleção"? | Quanto mais modelos e configurações testamos nos mesmos 40 episódios, maior a probabilidade de um parecer bom por sorte. A nested CV mede-o: os Kappa descem de 0,26–0,30 para 0,15–0,20. |
| O que recomendam para o futuro? | Mais episódios (várias épocas), **outcomes clínicos** (ventilação, eventos adversos, *length of stay*), dados de contexto (idade gestacional, peso, FiO₂), features temporais intra-episódio, validação por um neonatologista e validação temporal. |

---

## Resultados (resumo)

| Objetivo | Resultado | Como dizer numa frase |
|---|---|---|
| ON1: perfis fisiológicos | ✅ Em grande parte (silhueta 0,355) | "Há dois perfis claros, estável e com dessaturações, confirmados por dois algoritmos." |
| ON2: duração do internamento (enunciado) | ❌ (MAE 6,30 vs 6,35 dias) | "As primeiras 24 h de sinais vitais não preveem quantos dias o bebé fica internado: faltam idade gestacional e peso." |
| ON2: severidade futura (complementar) | ❌ (AUC 0,75 como *finding*) | "Não conseguimos prever quanto vai dessaturar, mas a SpO₂ mínima às 24h indica se vai voltar a dessaturar." |
| ON3: 6 patologias (enunciado) | ❌ (Kappa 0,17, p = 0,04) | "Acima do acaso, mas só porque reconhece a DMH; as patologias raras ficam a 0%." |
| ON3: grupos de patologias | 🟡 Parcial (Kappa 0,26–0,30) | "Distingue respiratória de não respiratória acima do acaso, mas erra em cerca de 1 em cada 3 episódios." |

**Conclusão:** há sinal clínico nos sinais vitais, e está na **oxigenação**. Chega para descrever perfis, não para prever a duração do internamento, a gravidade nem a patologia específica com tão poucos episódios.

---

## Perguntas ao professor (e o que defendemos em cada uma)

1. **Ranking entre grupos:** os melhores modelos de cada grupo são comparados com que métrica e que protocolo?
   → *A nossa posição:* para as duas perguntas do enunciado temos `reg_los_rf` (*length of stay*, MAE em dias) e `cls_A_knn5` (6 patologias), validados com Stratified 5-Fold × 10 (LOO nas 6 classes) e sempre contra uma baseline.
2. **Kappa** como critério revisto, mostrando sempre o original?
   → *Defesa:* com 2 classes o F1 ao acaso é ≈ 0,49, por isso o critério original não distingue um modelo do acaso.
3. **Agrupar patologias** é aceitável como complemento às 6 patologias?
   → *Defesa:* estava previsto como contingência no BU (R1); com 6 classes o modelo só reconhece a DMH (0% em 4 patologias), os grupos mostram o sinal que existe.
4. **Triagem às 24h** como novo objetivo, sem reescrever o BU?
   → *Defesa:* é o único sinal encontrado na regressão (AUC 0,64–0,75) e é clinicamente mais útil para priorizar vigilância. Fica como "novo objetivo de negócio" da Fase 5.

---

## Cábula de conceitos

| Conceito | Em uma frase |
|---|---|
| **Silhueta** | De −1 a 1: quão mais perto cada ponto está do seu grupo do que do grupo vizinho. Kaufman & Rousseeuw: 0,26–0,50 = estrutura fraca; 0,51–0,70 = razoável; > 0,70 = forte. |
| **MAE** | Erro absoluto médio: em média, quanto erramos (nas unidades do alvo). |
| **R²** | Proporção da variância explicada. Negativo = pior do que prever a média. |
| **Kappa de Cohen** | Concordância descontando o acaso. 0 = acaso; 0,21–0,40 "razoável"; 0,41–0,60 "moderado". |
| **BalAcc** | Média da recall de cada classe; não é enganada pela classe maioritária. |
| **AUC (ROC)** | Capacidade de ordenar positivos acima de negativos. 0,5 = acaso. |
| **Baseline** | Modelo ingénuo (prever zero / a classe mais frequente) que serve de referência. |
| **LOO** | Treina com n−1, testa em 1, repete n vezes. Baixo viés, mas custo ∝ n (os slides dizem "custo computacional massivo"). |
| **Holdout** | Uma divisão (80/20). Rápido, mas, como dizem os slides, "depende da sorte da divisão": serve para Big Data, não para n = 40. |
| **Stratified K-Fold** | Divide em K partes mantendo a proporção das classes. |
| **Nested CV** | CV dentro da CV: o ciclo interno afina, o externo avalia. Estimativa sem otimismo. |
| **Teste de permutação** | Baralha o alvo para ver que desempenho se obtém por acaso; dá um valor p. |
| **Bonferroni** | Com 3 testes, exigir p < 0,05 / 3 = 0,017 para controlar falsos positivos. |
| **`log1p`** | log(1 + y): comprime valores grandes e aceita zeros. |
| **Zero-inflated** | Alvo com excesso de zeros (aqui 70%). |
| **Hurdle** | Modelo em 2 partes: "acontece?" + "quanto?". |
| **`class_weight="balanced"`** | Pesa cada classe pelo inverso da frequência, em vez de criar dados como o SMOTE. |
| **Ridge (λ)** | Regressão linear com penalização dos coeficientes; λ alto = coeficientes ≈ 0. |
| **Ward** | Clustering hierárquico que junta os grupos que menos aumentam a variância interna. |

---

## Números a saber de cor

| Número | O que é |
|---|---|
| **47 / 40 / 39** | Episódios no agrupamento / regressão / classificação |
| **0,355** | Silhueta k-Means k = 2 (Ward 0,353) |
| **36 vs 11** | Episódios no perfil estável vs com dessaturações |
| **92,4% vs 87,2%** | SpO₂ mínima média de cada perfil |
| **6,35 / 6,30** | Duração do internamento: MAE da baseline (mediana) / do RF, em dias (critério ≤ 5,72; p = 0,14) |
| **6,9 dias** | Mediana da duração do internamento (1,2 a 35,4) |
| **0,17 / 96%** | Kappa nas 6 patologias (kNN, p = 0,04) / recall da DMH |
| **3,45** | Carga: MAE da baseline em validação cruzada (critério: ≤ 3,11) |
| **3,80** | Melhor MAE de um modelo (Ridge + `log1p`, Stratified 5-Fold × 10; 3,75 em LOO) |
| **8×** | O LOO é 8× mais caro do que o 5-Fold (6,2 s vs 0,8 s com RF), para o mesmo resultado |
| **70% / 62%** | Episódios com alvo zero / peso do EP026 na carga total |
| **0,26 / 0,30** | Kappa C-kNN / D-RF (nested: 0,19 / 0,15) |
| **p = 0,04 / 0,12** | Permutação C-kNN / D-RF |
| **0,64 / 0,75** | AUC da LogReg hurdle / da regra "SpO₂ mín. 24h" |
| **0,49** | F1-macro ao acaso com 2 classes |
| **33** | Testes automáticos que passam |
