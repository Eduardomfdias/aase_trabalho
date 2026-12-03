# Correções à Meta 3 (Modeling & Evaluation): lista consolidada

Entrega: semana de **14/12/2026**. Tudo foi verificado no `main`, commit `00cd0e2` (03/12/2026). Os números de linha são desse commit e mudam à medida que se editam os ficheiros, por isso convém fazer as correções **de baixo para cima** em cada ficheiro.

Quando não se indica o ficheiro, é o relatório final `05_evaluation/AASE_Modeling_Evaluation.md`. O relatório entregue é o `AASE_DU_DP.md`.

O Kaggle fica fora do âmbito (decisão do grupo).

> **Estado (03/12/2026, depois da verificação).** Todos os números foram recalculados e confirmam-se, exceto o dos episódios com mais de uma patologia (22, não 26). Os itens marcados [x] foram aplicados ao relatório (a numeração de linhas acima refere-se ao commit `00cd0e2` e já não corresponde: há uma secção nova, a §2.4.6, com a Tabela 18 e a Figura 11, e as tabelas ≥ 18 e as figuras ≥ 11 foram renumeradas). Resultados novos: limiar da formulação D = 0,47 (sensibilidade 81%, especificidade 51%); MAPE da duração 115% no RF vs 101% na baseline; importância por permutação em `05_evaluation/06_explicabilidade.ipynb`. Na carga, escolheu-se manter o MAE com justificação (segunda opção do ponto 3). Ficam por fazer os itens [ ].

> **Segunda ronda (03/12/2026).** Pipeline re-executado do zero (EDA → DP → 01, 02, 02b, 03, 04 → figuras): datasets idênticos byte a byte, métricas dos 9 modelos iguais (só muda a data nos `.json`), 33 testes passam. MLP nas Tabelas 13 e 15 (fica atrás do melhor modelo em todos os problemas). Multi-rótulo em `05_evaluation/07_comparacoes_adicionais.ipynb`, com nested CV: AUC 0,39 (DMH) e 0,38 (icterícia), sem sinal; o número de registos sozinho dá 0,73 na icterícia. SHAP no `06_explicabilidade.ipynb` (`shap_por_episodio.csv` para o dashboard). Anexo C novo no relatório. Errata E15 (capa "Outubro de 2026" no PDF entregue; E8–E14 também confirmados no PDF; o `.md` não tem tabelas partidas). `validacao_enunciado.md` marcado como validado. `Aulas/` retirado do índice do git e posto no `.gitignore` (continua no histórico: tornar o repo privado é decisão do grupo). Fora do âmbito, a pedido: conversão para Word/PDF.

---

## Prioridade alta

### 1. Efeito da duração da monitorização no clustering e na classificação

As 6 features do clustering e da classificação são calculadas sobre o episódio inteiro. Um episódio mais longo tem mais oportunidades de registar valores extremos. Valores verificados:

| Verificação | Resultado |
| --- | --- |
| Dias monitorizados (mediana): perfil com dessaturações (11) vs perfil estável (36) | 21 vs 5,5 |
| Registos por episódio (mediana): respiratória vs não respiratória | 220 vs 76,5 |
| AUC de `n_registos` sozinho (respiratória vs não respiratória) | 0,65 |
| AUC do RF da formulação D (`cls_D_rf.json`, CV) | 0,64 |
| AUC de `sat_o2_min` sozinha | 0,69 |
| Spearman entre `sat_o2_min` e `n_registos` / entre `puls_rate_mean` e `n_registos` | −0,47 / +0,61 |

Os AUC de uma só variável foram calculados nos 39 episódios sem validação cruzada e com o sentido escolhido depois de ver os dados, por isso estão ligeiramente favorecidos face ao AUC do RF, que é em CV.

- [x] **§2.4.5 Ressalvas (depois da linha 490):** acrescentar
  > **Preditores do agrupamento e da classificação dependentes da duração da monitorização:** as 6 features são calculadas sobre o episódio completo, e os episódios mais longos têm mais oportunidades de registar valores extremos (Spearman ρ = −0,47 entre `sat_o2_min` e `n_registos`; ρ = +0,61 entre `puls_rate_mean` e `n_registos`). O perfil com dessaturações tem uma mediana de 21 dias de monitorização, contra 5,5 no perfil estável. O número de registos sozinho separa a patologia respiratória da não respiratória com AUC 0,65, próximo do Random Forest da formulação D (0,64 em validação cruzada; os AUC de uma só variável são calculados na amostra completa e estão por isso ligeiramente favorecidos). A SpO₂ mínima sozinha tem AUC 0,69, pelo que o sinal não se reduz à duração, mas os perfis e a classificação refletem em parte o tempo de monitorização.
- [x] **§3.2.2 Tabela 24, linha 688 (Data Understanding):** trocar "Não se analisou a dependência entre a carga de dessaturação e a duração da monitorização" por "Não se analisou a dependência entre a duração da monitorização e as variáveis agregadas por episódio (carga de dessaturação, SpO₂ mínima, FC média), que afeta a regressão, o agrupamento e a classificação".
- [x] **§3.1.1 Tabela 19, linha 546 (ON1):** acrescentar ao veredicto: "Parte da diferença entre perfis acompanha a duração da monitorização (mediana de 21 vs 5,5 dias)."
- [x] **Anexo A, ponto 1 (linha 847):** acrescentar no fim: "Os recém-nascidos deste perfil estiveram também mais tempo monitorizados (mediana de 21 dias, contra 5,5), o que explica parte das diferenças."
- [x] **§2.4.1 Tabela 15 (formulação D):** acrescentar a linha `| — | Só n_registos (sem modelo) | — | 0,65 |` como segunda baseline.
- [x] (Opcional) **Tabela 26, linha 716 (M5):** subir a prioridade de "Baixa" para "Média", com a justificação: "os perfis e a classificação dependem em parte da duração (§2.4.5)".

Código para reproduzir (na raiz do repo; versão original com `pandas`, que não está no `requirements.txt` — a verificação de 03/12 foi feita só com `csv`/`numpy`/`scikit-learn`):

```python
import pandas as pd
from sklearn.metrics import roc_auc_score

df = pd.read_csv("03_data_preparation/dataset_final.csv")
d = df[df["pat_predominante"].notna()].copy()
resp = d["pat_predominante"].isin(["Doença das Membranas Hialinas", "Displasia Broncopulmonar"])
print(d.loc[resp, "n_registos"].median(), d.loc[~resp, "n_registos"].median())
print(roc_auc_score(resp, d["n_registos"]), roc_auc_score(resp, -d["sat_o2_min"]))
print(df[["sat_o2_min", "puls_rate_mean", "n_registos"]].corr(method="spearman").round(2))
```

### 2. Explicabilidade (aula teórica da semana de 07/12)

Hoje só há importâncias por impureza do RF (`feature_importances_`), que ficam enviesadas com features correlacionadas (`sat_o2_min` e `sat_o2_std`: r = −0,88), e as regras da árvore. O `cls_C_knn5`, que está aprovado para o BI, não tem nenhuma explicação.

- [x] Novo notebook `05_evaluation/06_explicabilidade.ipynb` com a **permutation importance out-of-fold** para `cls_C_knn5`, `cls_D_rf` e `reg_los_rf`. Exemplo para a formulação D:

```python
from sklearn.inspection import permutation_importance
from sklearn.model_selection import StratifiedKFold
import numpy as np

imps = []
for tr, te in StratifiedKFold(5, shuffle=True, random_state=0).split(X, y):
    m = modelo.fit(X[tr], y[tr])
    r = permutation_importance(m, X[te], y[te], scoring="roc_auc", n_repeats=30, random_state=0)
    imps.append(r.importances_mean)
imp = np.mean(imps, axis=0)  # importância média nos folds de teste
```

- [x] (Se houver tempo) **SHAP** para ter explicações locais por episódio, que é o que o dashboard do Projeto 2 vai precisar. Acrescentar `shap` ao `requirements.txt`.
- [x] **Nova secção §2.4.6 Explicabilidade dos Modelos**, com uma figura e uma tabela das importâncias por permutação. Comparar com a importância por impureza e explicar a diferença pela correlação entre features.
- [x] **Tabela 22 (§3.1.5):** na linha do `cls_C_knn5`, acrescentar "importância por permutação (§2.4.6)" ao uso aprovado.

### 3. Erro crítico, limiar e métricas (axioma 2 da *Taxonomia da Confiança*)

Os slides dizem que "o negócio define o erro crítico" e dão o diagnóstico médico como exemplo: aí o pior erro é o falso negativo, por isso a métrica é o recall. O relatório nunca define o erro crítico; a ressalva "sem limiar de decisão nem custos" e o M4 continuam abertos.

- [x] **§2.2.1 (plano de teste):** acrescentar
  > **Erro crítico.** Na formulação D, o erro mais grave é não identificar um episódio respiratório (falso negativo), porque levaria a menor vigilância da oxigenação. Por isso, além do Kappa, reporta-se a **sensibilidade da classe respiratória**, e o limiar de decisão é escolhido sobre as probabilidades out-of-fold de forma a garantir uma sensibilidade mínima de 80%.
- [x] Calcular o limiar com as probabilidades out-of-fold do `cls_D_rf` e reportar a sensibilidade e a especificidade nesse limiar (novas linhas na Tabela 15 ou um parágrafo na §2.4.1).
- [x] **§2.4.5, linha "Sem limiar de decisão nem custos":** atualizar com o limiar escolhido.
- [x] **Tabela 26, M4:** marcar como feita.
- [x] **Carga de dessaturação:** a §2.4.5 diz que o erro perigoso é subestimar o EP026. Pela árvore de decisão das métricas (slide 14), isso pede o **RMSE** como métrica principal. Escolher uma de duas opções:
  - [ ] ~~passar o RMSE a métrica principal~~ (não escolhida) da carga e reportá-lo nas Tabelas 6 e 14; ou
  - [x] acrescentar na §2.2.1: "Mantém-se o MAE como métrica principal porque o RMSE (≈ 14) é dominado por um único episódio (EP026, 62% da carga) e não permitiria comparar modelos no resto da amostra; o RMSE é reportado como complementar."
- [x] **Duração do internamento:** acrescentar o **MAPE** à Tabela 13. Está bem definido porque `los_dias` é sempre maior que zero, e os slides recomendam-no para comunicar com o negócio. Na carga, dizer numa frase que não se usa por causa dos 70% de zeros.

### 4. Tabela 7 (§2.3.1) desatualizada

- [x] **Linha 261:** trocar por
  > **Regressões (só primeiras 24 horas):** foram comparados dois conjuntos, o clínico de 5 features (`sat_o2_mean`, `sat_o2_min`, `sat_o2_std`, `carga_desat_janela`, `puls_rate_mean`) e o completo de 16 (Tabelas 13 e 14). Os modelos guardados para a duração (`reg_los_rf`) e para a carga (`reg_ridge_log1p`) usam as 16; a regressão logística do modelo em duas partes usa as 5.
- [x] **Linha 254 (kNN, formulações A e C):** trocar a justificação por
  > Suaviza o ruído. Na formulação C a classe mais pequena tem 7 episódios; na A há classes com 1 ou 2 episódios, que o kNN com k = 5 não consegue prever, o que contribui para a A não ser aprovada.

### 5. Critério de negócio da duração do internamento

- [x] **§1.2, linha 123:** acrescentar "**CS-N2b**, estimativa quantitativa da duração do internamento a partir das primeiras 24 horas (por exemplo, para planear camas)".
- [x] **§3.1.1 Tabela 19, linha 547:** pôr a etiqueta "**CS-N2b:**" antes de "Estimativa quantitativa da *length of stay* às 24 horas".
- [x] **§2.5 Tabela 18:** acrescentar a linha
  | BU, §2.1.4 (critérios de sucesso de negócio) | CS-N2 só para a carga de dessaturação | Acrescenta-se o CS-N2b: estimativa quantitativa da duração do internamento às 24 horas | O BU não definiu um critério de negócio para este alvo |

### 6. Anexo A sem a duração do internamento

- [x] **Linha 832:** trocar "Fizemos três perguntas…" por "Fizemos quatro perguntas: há grupos de recém-nascidos com perfis diferentes? As primeiras 24 horas permitem prever quanto tempo um recém-nascido vai ficar internado? E quanto vai dessaturar depois? O perfil de sinais vitais é compatível com a patologia registada?"
- [x] Inserir um **novo ponto 2** e renumerar os seguintes:
  > **2. Não é possível prever a duração do internamento com as primeiras 24 horas.** Nenhum modelo foi melhor do que assumir a duração típica (cerca de 7 dias). A duração depende de fatores que não estão nos dados, como a idade gestacional, o peso ao nascer ou o suporte respiratório. A duração foi medida pelo tempo de monitorização, porque os dados não têm datas de admissão e alta.

### 7. Errata (§3.2.6, Tabela 27) incompleta

Acrescentar estas linhas a seguir à E7 (linha 747). As linhas indicadas são do `AASE_DU_DP.md`.

- [x] | E8 | §3.4.3 (linha 597) | "Formato DD/MM/YYYY (maioritário)" | O formato maioritário é AAAA-MM-DD (9 842 registos); o DD/MM/AAAA aparece em apenas 15 dos 9 857 |
- [x] | E9 | §2.3.2, CS-DM2 conservador, justificação (linha 314) | "R² > 0,15. Exige uma redução mínima…" | "Exige uma redução mínima…" (o "R² > 0,15." está repetido) |
- [x] | E10 | §3.4.5 e §4.2.1 (linhas 626 e 692) | "Consolidação pela mediana" dos 60 timestamps duplicados | Os 60 pares são cópias exatas (os três sinais iguais), por isso a mediana equivale a manter um dos registos |
- [x] | E11 | §1.1, Fase 6 (linha 123) e Tabela 7 (linha 353) | Deployment = "relatório em linguagem clínica acessível, apresentação final" e "Produzir relatório final" | No enunciado, o Deployment é o Projeto 2: um sistema de BI com base de dados/DW, ETL, componente analítica com os modelos do Projeto 1 e dashboards de KPI, com demonstração entre 11 e 16/01/2027 (no calendário da UC: *Deployment & MLOps*) |
- [x] | E12 | ODM1 (linha 280) e Terminologia, "Perfil de risco" (linha 259) | "Identificar perfis clínicos de risco"; perfil que permite "antecipar a probabilidade de eventos adversos" | "Identificar perfis fisiológicos"; a associação dos perfis a risco não é estabelecida pelo agrupamento e requer validação com outcomes (ON1, CS-N1). A definição da linha 259 contradiz também a do Glossário (linha 74) |
- [x] | E13 | §2.2.1 (linha 200) e §3.1.1 (linha 389) | "As Diretrizes do projeto preveem três ficheiros (…) não foi disponibilizado pelo serviço" | "Foram disponibilizados dois ficheiros: sinais vitais por hora e patologias por dia" (não se encontrou no repositório, no enunciado nem nas aulas nenhuma fonte para o terceiro ficheiro) |
- [x] | E14 | §2.2.1 (linha 210) e §2.2.5 (linha 265) | "Computador pessoal"; esforço de "40 a 60 horas" | Completa a E1: "computadores pessoais dos quatro elementos"; rever o esforço para quatro pessoas |

Verificar também no **PDF entregue**, e só acrescentar se lá estiverem: a capa com "Outubro de 2026" (linha 8; o relatório inclui DU e DP, entregues em novembro) e as tabelas partidas que existem no `.md`.

---

## Prioridade média

### 8. `cls_D_rf` aprovado com p = 0,12

O teste de permutação dá p = 0,12 (não se distingue do acaso), o Kappa em nested CV desce para 0,15 e o `n_registos` sozinho tem um AUC equivalente (ponto 1). Proposta: passar a 🟡 Candidato.

- [x] **Tabela 22, linha 611:** "✅ Aprovado" → "🟡 Candidato"; justificação: "AUC 0,64, equivalente ao do número de registos sozinho (0,65); permutação p = 0,12".
- [x] Atualizar a Figura 15 (`figuras/fig14_modelos_aprovados.png`, no `05_figuras_evaluation.ipynb`).
- [x] Atualizar o número de modelos aprovados no Resumo, no Abstract, na §3.3.2 (Tabela 29), na §3.4 e na §4 Conclusão ("três modelos" → "dois modelos aprovados e três candidatos").

### 9. Intervalo de k (Tabela 17, linha 479)

- [x] Trocar "Cobrir as alternativas das aulas e o intervalo de k do BU" por "Cobrir as alternativas das aulas; o BU previa 2 ≤ k ≤ 6, alargado a 2–10 como na demo de clustering das aulas; o k escolhido (2) está dentro do intervalo original".

### 10. Vocabulário das aulas (*Guia de Feature Engineering*)

- [x] **§2.3.1, a seguir à linha 261:** acrescentar "A seleção combina um filtro por conhecimento do domínio com um método *filter* (exclusão de pares com |r| > 0,8); o Ridge e o Random Forest fazem ainda seleção *embedded* (regularização e importância das variáveis)."

### 11. Fechar o `validacao_enunciado.md`

- [x] Mudar o estado "⏳ por validar pelo grupo" para validado, depois de os quatro confirmarem as decisões de 03/12: a duração como regressão principal, a formulação A, o Stratified 5-Fold × 10 e o Kaggle fora do âmbito.

---

## Prioridade baixa

- [x] **`04_modeling/relatorio_04.md`, linha 81:** "Leave-One-Out (n = 40)" → "Stratified 5-Fold × 10 (estratificado por carga > 0 na carga e por tercis na duração); LOO só como verificação".
- [x] **Documentos repetidos** (`relatorio_04.md`, `analise_critica_e_notas_modelacao.md`, `avaliacao_resultados.md`, `relatorio_ate_agora.md`, `apresentacao_professor_04_05*.md`): pôr no topo de cada um "Documento de trabalho; a referência é `05_evaluation/AASE_Modeling_Evaluation.md`", ou movê-los para `arquivo/`.
- [x] **§2.4.2, linha 440:** nota sobre o teste de permutação: "O MAE real no teste de permutação (6,24) difere do da Tabela 13 (6,30) por usar outras divisões; a conclusão não muda."
- [x] **`README.md`:** atualizar a tabela de resultados (ainda tem a carga e uma accuracy de 61,54%), os "17 testes" (são 33), os ficheiros que não existem (`relatorio_data_understanding.md`, `relatorio_auditoria.md`) e acrescentar o `02b`, o `04_sintese` e a pasta `05_evaluation/`.
- [x] **`requirements.txt`:** acrescentar `pandas`, se algum notebook ou o código do ponto 1 o usar, e `shap`, se fizerem o ponto 2. → não é necessário: nenhum notebook usa `pandas` e o SHAP não foi feito.
- [x] **Repositório público:** tirar `Aulas/` (PDFs e demos do professor) ou tornar o repo privado.
- [x] **`03_classificacao_patologia.ipynb`:** demora mais de 13 minutos. Pôr uma flag para reduzir as permutações quando só se quer reproduzir. → feito: flag `MODO_RAPIDO` na célula de configuração (30 permutações e 1 repetição da nested CV, ≈ 2,5 min; não grava nada em `modelos/`). Por omissão está `False`, que reproduz os resultados do relatório.
- [x] (Opcional) **MLP** como comparação numa linha das Tabelas 13 e 15, porque o professor o usa nas duas demos; manter a exclusão justificada na §2.1.3.
- [x] (Opcional, ranking) **Classificação multi-rótulo:** 22 dos 39 episódios têm mais de uma patologia (com a normalização `norm_pat` do pipeline; o valor 26 estava errado), e a icterícia aparece em cerca de 21 episódios mas só é predominante em 7. Um modelo binário por patologia ("tem icterícia?") responde diretamente a *"predict pathology"*. Ainda não foi testado; se o testarem, fixem as features antes e usem nested CV.

---

## Antes de entregar

- [x] Re-executar do zero todos os notebooks e os testes (`pytest -v tests/test_pipeline.py`, 33 têm de passar) e confirmar que os números do relatório não mudam.
- [x] Rever a numeração das tabelas e figuras depois das alterações (há tabelas e uma secção novas).
- [x] Atualizar o Resumo, o Abstract, a §3.4 e a §4 com as mudanças dos pontos 1, 2, 3 e 8.
- [ ] Converter para Word ou PDF e rever a formatação das tabelas.