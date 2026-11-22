# Fase 5 — Tarefa 5.3: Determinar próximos passos (CRISP-DM)

**Projeto:** AASE 2026/27 · **Data:** 2026-11-22

> **Outputs CRISP-DM:** *List of possible actions* (com prós e contras) · *Decision* (com justificação).

---

## 1. Lista de ações possíveis

| # | Ação | Prós | Contras |
|---|---|---|---|
| **A** | **Avançar para o deployment (Projeto 2)** com os modelos aprovados (clustering + classificadores agrupados) na componente analítica do BI | Cumpre o enunciado (pelo menos um modelo no BI); perfis e leitura respiratória são interpretáveis num dashboard | Desempenho modesto; exige avisos claros de uso exploratório |
| **B** | Nova iteração de modelação (features temporais intra-episódio, tendências, variabilidade horária) | Pode melhorar o ON2/ON3 | Pouco tempo até 14/12; mais otimismo de seleção com n = 39/40 |
| **C** | Reformular o ON2 como triagem binária ("vai voltar a dessaturar após 24h?") | Há sinal (AUC 0,64–0,75); clinicamente mais útil para priorizar a vigilância | Altera um objetivo já entregue no BU; a regra da SpO₂ mínima foi encontrada depois de ver os dados |
| **D** | Novo projeto de DM com mais episódios e outcomes clínicos | Resolve a limitação estrutural (n, ausência de outcomes) | Fora do âmbito e do calendário |
| **E** | Submissão Kaggle com um modelo de *length of stay* e uma classificação a 6 patologias (D1) | 30% da nota depende do ranking | Esforço extra; objetivos diferentes dos do BU; a classificação a 6 classes já se mostrou inviável |

---

## 2. Potencial de deployment de cada resultado (ação 3.1)

| Resultado | Vai para o BI do Projeto 2? | Com que aviso |
|---|---|---|
| Perfil fisiológico (`clu_kmeans_k2`) | **Sim** | "Perfil descritivo; não é escala de risco" |
| Grupo de patologia compatível (`cls_C_knn5` / `cls_D_rf`) | **Sim**, como leitura de apoio | "Associação retrospetiva; erra em ~1/3 dos episódios" |
| Regra da raiz da árvore (SpO₂ mín. ≤ 94%) | Sim, como explicação | "Não é protocolo clínico" |
| Risco de dessaturação futura (hurdle parte 1 / SpO₂ mínima 24h) | Opcional, marcado como **experimental** | "Hipótese a validar prospetivamente" |
| Regressão da magnitude (`reg_ridge_log1p`) | **Não** | — |

---

## 3. Recursos restantes (ação 3.2)

| Recurso | Situação a 22/11 |
|---|---|
| Tempo até à entrega P1 | ≈ 3 semanas (semana de 14/12) |
| Tempo até ao Projeto 2 | 17/01/2027 |
| Elementos do grupo | **A confirmar pelo grupo** |
| Dados adicionais / clínico validador | Não disponíveis |

---

## 4. Decisão (ação 3.3)

**Decisão proposta: A + C (como recomendação) + E condicionada à D1.**

1. **A — Avançar para o Projeto 2** com os modelos aprovados em [`avaliacao_resultados.md`](avaliacao_resultados.md) §2. Os modelos cumprem o mínimo de negócio em ON1 e, parcialmente, em ON3, e o enunciado exige pelo menos um modelo no BI.
2. **C — Recomendar** a reformulação do ON2 como triagem binária, sem reescrever o BU entregue: fica como novo objetivo de negócio (`avaliacao_resultados.md` §4) e, se houver tempo, como indicador experimental no BI.
3. **E — Kaggle:** decisão do grupo (D1). Se avançar, tratar como exercício separado, com as mesmas regras de validação (LOO / Stratified K-Fold, sem holdout único), e documentar o resultado no ranking.
4. **B e D não avançam agora:** a B aumenta o otimismo de seleção sem resolver o n; a D fica como recomendação para futuros projetos.

**Justificação:** os resultados não justificam outra iteração completa (o limite é o n, não a técnica), e os modelos aprovados já têm uso possível com avisos. A reformulação do ON2 aproveita o único sinal encontrado na regressão.

---

## 5. Ajuste ao plano do projeto (ação 3.4)

O BU planeava a Fase 6 (Deployment) para 07/12–19/12/2026, mas o deployment corresponde ao **Projeto 2 (BI System)**, com entrega a 17/01/2027.

| Período | Trabalho |
|---|---|
| 23/11 – 05/12 | Fechar a Fase 5 (este documento, figuras, D1) |
| 06/12 – 12/12 | Integrar §5 Modeling e §6 Evaluation no relatório final; revisão final |
| semana 14/12 | **Entrega P1 — Modeling & Evaluation** |
| 15/12 – 17/01 | Projeto 2: deployment dos modelos aprovados no BI, monitorização e relatório final |
