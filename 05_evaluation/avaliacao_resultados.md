# Fase 5 — Tarefa 5.1: Avaliar resultados (CRISP-DM)

> **Documento de trabalho.** A referência é `05_evaluation/AASE_Modeling_Evaluation.md`.

**Projeto:** AASE 2026/27 · **Data:** 2026-11-22
**Fontes:** `AASE_DU_DP.md` §2.1.3–§2.1.4 (ON, CS-N), `04_modeling/relatorio_04.md` (resultados e ressalvas R1–R20)

> **Outputs CRISP-DM desta tarefa:** *Assessment of data mining results w.r.t. business success criteria* · *Approved models*.
> **RESULTS = MODELS + FINDINGS:** as descobertas que não são modelos (secção 4) também contam como resultados do projeto.

---

## 1. Avaliação face aos critérios de sucesso de negócio

| Objetivo | Critério de negócio | Evidência (Iteração 2) | Veredicto |
|---|---|---|---|
| **ON1**: perfis fisiológicos distintos | **CS-N1:** subgrupos interpretáveis e distinguíveis; significado assistencial viável | k-Means k = 2, silhueta 0,355 (Ward 0,353). Perfil **estável** (n = 36: SpO₂ mín. 92,4%, FC 139, 0,04% das horas em dessaturação) vs perfil **com dessaturações** (n = 11: SpO₂ mín. 87,2%, FC 151, 2,5%). 89% dos episódios do segundo perfil com patologia são respiratórios, contra 57% no primeiro (Fisher p = 0,12) | **Atingido em grande parte.** Os perfis são interpretáveis e distinguíveis. Falta a validação por um clínico (R17). Como o próprio CS-N1 prevê, a associação a risco não é demonstrada |
| **ON2**: antecipar a duração do internamento (enunciado, ODM2 principal) | Estimativa quantitativa da *length of stay* às 24h (mesma regra do CS-DM2) | O melhor modelo (RF + `log1p`, 16 preditores das 24h) empata com a mediana: MAE 6,30 vs 6,35 dias (Stratified 5-Fold × 10), R² −0,12, nested 6,46, permutação p = 0,14. Nenhum preditor com \|ρ\| > 0,3 | **Não atingido.** Os sinais vitais das primeiras 24h não contêm a informação que determina a duração (idade gestacional, peso, suporte ventilatório não estão nos dados) |
| **ON2**: antecipar a severidade (BU, complementar) | **CS-N2:** estimativa quantitativa da carga de dessaturação futura | Nenhum modelo bate a baseline "prever zero" (melhor MAE 3,80 vs 3,45 em Stratified 5-Fold × 10; 3,75 em LOO; R² −0,04). O alvo é zero-inflated (70% de zeros) e dominado pelo EP026 (≈ 62% da soma) | **Não atingido.** *Finding* complementar: **a ocorrência** de dessaturação futura tem sinal modesto (LogReg AUC 0,64, Kappa 0,28), e a SpO₂ mínima das primeiras 24h tem AUC 0,75 (exploratório, R15) |
| **ON3**: apoiar o diagnóstico diferencial | **CS-N3:** discriminação acima da prevalência histórica | 6 patologias (enunciado): kNN k=5 em LOO, Kappa 0,17, BalAcc 0,21 vs 0,17, p = 0,04, mas recall DMH 96%, icterícia 29% e **0%** em CMV, anemia, DBP e PCA. Grupos C (3): kNN Kappa 0,26 (nested 0,19), BalAcc 0,49 vs 0,33 da baseline, permutação p = 0,04. Grupos D (resp. vs não resp.): RF Kappa 0,30 (nested 0,15), AUC 0,64, p = 0,12 | **Parcialmente atingido**, e só com patologias agrupadas. Há discriminação acima da prevalência (indício significativo na opção C, sem correção para comparações múltiplas, R9), mas é fraca (Kappa "razoável") |
| Transversal | **CS-N4:** linguagem acessível a profissionais de saúde | [`resumo_clinico.md`](resumo_clinico.md) | **Atingido** com o resumo clínico. Falta confirmar com um profissional de saúde que o texto é compreensível |

### 1.1 Interpretação clínica (ação 1.1)

- **ON1:** o serviço pode distinguir, com os sinais vitais que já recolhe, um grupo de recém-nascidos que **dessatura de forma recorrente** (cerca de 1 em cada 4 episódios). É uma etiqueta descritiva útil para vigilância. **Não** é uma escala de risco: sem outcomes (eventos adversos, ventilação, mortalidade) não sabemos se esse grupo tem pior evolução.
- **ON2:** com 24h de monitorização **não se consegue dizer quanto** um recém-nascido vai dessaturar depois. Consegue-se, com pouca fiabilidade, dizer **se** é provável que volte a dessaturar. O melhor sinal é simples: a SpO₂ mínima nas primeiras 24h.
- **ON3:** o perfil fisiológico global de um episódio é **compatível** com doença respiratória vs não respiratória, mas o modelo erra em cerca de 1 de cada 3 episódios. Não distingue patologias específicas (icterícia, CMV, anemia não têm assinatura em SpO₂/FC/perfusão). Como o BU já definia, trata-se de uma associação **retrospetiva** (features do episódio completo), não de um diagnóstico precoce.

### 1.2 Comparação com o conhecimento existente (ação 1.2)

| Resultado | Confirmação ou novidade? |
|---|---|
| SpO₂ baixa e variável associada a doença respiratória (DMH, DBP) | **Confirmação.** É o esperado clinicamente: a DMH compromete as trocas gasosas. Dá credibilidade aos modelos, mas não acrescenta conhecimento clínico |
| FC mais elevada no perfil com dessaturações (151 vs 139 bpm) | **Confirmação plausível:** taquicardia compensatória em hipoxemia |
| Quem dessatura nas primeiras 24h tende a voltar a dessaturar | **Confirmação** da prática clínica (persistência). O contributo do projeto é **quantificar** que este sinal simples (AUC 0,75) é melhor do que modelos multivariáveis com este n |
| Os sinais vitais agregados não distinguem icterícia, CMV ou anemia | **Confirmação negativa:** estas patologias não têm uma assinatura esperada em SpO₂/FC |
| A carga de dessaturação acumulada depende do tempo de monitorização (ρ = 0,46) | **Novo para o projeto** (metodológico): o indicador definido no BU mistura gravidade com duração da observação |
| A estrutura dos dados é essencialmente binária (dessatura / não dessatura) | **Novo para o projeto:** com estes sinais não há mais do que uma fronteira clara entre doentes |

### 1.3 Regra de comparação (ação 1.3)

Os objetivos **não se ordenam entre si**: cada um tem o seu alvo, a sua métrica e o seu critério (silhueta, MAE em dias, MAE de carga, Kappa), por isso um *ranking* entre objetivos não teria significado. Cada objetivo é avaliado apenas contra o seu próprio critério de negócio (tabela da secção 1) e a sua própria baseline.

As comparações feitas no projeto são sempre **entre métodos aplicados ao mesmo problema com as mesmas regras** (mesmo alvo, mesma formulação, mesma métrica e mesmo protocolo de validação): por exemplo, kNN vs Random Forest vs Árvore na formulação D, ou Ridge vs RF vs mediana na duração do internamento. As formulações A, C e D da classificação também não se comparam entre si (6, 3 e 2 classes; a A usa LOO). Ver `AASE_Modeling_Evaluation.md` §2.4.1 e a Figura 7 (`fig06_comparacao_metodos.png`).

### 1.4 Declaração final (ação 1.4)

| Objetivo | O projeto cumpre o objetivo inicial? |
|---|---|
| ON1 | **Sim, com reservas:** perfis identificados e interpretáveis; validação clínica pendente |
| ON2 | **Não**, nem na formulação do enunciado (*length of stay*) nem na do BU (magnitude). Há um resultado parcial que sugere reformular o objetivo (secção 5) |
| ON3 | **Parcialmente:** discriminação acima da prevalência apenas entre grupos de patologias, não entre patologias |

**Em resumo:** o projeto mostra que os sinais vitais agregados de um internamento neonatal contêm **algum** sinal clínico (oxigenação), suficiente para descrever perfis e associá-los modestamente a doença respiratória. **Não** são suficientes, com 39–47 episódios, para previsões quantitativas ou diagnósticos específicos. Todos os resultados estão condicionados pela amostra pequena (R4).

---

### 1.5 Figuras de suporte

Geradas por [`05_figuras_evaluation.ipynb`](05_figuras_evaluation.ipynb) em `figuras/`:

| Figura | Conteúdo |
|---|---|
| `fig10_criterios_sucesso.png` | Cada objetivo face à sua baseline e aos seus limiares CS-DM, um painel por problema (Kappa fixo vs nested, p de permutação; C e D separados) |
| `fig11_perfis_centroides.png` | Diferença entre os centroides dos dois perfis, em DP da amostra |
| `fig12_alvo_regressao.png` | Alvo zero-inflated, peso do EP026 e dependência da cobertura (F1–F3) |
| `fig13_triagem_24h.png` | ROC da regra "SpO₂ mínima nas 24h" (AUC 0,75; corte descritivo ≤ 92,3%: sensibilidade 83%, especificidade 68%, *in-sample*, R15) |
| `fig14_modelos_aprovados.png` | Modelos aprovados, estatuto e uso no BI |

## 2. Modelos aprovados (ação 1.5)

| Modelo | Ficheiro | Aprovado? | Uso aprovado | Justificação |
|---|---|---|---|---|
| k-Means k = 2, 6 features | `clu_kmeans_k2` | ✅ **Aprovado (exploratório)** | Etiqueta descritiva de perfil fisiológico por episódio no BI | Cumpre CS-DM1 conservador e CS-N1 (parte dos dados); interpretável; confirmado pelo Ward |
| kNN k = 5, grupos C | `cls_C_knn5` | ✅ **Aprovado (apoio retrospetivo)** | Grupo de patologia "compatível" com o perfil, com aviso de incerteza | Único resultado com p < 0,05 (permutação) e Kappa > 0,20 com hiperparâmetros fixos |
| Random Forest, grupos D | `cls_D_rf` | ✅ **Aprovado (apoio retrospetivo)** | Probabilidade de perfil respiratório; importância das variáveis | Leitura clínica mais direta (resp. vs não resp.); AUC 0,64. Não significativo (p = 0,12): sempre apresentado com a ressalva |
| Árvore d = 3, grupos D | `cls_D_arvore` | 🟡 **Só como explicação** | Mostrar a regra da raiz (`SpO₂ mín. ≤ 94%`) | Os ramos abaixo da raiz são instáveis (R14); não serve como protocolo |
| LogReg (parte 1 do hurdle) | `reg_hurdle_parte1_logreg` | 🟡 **Candidato, não aprovado** | Indicador de "risco de dessaturação futura" após 24h, a validar | Sinal modesto (AUC 0,64); não responde ao CS-N2 tal como formulado |
| Regra "SpO₂ mínima nas 24h" | (sem ficheiro: regra) | 🟡 **Hipótese a validar** | Idem | AUC 0,75, mas encontrada depois de ver os dados (R15) |
| RF + `log1p`, duração do internamento | `reg_los_rf` | ❌ **Não aprovado** | — | Empata com a mediana (MAE 6,30 vs 6,35 dias; p = 0,14) |
| kNN k=5, 6 patologias | `cls_A_knn5` | ❌ **Não aprovado** | — | Só reconhece a DMH; F1 0,20 e BalAcc 0,21 abaixo do CS-DM3 |
| Ridge + `log1p` | `reg_ridge_log1p` | ❌ **Não aprovado** | — | Não bate a baseline (MAE 3,80 vs 3,45); o nested CV escolhe a regularização máxima (sem sinal) |

**Condições comuns a todos os modelos aprovados:**

1. Uso **exploratório / retrospetivo**, nunca como decisão clínica automática.
2. Apresentar sempre a incerteza (Kappa nested 0,15–0,20; n = 39–47).
3. Reconstruir com uma janela inicial antes de qualquer uso prospetivo (R7).
4. Revalidar com dados de outra época antes de generalizar (sem validação temporal nem externa).

---

## 3. Outras descobertas — *findings* (ação 1.6)

| # | Descoberta | Impacto |
|---|---|---|
| F1 | **Alvo de regressão zero-inflated:** 28 de 40 episódios (70%) sem dessaturação futura | Explica por que "prever zero" é difícil de bater; sugere uma formulação binária |
| F2 | **O EP026 domina o alvo** (85,57, ≈ 62% da soma); sem ele, o MAE da baseline passa de 3,45 para 1,35 | O RMSE (~14) é quase só o erro nesse episódio; o erro perigoso (subestimar casos graves) não é evitado por nenhum modelo |
| F3 | **O alvo depende da cobertura de registos** (Spearman ρ = 0,46, p = 0,003) | A carga acumulada mistura gravidade com tempo de monitorização; propor normalização por hora |
| F4 | **Reconciliação de IDs:** 58 IDs brutos distintos nos sinais vitais → 47 episódios únicos após normalização dos identificadores; 8 episódios sem patologia registada → 39 na classificação; 7 sem cobertura suficiente → 40 na regressão | Reduz a amostra e limita a análise conjunta (risco R3 do BU confirmado) |
| F5 | **Empate na patologia predominante do EP001**, resolvido como DBP após corrigir o `MAPA_PAT` | A harmonização de nomes (risco R4 do BU) teve impacto real num rótulo |
| F6 | **Holdout 80/20 instável:** em 500 divisões, o MAE da baseline varia entre 0,03 e 12,5 (P5–P95) | Com n ≈ 40, um holdout mede a sorte da divisão; justificou a validação cruzada estratificada repetida (comparação de protocolos: `analise_critica_loo_vs_holdout.md`) / Stratified K-Fold |
| F7 | **F1-macro ≈ 0,49 ao acaso** num problema binário balanceado | Os critérios CS-DM3 baseados em F1 são pouco informativos com 2 classes; o Kappa é a métrica honesta |
| F8 | **A oxigenação (SpO₂ mínima e variabilidade) é a informação dominante** nas três tarefas; a perfusão quase não contribui | Orienta a recolha e os indicadores do BI (Projeto 2) |
| F9 | **6 patologias com 1–2 episódios em 3 delas** | Classificação a 6 classes só reconhece a DMH (recall 0% em 4 patologias); o agrupamento já estava previsto como contingência no BU (risco R1) |

---

## 4. Novos objetivos de negócio que surgiram (ação 1.7)

1. **Triagem de risco de dessaturação às 24h** (binária: "vai voltar a dessaturar?") em vez da magnitude. Há sinal (AUC 0,64–0,75) e é mais útil para priorizar a vigilância.
2. **Indicador de carga normalizado** (carga por hora monitorizada) para separar gravidade de duração.
3. **Perfil respiratório vs não respiratório** como leitura de apoio, em vez da patologia específica.

---

## 5. Recomendações para futuros projetos de data mining (ação 1.8)

- **Mais episódios** (várias épocas, ou vários serviços): é a limitação estrutural de todos os resultados.
- **Outcomes clínicos** (eventos adversos, necessidade de ventilação, mortalidade, *length of stay*) para transformar perfis em categorias de risco.
- **Dados de contexto** hoje ausentes: idade gestacional, peso ao nascer, suporte respiratório (FiO₂, ventilação). Sem eles, parte da variação da SpO₂ não é explicável.
- **Features temporais intra-episódio** (tendências, variabilidade horária, tempo até à primeira dessaturação).
- **Validação por um neonatologista** dos perfis e das regras, e **definição dos custos dos erros** para escolher limiares de decisão (R16).
- **Validação temporal** (treinar num período, testar no seguinte).
