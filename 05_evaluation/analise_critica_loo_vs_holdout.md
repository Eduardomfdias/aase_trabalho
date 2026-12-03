# Análise crítica — LOO, holdout 80/20 ou K-Fold?

**Projeto:** AASE 2026/27 · Grupo 2 · **Data:** 2026-12-03
**Contexto:** o professor não quer o LOO por causa do custo computacional. Esta nota revê a escolha com base nos **slides das aulas** e numa **experiência com os nossos dados**. O LOO continua no relatório como resultado de referência, para mostrar ao professor.
**Script:** [`comparar_protocolos_validacao.py`](comparar_protocolos_validacao.py) → `figuras/fig15_protocolos_validacao.png`

---

## 1. O que dizem as aulas (`Aulas/Modelacao/Precision_ML_Flow.pdf`)

| Slide | O que diz | Implicação para nós |
|---|---|---|
| **Método Holdout** | Vantagem: "simples, rápido e computacionalmente leve. Ideal para cenários de **Big Data**". Risco: "a métrica **depende fortemente da sorte** de como os dados foram divididos" | Temos 40 episódios, que é o oposto de Big Data. O próprio slide descreve o problema que encontrámos na Iteração 1 |
| **Matriz Holdout vs K-Fold** | Holdout: risco de viés/variância **alto**; melhor uso: Big Data. K-Fold: risco **baixo**; melhor uso: "**datasets pequenos/médios**, necessidade máxima de fiabilidade" | Pela matriz das aulas, o nosso caso pede **K-Fold** |
| **Espectro viés-variância na escolha do K** | **K = 5 a 10**: "o equilíbrio ideal e padrão da indústria". **LOOCV**: "baixíssimo viés", "**custo computacional massivo**" | É daqui que vem a objeção do professor. A recomendação das aulas é **K = 5 a 10**, não o holdout |
| **Stratified K-Fold** | "O padrão de ouro para classificação": cada fold preserva a distribuição das classes | Já o usamos na classificação. A experiência abaixo mostra que também ajuda na regressão (estratificar por "teve / não teve dessaturação") |
| **Taxonomia da Confiança: Kappa** | "Revela a verdadeira fiabilidade do modelo […] removendo a sorte" | Confirma a nossa escolha do Kappa como critério revisto (está nas aulas) |
| **Árvore de decisão das métricas** | Regressão: MAE quando "o erro médio importa mais", RMSE quando os grandes erros são catastróficos | Justifica reportar o MAE e o RMSE |

**Conclusão das aulas:** a objeção ao LOO tem fundamento nos slides. **Mas a alternativa que os slides recomendam é o K-Fold (K = 5 a 10), não o holdout 80/20.** O holdout aparece como a opção para Big Data, com o risco que medimos na Figura 1.

---

## 2. Experiência com os nossos dados

Mesmos modelos da regressão (`04_sintese_modeling.ipynb`), 5 features, n = 40 (12 com dessaturação futura). Os protocolos aleatórios foram repetidos 100 vezes com seeds diferentes, para medir quanto o resultado depende da divisão.

### 2.1 Tabela de resultados

| Modelo | Protocolo | Treinos | Tempo por avaliação | MAE médio | P5 – P95 | DP |
|---|---|---:|---:|---:|---|---:|
| Baseline (mediana) | **LOO** | 40 | 19 ms | 3,45 | 3,45 – 3,45 | 0,00 |
| | Holdout 80/20 | 1 | 0,4 ms | 3,89 | **0,01 – 12,35** | 4,72 |
| | Holdout 80/20 estratificado | 1 | 0,5 ms | 2,83 | **0,12 – 11,00** | 4,03 |
| | 5-Fold estratificado | 5 | 2 ms | 3,45 | 3,45 – 3,45 | 0,00 |
| | 10-Fold estratificado | 10 | 4 ms | 3,45 | 3,45 – 3,45 | 0,00 |
| Ridge λ=10 + `log1p` | **LOO** | 40 | 85 ms | 3,79 | 3,79 – 3,79 | 0,00 |
| | Holdout 80/20 | 1 | 2 ms | 50,54 ⚠️ | 0,65 – 12,44 | 459,9 |
| | Holdout 80/20 estratificado | 1 | 2 ms | 3,32 | **0,59 – 11,64** | 4,14 |
| | 5-Fold (sem estratificar) | 5 | 10 ms | 104,18 ⚠️ | 3,68 – 3,99 | 910,6 |
| | 5-Fold estratificado | 5 | 11 ms | 3,80 | 3,66 – 3,98 | 0,10 |
| | 10-Fold estratificado | 10 | 21 ms | 3,79 | 3,70 – 3,91 | 0,06 |
| RF + `log1p` (300 árvores) | **LOO** | 40 | **6,2 s** | 3,85 | 3,85 – 3,85 | 0,00 |
| | Holdout 80/20 | 1 | 0,15 s | 4,41 | 0,75 – 12,43 | 4,50 |
| | Holdout 80/20 estratificado | 1 | 0,16 s | 3,30 | 0,68 – 11,67 | 3,98 |
| | 5-Fold estratificado | 5 | **0,77 s** | 3,85 | 3,72 – 4,03 | 0,10 |
| | 10-Fold estratificado | 10 | 1,55 s | 3,83 | 3,76 – 3,90 | 0,05 |

**Com uma única avaliação, quantas vezes o Ridge parece melhor do que a baseline** (a conclusão do ODM2 inverte-se)?

| LOO | Holdout 80/20 | Holdout 80/20 estratificado | 5-Fold | 5-Fold estratificado | 10-Fold estratificado |
|---:|---:|---:|---:|---:|---:|
| 0% | **15%** | **4%** | 0% | 0% | 0% |

![Protocolos de validação](figuras/fig15_protocolos_validacao.png)

### 2.2 O que os números mostram

1. **O professor tem razão no custo.** O LOO treina o modelo n vezes. Com o Random Forest custa 6,2 s, contra 0,77 s no 5-Fold, ou seja, **8× mais**. Este custo multiplica-se em tudo o que repete a validação. Na **nested CV da regressão**, o ciclo externo era LOO e cada um dos 40 folds corria um GridSearch completo; com 300 permutações, o RF custaria ~31 min em LOO contra ~4 min em 5-Fold. Com um dataset real de milhares de episódios, o LOO seria inviável.
2. **Mas o K-Fold estratificado dá o mesmo resultado que o LOO.** MAE de 3,80 vs 3,79 (Ridge) e 3,85 vs 3,85 (RF), com uma dispersão mínima entre seeds (DP 0,05–0,10). **Trocar o LOO por K-Fold não muda nenhuma conclusão do projeto.**
3. **O holdout 80/20 continua inaceitável com n = 40**, mesmo estratificado:
   - o MAE da mesma baseline vai de 0,1 a 11 consoante a divisão;
   - em 15% das divisões (4% se estratificado) um holdout diria que **o Ridge bate a baseline**, a conclusão oposta à verdadeira;
   - a causa é o EP026 (≈ 62% da carga total): o resultado depende de ele calhar no teste (8 episódios) ou no treino.
4. **Estratificar é obrigatório, não opcional.** Sem estratificação, algumas divisões deixam o treino quase sem episódios positivos. O Ridge com `log1p` extrapola e o `expm1` faz explodir a previsão: em 100 divisões, uma única chega a MAE **4 626** (holdout) ou **9 118** (5-Fold), e é ela que puxa a média para 50–104. Estratificar por "teve / não teve dessaturação futura" (12 vs 28) elimina o problema.
5. **O LOO não é "melhor" só por ser determinístico.** O LOO dá sempre o mesmo número porque não tem aleatoriedade na divisão, mas isso não quer dizer que seja mais exato. A teoria (e o slide do espectro viés-variância) diz que o LOO tem **baixo viés** mas pode ter **alta variância** como estimador. O K-Fold repetido dá a mesma média e ainda mostra a incerteza (P5–P95), o que é mais informativo.

---

## 3. Análise crítica da nossa escolha original (LOO)

| | Avaliação |
|---|---|
| **O que fizemos bem** | Identificámos o problema real (o holdout mede a sorte da divisão) e provámo-lo com números (Figura 1). Usámos Stratified K-Fold × 10 na classificação, que é exatamente o "padrão de ouro" das aulas |
| **Onde falhámos** | Na regressão saltámos diretamente para o extremo do espectro (K = n) sem testar o meio-termo que as aulas recomendam (K = 5 a 10). Justificámos o LOO por "usar todos os episódios", mas o K-Fold também testa cada episódio exatamente uma vez |
| **O argumento do custo** | Com n = 40 e modelos simples, o custo do LOO é de segundos: não teve impacto prático *neste* projeto. Mas o critério do professor é de **método**: um protocolo que não escala não deve ser o padrão, sobretudo quando há uma alternativa equivalente e 8× mais barata |
| **Incoerência interna** | Usávamos protocolos diferentes na regressão (LOO) e na classificação (Stratified 5-Fold × 10). Passar a regressão para Stratified K-Fold repetido torna o plano de teste **uniforme** nos dois objetivos supervisionados |
| **O que não muda** | Nenhum número relevante: baseline 3,45, Ridge 3,79–3,80, RF 3,83–3,85. O ODM2 continua não atingido e a decisão de não aprovar o Ridge mantém-se |

---

## 4. Recomendação

**Substituir o LOO por Stratified 5-Fold (ou 10-Fold) repetido 10×, estratificado por `y > 0`, como protocolo principal da regressão.** O LOO fica num anexo como verificação.

| Opção | Custo | Fiabilidade com n = 40 | Alinhamento com as aulas | Veredicto |
|---|---|---|---|---|
| **A. Stratified 5-Fold × 10** (recomendado) | Baixo (5 treinos × 10) | Alta: igual ao LOO, DP 0,10 | Total: "K = 5 a 10, padrão da indústria"; mesmo protocolo da classificação | ✅ **Principal** |
| B. Stratified 10-Fold × 10 | Médio (10 × 10) | Alta: DP 0,05 | Total | ✅ Alternativa válida |
| C. LOO | Alto (n treinos) | Alta, mas sem medida de incerteza | Contra a recomendação de custo | 📎 **Anexo**, para mostrar ao professor |
| D. Holdout 80/20 estratificado repetido (Monte Carlo, ≥ 100×) | Baixo por repetição | Média, se reportar média e P5–P95 | Aceitável como compromisso | 🟡 Só se o professor exigir 80/20 |
| E. Holdout 80/20 único | Mínimo | **Muito baixa**: inverte a conclusão em 4–15% dos casos | O próprio slide aponta o risco | ❌ Não usar como resultado principal |

### Se o professor exigir mesmo o 80/20

1. **Estratificar** a divisão por `y > 0` (e, na classificação, pela classe).
2. **Repetir** a divisão muitas vezes (≥ 100 seeds) e reportar **média e P5–P95**, nunca um único número.
3. **Usar a mesma divisão** para todos os modelos, para que a comparação seja justa.
4. Mostrar a Figura 1 e a Figura 15 para documentar o risco, como pede o CRISP-DM na revisão do processo.

---

## 5. Como dizer isto ao professor

> "Tem razão quanto ao custo: o LOO treina o modelo 40 vezes e, com o Random Forest, demora 8 vezes mais do que um 5-Fold. Testámos as alternativas com os nossos dados. O Stratified 5-Fold repetido dá o mesmo MAE que o LOO (3,80 vs 3,79), com uma dispersão mínima entre seeds, e é o protocolo que já usávamos na classificação. Por isso vamos usá-lo como protocolo principal e deixar o LOO em anexo. Não voltámos ao holdout 80/20 porque, com 40 episódios, uma única divisão inverte a conclusão em até 15% dos casos: num deles o Ridge pareceria bater a baseline, quando não bate. É o risco que o próprio slide do holdout aponta."

### Perguntas prováveis

| Pergunta | Resposta |
|---|---|
| "Então porque usaram LOO?" | Para usar todos os episódios no teste com n = 40. Foi uma escolha defensável mas extrema; o K-Fold consegue o mesmo (cada episódio testado uma vez) com um custo 8× menor |
| "O 5-Fold com 40 episódios não tem folds pequenos?" | Cada fold tem 8 episódios, como o teste de um 80/20. A diferença é que o K-Fold faz isso 5 vezes e **junta** as 40 previsões, por isso o EP026 é sempre avaliado uma vez. Repetimos 10× para tirar a dependência da seed |
| "Porque estratificar uma regressão?" | O alvo tem 70% de zeros. Sem estratificar, há folds sem positivos no treino e o modelo com `log1p` gera previsões absurdas (vimos MAE de 50 a 104). Estratificar por "teve / não teve dessaturação" garante cerca de 2–3 positivos por fold |
| "E a nested CV e a permutação, também usam LOO?" | Na classificação não (Stratified 5-Fold × 10). Na regressão, a nested CV usava LOO no ciclo externo × GridSearch 5-Fold no interno: era a parte mais cara do pipeline, e passa também para Stratified 5-Fold. A formulação A (6 patologias, resposta direta ao enunciado) usa LOO por necessidade: há classes com 1 episódio, que não cabem em 5 folds estratificados |
| "Os resultados mudam?" | Não. Baseline 3,45; Ridge 3,80; RF 3,85. O ODM2 continua não atingido |

---

## 6. Alterações aplicadas (2026-12-03)

- [x] Trocar `LeaveOneOut()` por `StratifiedKFold(5, shuffle=True, random_state=s)` (s = 0–9, estratificado por `y > 0`) na comparação de métodos da regressão em `04_modeling/02_regressao_carga_dessaturacao.ipynb` e `04_sintese_modeling.ipynb`.
- [x] Trocar o ciclo **externo** da nested CV da regressão (`02_regressao_carga_dessaturacao.ipynb`, `for tr, te in LeaveOneOut().split(X)`) por Stratified 5-Fold. É o ponto onde o LOO mais pesa: 40 × GridSearch interno.
- [x] Formulação A (6 patologias, `03_classificacao_patologia.ipynb` §16b): mantém o LOO, porque o Stratified 5-Fold é impossível com classes de 1 episódio. Desde o alinhamento com o enunciado (03/12/2026), é a resposta direta ao ODM3; os grupos C/D são a reformulação complementar.
- [x] Atualizar a Tabela 13 e o §2.2 do `AASE_Modeling_Evaluation.md` (MAE em "Stratified 5-Fold × 10"; LOO passa para anexo).
- [x] Critério CS-DM2: o limiar continua MAE ≤ 0,9 × baseline = 3,107, porque a baseline dá 3,45 em ambos os protocolos.
- [x] Voltar a correr os notebooks e os testes (`.venv/bin/python -m pytest -q tests`).

**Resultado depois de voltar a correr tudo:** melhor modelo Ridge + `log1p` com MAE **3,80** em Stratified 5-Fold × 10 (3,75 em LOO); baseline 3,45; nested CV 3,74–3,76 (λ = 100 ou 1000 em 9 dos 10 folds externos). Nenhuma conclusão muda. Os 30 testes passam.
