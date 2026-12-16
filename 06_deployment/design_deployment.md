# Desenho — Deployment AASE (Projeto 2: sistema de BI em Streamlit)

**Data:** 2026-12-16 · **Estado:** para aprovação (revisto após a verificação do revisor) · **Pasta:** `06_deployment/`
**Regra do projeto:** nunca fazer commits (só o utilizador faz `git commit`).

---

## 1. Intenção e porquê

O Projeto 2 do enunciado pede a fase de Deployment do CRISP-DM sob a forma de um **sistema de BI** que
use os dados e os modelos do Projeto 1 para cumprir os objetivos do BU. O sistema tem de incluir:

| Componente pedida | Peso | Como é coberta aqui |
|---|---|---|
| Arquitetura do sistema | 10% | ETL → DuckDB → Streamlit, documentada com diagrama |
| Modelo multidimensional | 10% | Esquema em estrela no DuckDB |
| Componente analítica (modelos de DM) | 20% | Previsões calculadas no ETL e guardadas no Data Warehouse, mais inferência ao vivo no simulador |
| Indicadores (KPI) | 10% | KPIs do serviço e KPIs sobre as previsões |
| Dashboards | 10% | Páginas Streamlit com gráficos Plotly interativos |
| Qualidade e eficiência | 10% | Testes, reprodutibilidade, tempos de resposta |
| Demonstração | 10% | Demo ao vivo entre 11 e 16/01/2027, incluindo a chegada de um episódio novo |

**Decisões do utilizador:**
- O Streamlit é o sistema de BI **completo** (sem Power BI nem Tableau), com DuckDB e ETL em Python.
- **Enquadramento A:** a app apresenta-se como ferramenta do serviço de neonatologia (NeoData Clinics). O percurso CRISP-DM do Projeto 1 fica numa secção própria, "Como foi construído".
- **Arquitetura 1:** as previsões são calculadas no ETL (*batch scoring*) e guardadas no Data Warehouse. Só o simulador e o upload de um episódio novo usam inferência ao vivo.
- Mostrar "tudo o que foi feito até agora", com gráficos interativos, mas com o foco no deployment.

**Público:** o professor e a turma, na demonstração. A *persona* da narrativa é a equipa clínica ou a gestão
do serviço. O critério CS-N4 do BU aplica-se: linguagem acessível a profissionais de saúde.

## 2. Objetivos, não-objetivos e anti-objetivos

**Objetivos**
- G1. ETL reprodutível com um só comando: CSV brutos → limpeza (as mesmas regras da DP) → features → previsões → DuckDB.
- G2. Esquema em estrela documentado (factos e dimensões), consultado pela app com SQL.
- G3. Dashboard operacional: KPIs, lista de episódios e ficha de episódio com sinais ao longo do tempo e previsões.
- G4. Componente analítica com todos os modelos relevantes, cada um com aviso de fiabilidade e *model card*.
- G5. Simulador "e se…" e upload de um episódio novo, que passa pelo ETL incremental e é pontuado ao vivo.
- G6. Secção "Como foi construído": EDA, comparação de modelos e avaliação, em versão interativa.
- G7. Monitorização simples: versão do modelo, data de pontuação e distribuição das features novas face ao treino (*drift*).

**Não-objetivos**
- Retreinar modelos na app ou no ETL. As previsões usadas são as dos `.joblib` congelados em `04_modeling/modelos/`. **Única exceção (decisão do utilizador, 16/12):** o ETL treina cópias (`sklearn.base.clone`) só para calcular previsões *out-of-fold* (`cross_val_predict`), com a mesma configuração e a mesma divisão Stratified 5-Fold da Fase 4 (seed fixa). Essas cópias nunca substituem os modelos congelados.
- Autenticação, multiutilizador, base de dados em servidor ou API separada.
- Integração com sistemas hospitalares reais ou dados em tempo real.

**Anti-objetivos (falhas, mesmo que a app funcione)**
- Apresentar previsões como diagnóstico ou como escala de risco validada. Todos os modelos fracos aparecem com o aviso explícito definido em `05_evaluation/proximos_passos.md` §2.
- Mostrar previsões *in-sample* (episódios de treino) como se fossem desempenho real. Cada previsão tem de indicar se o episódio foi de treino ou de teste.
- Divergência silenciosa entre as features do ETL e as da Data Preparation: o modelo recebia features diferentes das que viu no treino.
- Uma demo que depende de internet ou que demora mais de alguns segundos por página.

## 3. Restrições

- Python 3.12 e o `.venv` do projeto. O `scikit-learn==1.9.1` tem de ficar fixo para os `.joblib` abrirem.
- Acrescentar ao `requirements.txt`: `streamlit`, `plotly` (já instalados: 1.68 e 6.9) e `duckdb`.
- Dados: 47 episódios pseudonimizados após a normalização dos IDs (`dados_aase_202627/`), 39 deles com patologia. O ficheiro `.duckdb` é gerado, não é versionado e vai para o `.gitignore`.
- Limiares clínicos (CLAUDE.md): SpO₂ ∈ [50,100], FC ∈ [50,350], perfusão ∈ [0,20], dessaturação = SpO₂ < 90%.
- O código da app pode usar pandas. A regra "sem pandas" vale só para o EDA (os notebooks de modelação já são exceção).
- Nunca fazer commits.

## 4. Abordagens consideradas

| # | Abordagem | Prós | Contras | Decisão |
|---|---|---|---|---|
| 1 | Previsões calculadas no ETL e guardadas no Data Warehouse, inferência ao vivo só no simulador e no upload | Arquitetura clássica de DM integrado em BI (Azevedo & Santos, ref. 9 do enunciado); KPIs sobre previsões; histórico; rapidez | ETL um pouco mais trabalhoso | **Escolhida** |
| 2 | Tudo calculado ao vivo na app | Mais simples | As previsões não ficam no Data Warehouse; componente analítica mais fraca | Rejeitada |
| 3 | FastAPI com os modelos + Streamlit como cliente | Deployment "de produção" | Dois serviços na demo, mais pontos de falha, sem ganho de nota | Rejeitada |

Enquadramentos considerados: **A** (ferramenta do serviço + secção do projeto), **escolhido**; **B** (visita guiada fase a fase ao CRISP-DM), rejeitado porque parece um relatório e dá pouco peso ao deployment.

## 5. Arquitetura

```text
dados_aase_202627/*.csv ──┐
upload de episódio novo ──┼─► etl/  extract → transform (limpeza + features) → score (joblib) → load
                          │                                                         │
04_modeling/modelos/*.joblib + *.json ─────────────────────────────────────────────┤
                                                                                    ▼
                                                                 06_deployment/dw/aase.duckdb
                                                                                    │  SQL
                                                                                    ▼
                                                                    app/ (Streamlit + Plotly)
```

Estrutura proposta de `06_deployment/`:

```text
06_deployment/
├── design_deployment.md        ← este documento
├── README.md                   ← como correr (ETL, app, testes)
├── etl/
│   ├── run_etl.py              ← ponto de entrada: python -m etl.run_etl [--episodio ficheiro.csv]
│   ├── extract.py
│   ├── transform.py            ← regras de limpeza e cálculo de features (fonte única)
│   ├── score.py                ← carrega os modelos e escreve fact_predicao
│   └── schema.sql              ← DDL do esquema em estrela
├── dw/aase.duckdb              ← gerado (ignorado pelo git)
├── app/
│   ├── Inicio.py               ← entrada do Streamlit (KPIs do serviço)
│   ├── pages/…                 ← ver §7
│   └── lib/ (db.py, charts.py, avisos.py)
├── dados_demo/                 ← episódio(s) reservado(s) para o upload na demo
└── tests/                      ← paridade de features, integridade do esquema, smoke tests da app
```

## 6. Modelo multidimensional (esquema em estrela)

**Factos**
- `fact_sinais_hora`, com grão episódio × hora: `episodio_key`, `tempo_key`, `sat_o2`, `puls_rate`, `perfusion`, `valido` (bool), `motivo_invalido`, `dessaturacao` (bool), `carga_desat` (90−SpO₂ se < 90, senão 0).
- `fact_patologia_dia`, com grão episódio × dia × patologia: `episodio_key`, `data_key`, `patologia_key`.
- `fact_episodio`, com grão episódio (*snapshot*): as features do episódio completo e das primeiras 24h, `los_dias`, a patologia predominante, `n_registos` e `pct_validos`.
- `fact_predicao`, com grão episódio × modelo × tipo × execução: `episodio_key`, `modelo_key`, `execucao_id`, `tipo` (`congelado` = previsão do `.joblib`, sempre *in-sample* nos episódios existentes; `oof` = previsão de validação cruzada, para a vista "desempenho real"), `valor_previsto` (texto ou número), `probabilidade`/`score`, `in_sample` (bool), `data_pontuacao`. Os episódios novos só têm previsões `congelado`, com `in_sample = false`.

**Dimensões**
- `dim_episodio`: código, mês de admissão, duração, `origem` (`base` = dados do projeto, todos usados no treino; `demo` = episódio de demonstração), perfil atribuído.
- `dim_tempo`: data, hora, dia da semana, mês, turno (manhã/tarde/noite), hora do internamento (0…n).
- `dim_patologia`: nome normalizado (`MAPA_PAT`), grupo C (Respiratória/Icterícia/Outras), grupo D (Resp./Não resp.).
- `dim_modelo`: id, tarefa, ODM/ON, algoritmo, features, métricas de CV, `aprovado_deployment`, aviso, versão do sklearn e data (tudo lido dos `.json`).

## 7. Páginas da app

```text
┌ Sidebar ────────────┐  ┌──────────────────────────────────────────────────────┐
│ NeoData · Neonatal  │  │ KPIs: episódios · LOS mediana · % horas em desat ·   │
│ ── Serviço ──       │  │       % perfil c/ dessaturações · qualidade dados    │
│ Início (KPIs)       │  │ [filtros: mês · patologia · perfil · conjunto]       │
│ Episódios           │  │ gráfico: episódios por perfil × grupo de patologia   │
│ Ficha do episódio   │  │ gráfico: dessaturações por hora do dia / turno       │
│ Simulador "e se…"   │  │ tabela: episódios em alerta (perfil c/ desat.)       │
│ Novo episódio       │  └──────────────────────────────────────────────────────┘
│ ── Modelos ──       │
│ Model cards         │
│ Monitorização       │
│ ── Como foi feito ──│
│ CRISP-DM · EDA      │
│ Modelação/Avaliação │
│ Arquitetura · DW    │
└─────────────────────┘
```

1. **Início (KPIs do serviço):** cartões de KPI com filtros globais e 3 ou 4 gráficos Plotly. Os KPIs vêm do Data Warehouse. **Só entram aqui os dados reais e os modelos aprovados** (perfil `clu_kmeans_k2` e grupo respiratório `cls_C`/`cls_D`). A duração do internamento e as 6 patologias não aparecem como KPI de destaque (decisão do utilizador).
2. **Episódios:** tabela filtrável (perfil, grupo previsto vs. real, LOS previsto vs. real) que abre a ficha. As comparações "previsto vs. real" usam sempre as previsões `oof`.
3. **Ficha do episódio:** séries temporais de SpO₂/FC/perfusão com a banda de dessaturação, as patologias ao longo dos dias e um cartão por modelo (previsão do modelo congelado marcada "em treino", previsão `oof` ao lado, confiança e aviso). A duração do internamento e as 6 patologias levam um selo "experimental / desempenho fraco". Inclui a explicação SHAP do episódio a partir de `05_evaluation/shap_por_episodio.csv`, quando existir.
4. **Simulador "e se…":** *sliders* com as features, inicializados com um episódio real ou com os centroides. O perfil, o grupo de patologia, a LOS e a probabilidade de dessaturação futura são recalculados ao vivo. Inclui a regra da árvore (SpO₂ mín. ≤ 94%) como explicação.
5. **Novo episódio:** upload de um CSV com o formato do bruto → validação → ETL incremental → pontuação → gravação no Data Warehouse com `conjunto = novo` → ligação para a ficha. **Episódio de demonstração (decisão do utilizador):** `dados_demo/EPN01.csv` (e opcionalmente o `EPN01_patologias.csv`) é uma réplica de um episódio real com novo código e um ligeiro ruído gaussiano nos sinais (seed fixa), gerada por `dados_demo/gerar_demo.py`. Na app aparece sempre identificado como "episódio de demonstração (réplica de EPxxx)". O episódio real a replicar fica à escolha de quem constrói: deve ter pelo menos 24h válidas e, de preferência, cair no perfil com dessaturações, para a demo ser interessante.
6. **Model cards:** uma ficha por modelo, gerada a partir de `dim_modelo` (uso previsto, dados, métricas de CV, limites, aviso, estado de aprovação).
7. **Monitorização:** execuções do ETL, número de episódios pontuados por modelo e *drift* das features dos episódios novos face ao treino (posição em relação ao intervalo do treino).
8. **Como foi construído:** CRISP-DM em resumo (BU → DU → DP → Modeling → Evaluation), com os gráficos-chave refeitos em Plotly: qualidade dos dados, distribuições, silhueta por k, perfis/centroides, comparação de métodos, matrizes de confusão, LOS previsto vs. real e critérios de sucesso. As restantes figuras PNG de `05_evaluation/figuras/` aparecem em galeria.
9. **Arquitetura e DW:** diagrama do sistema, esquema em estrela e uma consola SQL só de leitura com consultas de exemplo.

## 8. Modelos e avisos

| Modelo (`.joblib`) | Papel na app | Grão das features | Aviso mostrado |
|---|---|---|---|
| `clu_kmeans_k2` | Perfil fisiológico (ON1) | Episódio completo | "Perfil descritivo; não é escala de risco" |
| `cls_C_knn5`, `cls_D_rf` (+ `cls_D_arvore` para a regra) | Grupo de patologia compatível (ON3) | Episódio completo | "Associação retrospetiva; erra em ~1/3 dos episódios" |
| `cls_A_knn5` | 6 patologias (resposta ao enunciado) | Episódio completo | "Desempenho fraco (BAC 0,21); só reconhece bem DMH" |
| `reg_los_rf` | LOS às 24h (ODM2 principal) | Primeiras 24h | "Não supera a mediana (MAE 6,3 vs 6,35 dias)" |
| `reg_hurdle_parte1_logreg` | Probabilidade de dessaturação futura (experimental) | Primeiras 24h | "Experimental; hipótese a validar" |
| `reg_ridge_log1p` | Só no model card, sem previsão em destaque | Primeiras 24h | "Não aprovado para deployment" |

**Episódios pontuados (decisão do Claude):** cada modelo pontua só os episódios que cumprem os critérios de elegibilidade do respetivo dataset. Os do episódio completo seguem `dataset_final.csv` (47); os das primeiras 24h seguem `dataset_los_24h.csv` (40). Os modelos de classificação pontuam também os 8 episódios sem patologia registada (EP007, EP012, EP021, EP028, EP031, EP035, EP044, EP047): têm previsão, mas não têm valor real para comparar. Os episódios sem previsão aparecem na ficha com o motivo: critério de elegibilidade não cumprido. O ETL reproduz exatamente as regras de exclusão da Data Preparation.

**Notas de implementação (decisão do Claude):**
- Nos `.json`, `features`, `centroides` e `regras` vêm em alguns casos como listas ou dicionários convertidos em texto. O carregador da `dim_modelo` tem de os interpretar.
- `cls_D_rf` e `cls_D_arvore` são estimadores sem pipeline e sem `feature_names_in_`. A ordem das colunas é a da lista `features` do `.json` e tem de ser coberta pelos testes de paridade.
- Acrescentar também `pandas` ao `requirements.txt`.

## 9. Testes e qualidade

- **Paridade de features:** as features calculadas pelo ETL para os 47 episódios de `dataset_final.csv` e para os de `dataset_los_24h.csv` coincidem (tolerância 1e-3) com as da Data Preparation.
- **Paridade de previsões (decisão do Claude):** não há previsões de referência guardadas para a maioria dos modelos (`predicoes_teste.csv` só tem OLS/Ridge). O teste pontua com os `.joblib` as features de `dataset_final.csv`/`dataset_los_24h.csv` e as features do ETL, e exige previsões iguais. Os artefactos da Fase 4 não são alterados.
- **Esquema:** chaves estrangeiras sem órfãos; contagens sobre os dados de base, sem o episódio de demonstração (9 857 registos brutos, 9 615 válidos, 696 registos de patologia).
- **OOF:** as métricas calculadas sobre as previsões `oof` ficam próximas das dos `.json` (diferença pequena e documentada, por causa da repetição ×10 vs. uma só repetição).
- **Idempotência:** correr o ETL duas vezes não duplica dados. O ETL incremental com um episódio novo acrescenta exatamente esse episódio.
- **Smoke test da app** com `streamlit.testing.v1.AppTest`: cada página abre sem exceções.
- Comando: `.venv/bin/python -m pytest -q 06_deployment/tests`.

## 10. O que fica ao critério de quem constrói

- A escolha concreta dos gráficos do "Como foi construído" (os da lista do §7 são o mínimo).
- O estilo visual (tema Streamlit e cores) deve seguir a paleta `C` do EDA, quando possível.
- Os nomes das colunas e das chaves no DuckDB, desde que o grão de cada tabela seja o do §6.
- A divisão do código das páginas.
