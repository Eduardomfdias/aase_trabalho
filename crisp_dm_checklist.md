# Checklist CRISP-DM — Projeto AASE 2026/27

Projeto: **NeoData Clinics — Análise de Sinais e Episódios Clínicos Neonatais**  
Estado global: **Fases 1 a 3 Concluídas ✅ | Fase 4 Modeling — Iteração 2 concluída ✅ (`04_modeling/04_sintese_modeling.ipynb`) | Fase 5 Evaluation concluída ✅ (`05_evaluation/AASE_Modeling_Evaluation.md`) | Fase 6 (Deployment / Projeto 2) Por Realizar ⏳**

---

## Fase 1 — Business Understanding (Compreensão do Negócio) ✅

- [x] **Determinar Objetivos de Negócio**
  - [x] Background — contexto da neonatologia e vigilância intensiva (`§2.1.1`)
  - [x] Objetivos de negócio — ON1 (estratificação), ON2 (antecipar severidade), ON3 (apoio ao diagnóstico) (`§2.1.2`)
  - [x] Critérios de sucesso de negócio — CS-N1 a CS-N4 (`§2.1.3`)
- [x] **Avaliar a Situação**
  - [x] Inventário de recursos (`§2.2.1`)
  - [x] Requisitos, pressupostos e restrições (`§2.2.2`)
  - [x] Riscos e contingências (`§2.2.3`)
  - [x] Terminologia e glossário clínico (`§2.2.4`)
  - [x] Custos e benefícios esperados (`§2.2.5`)
- [x] **Determinar Objetivos de Prospeção de Dados**
  - [x] Objetivos analíticos — ODM1 (clustering), ODM2 (regressão 24h), ODM3 (classificação) (`§2.3.1`)
  - [x] Critérios de sucesso de prospeção (`§2.3.2`)
- [x] **Produzir Plano do Projeto**
  - [x] Plano de trabalho pelas seis fases CRISP-DM (`§2.4.1`)
  - [x] Avaliação inicial de ferramentas e bibliotecas (`§2.4.2`)

---

## Fase 2 — Data Understanding (Compreensão dos Dados) ✅

- [x] **Recolher Dados Iniciais**
  - [x] Leitura dos ficheiros brutos `1_sinais_vitais_por_hora-1.csv` e `3_patologias_por_dia-1.csv`
- [x] **Descrever Dados**
  - [x] Dicionário de dados, tipos de campos, contagem de registos e identificadores
- [x] **Explorar Dados**
  - [x] Exploração descritiva no notebook `02_data_understanding/eda_aase.ipynb`
  - [x] Análise de padrões circadianos, temporais e intra-episódio
  - [x] Matriz de correlação entre sinais vitais
- [x] **Verificar Qualidade dos Dados**
  - [x] Identificação de formatos de data não padronizados e datas inválidas (`2024-02-31`)
  - [x] Identificação de 242 registos inválidos (149 com valores em falta, 78 fora dos intervalos definidos [70 sinais vitais + 8 horas inválidas] e 15 não numéricos)
  - [x] Deteção de 60 grupos de timestamps duplicados (cópias exatas)
  - [x] Relatório detalhado em `02_data_understanding/relatorio_du_proposta.md` (consolidado em `AASE_DU_DP.md`)

---

## Fase 3 — Data Preparation (Preparação dos Dados) ✅

- [x] **Selecionar Dados**
  - [x] Reconciliação de identificadores: 58 brutos → 47 normalizados em SV; 45 brutos → 39 normalizados em Patologias
  - [x] Critérios de elegibilidade temporal para regressão ($\ge 5$ SpO₂ inicial, $\ge 3$ SpO₂ futuro → 40 episódios)
- [x] **Limpar Dados**
  - [x] Filtros de validade (9 615 registos mantidos, 242 excluídos: 149 em falta, 78 fora dos intervalos, 15 não numéricos)
  - [x] Consolidação de leituras concorrentes pela mediana
- [x] **Construir Dados**
  - [x] Engenharia de atributos nas primeiras 24h e no episódio completo
  - [x] Variável-alvo analítica: `carga_dessaturacao_futura` = $\sum(90 - \text{SpO}_2)$ para SpO₂ < 90% após 24h
  - [x] `duracao_dias` definido em `dataset_final.csv` como contagem de datas de calendário distintas; na regressão do enunciado (`dataset_los_24h.csv`), `los_dias` mede o intervalo contínuo entre o 1.º e o último timestamp (+1 h, / 24; *proxy* da monitorização, r = 0,996 com `duracao_dias`)
- [x] **Integrar Dados**
  - [x] Cruzamento de sinais vitais e patologias predominantes (39 com diagnóstico, 8 sem diagnóstico)
  - [x] Ficheiro consolidado `dataset_final.csv` (47 episódios)
- [x] **Formatar Dados**
  - [x] Prevenção estrita de data leakage
  - [x] Normalização Z-score calculada apenas no conjunto de treino
  - [x] Dataset preditivo `dataset_regressao_24h.csv` (40 episódios elegíveis)
  - [x] Validação automática por asserções em `validacao_data_preparation.ipynb` e `tests/test_pipeline.py`

---

## Fase 4 — Modeling (Modelação) ✅ — consolidado em `04_modeling/04_sintese_modeling.ipynb`

- [x] **Selecionar Técnicas de Modelação** (`04_sintese_modeling.ipynb` §1)
  - [x] Técnicas por ODM com justificação; tabela de pressupostos verificada com os dados; técnicas excluídas (MLP, SMOTE, PCA como input)
  - [x] Clustering: k-Means e Ward, k = 2..10 · Regressão: Baseline, OLS, Ridge (+log1p), Poisson, Árvore, RF · Classificação: Baseline, kNN, Árvore, NB, LogReg, RF
- [x] **Gerar Plano de Teste** (`04_sintese_modeling.ipynb` §2)
  - [x] Classificação: Stratified 5-Fold × 10 (C/D), LOO só para 6 classes; teste de permutação
  - [x] Regressão: LOO (R² sobre previsões out-of-fold agregadas)
  - [x] Nested CV para ajuste de hiperparâmetros sem otimismo
  - [x] Holdout 80/20 abandonado como avaliação principal (variância demonstrada com 500 divisões)
- [x] **Construir Modelos** (`04_sintese_modeling.ipynb` §3)
  - [x] Tabela de parâmetros com justificação
  - [x] Modelos guardados em `04_modeling/modelos/` (`.joblib` + metadados JSON)
  - [x] Descrição: regras da árvore com cobertura/precisão, importâncias RF, centróides dos perfis
- [x] **Avaliar Modelos** (`04_sintese_modeling.ipynb` §4)
  - [x] Ranking formal por ODM (silhueta / MAE / Kappa)
  - [x] CS-DM1 conservador ✅ (silhueta 0,355) · CS-DM2 ❌ (nenhum modelo bate a mediana) · CS-DM3 C ✅ significativo (p = 0,04), D ✅ nominal não significativo (p = 0,12)
  - [x] Revisão do CS-DM3 com Kappa (> 0,20 / > 0,40)
  - [x] Revised parameter settings (Iteração 1 → 2); plausibilidade clínica; potencial de deployment
  - [ ] Comentários de especialista do domínio — sem clínico disponível (limitação declarada)

---

## Fase 5 — Evaluation (Avaliação) ✅ — consolidado em `05_evaluation/AASE_Modeling_Evaluation.md`

- [x] **Avaliar Resultados face aos Objetivos de Negócio**
  - [x] ON1 (Perfis fisiológicos): **Atingido em grande parte** via clustering não supervisionado (dois perfis fisiológicos interpretáveis e estáveis; falta validação clínica e associação a risco, e parte da separação acompanha a duração da monitorização).
  - [x] ON2 (Antecipar duração do internamento / severidade respiratória): **Não atingido**. Nem a duração (`los_dias`, MAE 6,30 vs 6,35 dias) nem a carga de dessaturação futura superam a baseline às 24h.
  - [x] ON3 (Apoio ao diagnóstico): **Parcialmente atingido (exploratório e retrospetivo)**. Sinais vitais do episódio completo não discriminam as 6 patologias específicas (só reconhecem DMH); com patologias agrupadas (C-kNN), há associação fraca (Kappa 0,26 fixo, 0,19 em nested CV, p = 0,040 nominal, não significativo após Bonferroni).
- [x] **Revisão do Processo (Quality Assurance)**
  - [x] Auditoria técnica integral: eliminação de discrepâncias de contagem, correção de imputação de missing values, erradicação de riscos de data leakage, verificação dos 15 duplicados de patologias (0 alterações de classe) e 33 testes automáticos.
- [x] **Determinar Próximos Passos**
  - [x] Documentação das lições aprendidas, errata (E1–E16) e limitações remanescentes
  - [x] Decisão de avançar para o Projeto 2 (BI) com 2 modelos aprovados (`clu_kmeans_k2`, `cls_C_knn5`, uso exploratório/retrospetivo) e recomendar reformulação do ON2 como triagem binária às 24h

---

## Fase 6 — Deployment (Implantação / Projeto 2) ⏳

- [ ] **Planear Deployment**
  - [ ] Integração dos modelos de prospeção de dados na componente analítica do sistema de BI
- [ ] **Planear Monitorização e Manutenção**
  - [ ] Estratégia de re-treino à medida que novos episódios clínicos forem registados
- [ ] **Produzir Relatório Final e Apresentação**
  - [ ] Demonstração prática do sistema de BI e dashboards (semana 11–16 janeiro 2027)
- [ ] **Rever Projeto e Lições Aprendidas**
  - [ ] Relatório final consolidado do Projeto 2 (17 janeiro 2027)
