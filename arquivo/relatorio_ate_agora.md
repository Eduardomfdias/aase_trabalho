> **Documento de trabalho.** A referência é `05_evaluation/AASE_Modeling_Evaluation.md`.

Universidade do Minho

Escola de Engenharia

# AASE — Análise de Sinais e Episódios Clínicos

## Business Understanding

## Data Understanding

## Data Preparation

Eduardo Dias – pg61456

Gonçalo Pinto – pg65643

Lucas Costa – pg65650

Rui Carneiro-pg63791

2026/27 - Outubro de 2026

AASE-Análise de Sinais e Episódios Clínicos

## Resumo

O presente relatório documenta o desenvolvimento do projeto AASE – Análise de Sinais e Episódios Clínicos, no âmbito da unidade curricular de Aprendizagem Automática em Sistemas Empresariais, seguindo a metodologia CRISP-DM. O projeto incide sobre registos clínicos de neonatologia, integrando sinais vitais e diagnósticos registados ao longo do acompanhamento dos bebés, com o objetivo de extrair conhecimento relevante para a prática assistencial.

O trabalho contempla três objetivos analíticos: identificar perfis fisiológicos através de agrupamento não supervisionado; estimar a carga de dessaturação futura, definida como a soma dos défices de SpO₂ abaixo de 90%; e caracterizar a patologia predominante de cada bebé através de classificação. São também descritas as fontes de dados disponíveis, as principais etapas de preparação e análise, bem como as limitações identificadas, nomeadamente a reduzida dimensão da amostra, o desequilíbrio entre classes e a variabilidade da cobertura temporal dos registos. Por fim, o relatório apresenta o enquadramento metodológico e as decisões necessárias à continuação do projeto nas fases seguintes do CRISP-DM.

## Palavras-chave

CRISP-DM, prospeção de dados, neonatologia, sinais vitais, agrupamento, regressão, classificação, aprendizagem automática

## Abstract

This report documents the development of the AASE project – Analysis of Clinical Signs and Episodes, within the scope of the curricular unit of Machine Learning in Business Systems, following the CRISP- DM methodology. The project focuses on neonatology clinical records, integrating vital signs and diagnoses recorded during the follow-up of babies, with the aim of extracting relevant knowledge for care practice. The work contemplates three analytical objectives: to identify physiological profiles through unsupervised grouping; to estimate the future desaturation load, defined as the sum of SpO₂ deficits below 90% and to characterize the predominant pathology of each baby through classification. The available data sources, the main stages of preparation and analysis, as well as the limitations identified, namely the small sample size, the imbalance between classes and the variability of the temporal coverage of the records, are also described. Finally, the report presents the methodological framework and the decisions necessary for the continuation of the project in the following phases of CRISP-DM.

## Keywords

CRISP-DM, data mining, neonatology, vital signs, clustering, regression, classification, machine learning

## Abreviaturas, siglas e acrónimos

**Tabela 1 - Abreviaturas, siglas e acrónimos**

|Abreviatura / Sigla|Designação|
|---|---|
|AASE|Análise de Sinais e Episódios Clínicos|
|CSV|Comma-Separated Values-formato de ficheiro de dados tabulares separados por delimitadores|
|CRISP-DM|Cross-Industry Standard Process for Data Mining-metodologia de referência para projetos de prospeção de dados|
|DM|Data Mining-prospeção de dados|
|FC|Frequência cardíaca|
|IP|Índice de perfusão|
|MAE|Mean Absolute Error-erro absoluto médio|
|ODM|Objetivo de Mineração de Dados|
|ON|Objetivo de Negócio|
|R²|Coeficiente de determinação|
|SpO₂|Saturação periférica de oxigénio|
|F1-macro|Média não ponderada das pontuações F1 calculadas individualmente para cada classe|
|Jupyter|Ambiente interativo para execução de código, análise e apresentação de resultados|
|Python|Linguagem de programação utilizada no tratamento e na análise dos dados|

## Glossário

**Tabela 2 - Glossário**

|Termo|Definição|
|---|---|
|Artefacto de medição|Registo fisiológico potencialmente inválido devido a falha do sensor, movimento do doente, interferência ou outro problema de aquisição. A sua classificação exige validação, não devendo ser removido automaticamente apenas por apresentar um valor extremo.|
|Aprendizagem não supervisionada|Abordagem de análise em que o algoritmo procura estruturas ou grupos nos dados sem utilizar uma variável-alvo previamente definida.|
|Aprendizagem supervisionada|Abordagem de análise em que o modelo aprende relações entre variáveis preditoras e uma variável-alvo conhecida.|
|Classificação|Tarefa de aprendizagem supervisionada que atribui uma observação a uma categoria ou classe.|
|Carga de dessaturação|Indicador acumulado da magnitude dos défices de saturação periférica de oxigénio relativamente ao limiar operacional de 90%. É calculado pela soma das diferenças entre 90% e os valores de SpO₂ inferiores a 90%, considerando apenas os registos válidos. A unidade corresponde à soma de pontos percentuais de défice por registo. Não representa uma duração temporal nem permite determinar diretamente a duração ou a intensidade clínica de eventos contínuos de hipoxemia.|
|Carga de dessaturação futura|Soma dos défices de SpO₂ inferiores a 90% registados a partir das 24 horas após o início da monitorização válida do episódio. Constitui a variável-alvo do modelo de regressão.|
|CRISP-DM|Metodologia de desenvolvimento de projetos de prospeção de dados composta por seis fases: compreensão do negócio, compreensão dos dados, preparação dos dados, modelação, avaliação e implementação.|
|Dessaturação|Diminuição da saturação periférica de oxigénio. Neste projeto, o valor de SpO₂ inferior a 90% é considerado um limiar operacional para identificar registos de baixa saturação, sujeito a confirmação face às orientações clínicas aplicáveis.|
|Episódio de internamento|Período de hospitalização de um recém-nascido, compreendido entre a admissão e a alta.|

||AASE-Análise de Sinais e Episódios Clínicos||
|---|---|---|
|Fuga de informação (data leakage)||Utilização, durante a preparação ou avaliação de um modelo, de informação que não estaria legitimamente disponível no momento em que a previsão deveria ser realizada, podendo produzir resultados excessivamente otimistas.|
|Frequência cardíaca (FC)|natal, do estado clínico e do contexto da medição.|Número de batimentos cardíacos por minuto. A interpretação clínica dos valores depende, entre outros fatores, da idade gestacional, da idade pós-|
|Índice de perfusão (IP)|contexto clínico.|Indicador obtido por oximetria de pulso que reflete a intensidade relativa do sinal pulsátil periférico. A sua interpretação depende do equipamento e do|
|Internamento neonatal|unidade neonatal.|Período de cuidados hospitalares prestados a um recém-nascido numa|
|MAE (Mean Absolute Error)||Métrica de avaliação da regressão que corresponde à média dos valores absolutos das diferenças entre os valores observados e os valores previstos. Valores mais baixos indicam menor erro médio de previsão.|
|Modelo de referência (baseline)|modelo mais complexo acrescenta valor preditivo.|Modelo simples utilizado como termo de comparação para avaliar se um|
|Patologia predominante|várias patologias registadas ao longo do internamento.|Diagnóstico definido como principal para um episódio segundo uma regra clínica ou documental explícita. Não deve ser confundido com a existência de|
|Perfil fisiológico||Conjunto de características derivadas dos sinais vitais de um episódio ou de um período temporal definido, utilizado para descrever padrões fisiológicos.|
|Perfil de risco|só, causalidade nem substitui a avaliação clínica.|Conjunto de características que poderá estar associado a diferentes níveis de risco clínico. A associação identificada por um modelo não demonstra, por si|
|Preditor|variável-alvo.|Variável utilizada como entrada de um modelo para estimar ou prever uma|
|Regressão|distribuição dessa variável.|Tarefa de aprendizagem supervisionada utilizada para estimar uma variável- alvo quantitativa. A adequação do método depende da natureza e da|

||AASE-Análise de Sinais e Episódios Clínicos|||
|---|---|---|---|
|Saturação periférica de oxigénio (SpO₂)||Estimativa não invasiva da percentagem de hemoglobina arterial saturada com oxigénio, obtida habitualmente através de um oxímetro de pulso.||
|Validação cruzada|em observações não utilizadas no respetivo treino.|Procedimento de avaliação em que os dados são divididos repetidamente em conjuntos de treino e de teste, permitindo estimar o desempenho do modelo||
|Variável-alvo||Variável que o modelo supervisionado procura estimar ou prever.||
|Variável categórica|Variável cujos valores diagnósticos clínicos.|representam categorias ou classes,|como os|
|Variável quantitativa||Variável que representa uma quantidade numérica, podendo ser discreta, como uma contagem, ou contínua, como uma medida numa escala contínua.||

## Índice

***Resumo..................................................................................................................................................... 2***

***Palavras-chave...................................................................................................................................... 2***

***Abstract.................................................................................................................................................... 3***

***Keywords................................................................................................................................................. 3***

***Abreviaturas,	siglas	e	acrónimos.................................................................................................... 4***

***Glossário.................................................................................................................................................. 5***

***Índice	de	Tabelas................................................................................................................................11***

***Índice	de	Figuras.................................................................................................................................12***

***1.	Introdução........................................................................................................................................13* 1.1	CRISP-DM............................................................................................................................................. 13 1.2	Estrutura.............................................................................................................................................. 15**
***2.	Business	Understanding..............................................................................................................17***
**2.1	Determinar	Objetivos	de	Negócio............................................................................................... 17**
2.1.1	Apresentação	da	Organização.....................................................................................................................................17
2.1.2	Informação	do	Negócio	(Background)....................................................................................................................17
2.1.3	Objetivos	de	Negócio......................................................................................................................................................18
2.1.4	Critérios	de	Sucesso	de	Negócio................................................................................................................................19
**2.2	Avaliar	a	Situação............................................................................................................................. 19**
2.2.1	Inventário	dos	Recursos	Disponíveis......................................................................................................................19
2.2.2	Requisitos,	Pressupostos	e	Restrições....................................................................................................................20
2.2.3	Riscos	e	Contingências...................................................................................................................................................21
2.2.4	Terminologia......................................................................................................................................................................22
2.2.5	Custos	e	Benefícios..........................................................................................................................................................23
**2.3	Determinar	Objetivos	de	Mineração	de	Dados....................................................................... 23**
2.3.1	Objetivos	de	Mineração	de	Dados.............................................................................................................................24
2.3.2	Critérios	de	Sucesso	de	Mineração	de	Dados.......................................................................................................25
**2.4	Produzir	Plano	do	Projeto............................................................................................................. 26**

2.4.1	Plano	do	Projeto................................................................................................................................................................26
2.4.2	Avaliação	Inicial	das	Ferramentas	e	Técnicas......................................................................................................28
***3.	Data	Understanding......................................................................................................................30***
**3.1	Recolher	Dados	Iniciais.................................................................................................................. 30**
3.1.1	Identificação	das	Fontes	de	Dados............................................................................................................................30
3.1.2	Processo	de	Recolha	e	Carregamento	dos	Dados...............................................................................................30
3.1.3	Caracterização	Inicial	dos	Conjuntos	de	Dados...................................................................................................31
**3.2	Descrever	os	Dados.......................................................................................................................... 31**
3.2.1	Estrutura	e	Granularidade	dos	Dados.....................................................................................................................31
3.2.2	Descrição	das	Variáveis.................................................................................................................................................31
3.2.3	Dimensão	e	Cobertura	dos	Dados.............................................................................................................................32
3.2.4	Estatísticas	Descritivas	Iniciais..................................................................................................................................32
**3.3	Explorar	os	Dados............................................................................................................................. 33**
3.3.1	Distribuição	dos	Sinais	Vitais......................................................................................................................................33
3.3.2	Evolução	Temporal	dos	Sinais	Vitais.......................................................................................................................33
3.3.3	Distribuição	e	Frequência	das	Patologias..............................................................................................................34
3.3.4	Relações	entre	Variáveis	Fisiológicas......................................................................................................................36
3.3.5	Principais	Observações	da	Análise	Exploratória................................................................................................37
**3.4	Verificar	a	Qualidade	dos	Dados.................................................................................................. 37**
3.4.1	Valores	em	Falta	e	Registos	Incompletos..............................................................................................................37
3.4.2	Valores	Fora	dos	Intervalos	de	Validade................................................................................................................37
3.4.3	Duplicados	e	Inconsistências......................................................................................................................................38
3.4.4	Consistência	entre	Fontes	de	Dados........................................................................................................................38
3.4.5	Síntese	dos	Problemas	de	Qualidade	Identificados...........................................................................................39
**3.5	Síntese	da	Fase	de	Data	Understanding.................................................................................... 39**
***4.	Data	Preparation...........................................................................................................................41***
**4.1	Selecionar	os	Dados......................................................................................................................... 41**
4.1.1	Critérios	de	Seleção	dos	Episódios...........................................................................................................................41
4.1.2	Seleção	das	Variáveis	Relevantes..............................................................................................................................41
4.1.3	Definição	das	Janelas	Temporais...............................................................................................................................41
4.1.4	Exclusão	de	Episódios	e	Justificação........................................................................................................................42
**4.2	Limpar	os	Dados................................................................................................................................ 42**

4.2.1	Tratamento	de	Registos	Duplicados........................................................................................................................42
4.2.2	Tratamento	de	Valores	Inválidos..............................................................................................................................42
4.2.3	Harmonização	da	Nomenclatura	das	Patologias................................................................................................43
4.2.4	Tratamento	de	Valores	em	Falta................................................................................................................................44
**4.3	Construir	Atributos.......................................................................................................................... 44**
4.3.1	Criação	de	Variáveis	Temporais................................................................................................................................44
4.3.2	Cálculo	de	Indicadores	Fisiológicos.........................................................................................................................44
4.3.3	Construção	de	Variáveis	Derivadas..........................................................................................................................45
4.3.4	Definição	da	Variável-Alvo...........................................................................................................................................46
**4.4	Integrar	os	Dados.............................................................................................................................. 48**
4.4.1	Integração	dos	Sinais	Vitais	e	das	Patologias.......................................................................................................48
4.4.2	Agregação	dos	Registos	por	Episódio......................................................................................................................48
4.4.3	Verificação	da	Correspondência	entre	Episódios...............................................................................................48
**4.5	Formatar	os	Dados........................................................................................................................... 48**
4.5.1	Normalização	dos	Tipos	de	Dados............................................................................................................................48
4.5.2	Organização	dos	Conjuntos	de	Dados	Finais........................................................................................................48
4.5.3	Preparação	dos	Dados	para	as	Fases	de	Modelação.........................................................................................49
**4.6	Validação	dos	Dados	Preparados................................................................................................ 50 4.7	Síntese	da	Fase	de	Data	Preparation.......................................................................................... 51**
***Conclusão...............................................................................................................................................52***

***6.	Próximos	Passos.............................................................................................................................53***

## Índice de Tabelas

Tabela 1 - Abreviaturas, siglas e acrónimos............................................................................................. 4

Tabela 2 - Glossário................................................................................................................................. 5

Tabela 3 - Critérios de sucesso de negócio............................................................................................ 19

Tabela 4 - Riscos identificados e planos de contingência...................................................................... 21

Tabela 5 - Glossário de termos clínicos utilizados no projeto............................................................... 22

Tabela 6 - Critérios de sucesso técnicos por modelo, com níveis conservador e ambicioso................. 25

Tabela 7 - Plano de projeto AASE-tarefas CRISP-DM........................................................................... 26

Tabela 8 - Ferramentas e respetiva aplicação....................................................................................... 28

Tabela 9 - Ficheiros de dados fornecidos.............................................................................................. 30

Tabela 10 - Caracterização inicial dos conjuntos de dados ................................................................... 31

Tabela 11 - Variáveis do ficheiro de sinais vitais.................................................................................... 31

Tabela 12 - Variáveis do ficheiro de patologias..................................................................................... 32

Tabela 13 - Distribuição mensal dos registos de sinais vitais................................................................ 32

Tabela 14 - Estatísticas descritivas dos sinais vitais............................................................................... 32

Tabela 15 - Distribuição de frequência das patologias.......................................................................... 34

Tabela 16 - Correlação de Pearson entre sinais vitais........................................................................... 36

Tabela 17 - Valores em falta nos sinais vitais........................................................................................ 37

Tabela 18 - Registos fora dos intervalos de validade............................................................................. 37

Tabela 19 - Consistência entre fontes de dados.................................................................................... 38

Tabela 20 - Síntese dos problemas de qualidade identificados............................................................. 39

Tabela 21 - Episódios excluídos do dataset de regressão 24h............................................................... 42

Tabela 22 - Registos excluídos por valores fora do intervalo fisiológico válido..................................... 42

Tabela 23 - Mapeamento de normalização das variantes de patologias.............................................. 43

Tabela 24 - Indicadores fisiológicos calculados por episódio................................................................ 44

Tabela 25 - Distribuição das classes de patologia predominante.......................................................... 46

Tabela 26 - Correspondência entre episódios de sinais vitais e de patologia....................................... 48

Tabela 27 - Ficheiros de dados produzidos na fase de Data Preparation.............................................. 48

Tabela 28 - Resultados da validação automática dos datasets preparados.......................................... 50

## Índice de Figuras

Figura 1 - Distribuições dos sinais vitais................................................................................................ 33

Figura 2 - Padrão circadiano: médias horárias de SpO₂, FC e perfusão................................................. 34

Figura 3 - Frequência das patologias (barras horizontais, ordenadas por frequência)......................... 35

Figura 4 - Heatmap de co-ocorrência de patologias (nº de episódios com cada par)........................... 36

Figura 5 - Limpeza dos dados: volume de registos válidos vs inválidos e breakdown por tipo de problema

............................................................................................................................................................... 43

Figura 6 - Distribuição do alvo de regressão (carga_dessaturacao_futura).......................................... 47

Figura 7 - Distribuição da duração da monitorização registada (variável descritiva), da carga de

dessaturação futura (alvo de regressão) e da patologia predominante (alvo de classificação)............ 47

Figura 8 - Cobertura de classes no split treino/teste (barras agrupadas).............................................. 51

## 1. Introdução

O presente documento descreve o desenvolvimento do projeto AASE – Análise de Sinais e Episódios Clínicos, no âmbito da unidade curricular de Aprendizagem Automática em Sistemas Empresariais, seguindo a metodologia CRISP-DM. O projeto incide sobre a análise de registos clínicos de neonatologia, integrando dados de sinais vitais e diagnósticos dos recém-nascidos, com o objetivo de extrair conhecimento que possa apoiar a prática assistencial. O relatório aborda as fases de *Business* *Understanding*, *Data Understanding* e *Data Preparation*, desde a definição dos objetivos de negócio e de mineração de dados até à exploração, avaliação da qualidade, limpeza e transformação dos dados para as etapas seguintes do projeto.

### 1.1 CRISP-DM

O CRISP-DM (Cross-Industry Standard Process for Data Mining) organiza qualquer projeto de prospeção de dados em seis fases iterativas. A sequência não é rígida, sendo frequente regressar a fases anteriores à medida que o conhecimento avança, mas a fase de Business Understanding é sempre o ponto de partida: é aqui que se define o que o projeto deve alcançar do ponto de vista do negócio, antes de qualquer contacto com os dados.

As seis fases e a forma como são aplicadas neste projeto são as seguintes:

### Fase 1: Business Understanding

Identificar os objetivos clínicos e organizacionais do serviço de neonatologia antes de qualquer contacto com os dados. O analista deve compreender o contexto assistencial, inventariar os recursos disponíveis, reconhecer os riscos e traduzir os objetivos clínicos em três problemas analíticos mensuráveis (agrupamento, regressão e classificação). O entregável desta fase, o plano do projeto, é o contrato entre o negócio e a equipa de análise para todas as fases seguintes.

### Fase 2: Data Understanding

Explorar os dados disponíveis sem os modificar. Carregam-se os ficheiros tal como foram fornecidos, descrevem-se os campos, tipos e intervalos de valores, analisam-se visualmente as distribuições e correlações, e avaliam-se problemas de qualidade: registos fora dos limiares clínicos, valores em falta e inconsistências de nomenclatura.

### Fase 3: Data Preparation

Transformar os dados brutos num dataset pronto para modelação. O pipeline habitual é:

- Selecionar variáveis e registos relevantes; limpar artefactos e valores inválidos;
- Construir atributos derivados por episódio (médias, desvios-padrão, carga de dessaturação);
- Integrar as duas tabelas num único dataset; e formatar conforme o que cada algoritmo exige.
Cada decisão deve ser documentada, pois afeta diretamente a qualidade dos modelos.

### Fase 4: Modeling

Selecionar os algoritmos mais adequados a cada problema e construir os modelos. Para cada modelo define-se previamente um plano de teste; dada a dimensão reduzida da amostra (58 episódios), a estratégia indicada é a validação cruzada leave-one-out. Os parâmetros são ajustados de forma iterativa e todas as configurações testadas são registadas para garantir a reprodutibilidade.

### Fase 5: Evaluation

Verificar se os modelos aprovados respondem de facto às perguntas clínicas originais. Distingue-se a avaliação técnica (métricas de desempenho) da avaliação de negócio (critérios de sucesso clínicos CS- N1 a CS-N4). Faz-se também uma revisão de processo, questionando se houve tarefas omitidas e se os dados foram tratados corretamente, e toma-se uma decisão explícita: avançar para Deployment, repetir uma fase anterior ou iniciar novo ciclo.

### Fase 6: Deployment

Comunicar os resultados de forma utilizável pelo serviço. No contexto académico do AASE, isto traduz- se num relatório em linguagem clínica acessível, numa apresentação final e num plano que descreve como o processo pode ser repetido com dados de épocas futuras. Documentam-se ainda as lições aprendidas para reutilização em projetos futuros.

### 1.2 Estrutura

O presente documento encontra-se organizado em seis capítulos, que acompanham o desenvolvimento do projeto segundo as fases da metodologia CRISP-DM abrangidas neste trabalho.

**Capítulo 1 – Introdução:** apresenta a metodologia CRISP-DM, descrevendo as suas seis fases e o respetivo enquadramento no projeto AASE. Inclui ainda a estrutura e organização do documento.

**Capítulo 2 – Business Understanding:** aborda o enquadramento do projeto e a definição dos seus objetivos. A Secção 2.1 apresenta a organização, o contexto do negócio, os objetivos e os critérios de sucesso. A Secção 2.2 avalia a situação do projeto, incluindo os recursos disponíveis, os requisitos, os pressupostos, as restrições, os riscos, a terminologia e a análise de custos e benefícios. A Secção 2.3 traduz os objetivos de negócio em objetivos de mineração de dados, definindo os problemas analíticos e os respetivos critérios de sucesso. Por fim, a Secção 2.4 apresenta o plano do projeto e a avaliação inicial das ferramentas e técnicas a utilizar.

**Capítulo 3 – Data Understanding:** descreve o processo de recolha, caracterização, exploração e avaliação da qualidade dos dados. A Secção 3.1 identifica as fontes de dados, o processo de recolha e carregamento e as características iniciais dos conjuntos de dados. A Secção 3.2 analisa a estrutura, a granularidade, as variáveis, a dimensão, a cobertura e as estatísticas descritivas. A Secção 3.3 explora a distribuição e a evolução temporal dos sinais vitais, a frequência das patologias e as relações entre variáveis fisiológicas, sintetizando as principais observações. A Secção 3.4 avalia a qualidade dos dados, identificando valores em falta, valores fora dos intervalos de validade, duplicados, inconsistências e problemas de correspondência entre fontes. A Secção 3.5 apresenta a síntese desta fase.

**Capítulo 4 – Data Preparation:** descreve os procedimentos aplicados para preparar os dados para as fases seguintes do projeto. A Secção 4.1 aborda a seleção dos dados, os critérios de seleção, as variáveis relevantes, as janelas temporais e a justificação das exclusões. A Secção 4.2 apresenta os procedimentos de limpeza, incluindo o tratamento de duplicados, valores inválidos, nomenclatura das patologias e valores em falta. A Secção 4.3 descreve a construção de atributos, a criação de variáveis temporais, o cálculo de indicadores fisiológicos, as variáveis derivadas e a definição da variável-alvo. A Secção 4.4 explica a integração dos sinais vitais e das patologias, a agregação dos registos e a verificação da correspondência entre episódios. A Secção 4.5 apresenta a formatação dos dados, a normalização

dos tipos de dados, a organização dos conjuntos finais e a sua preparação para a modelação. A Secção

4.6 valida os dados preparados e a Secção 4.7 sintetiza esta fase. **Capítulo 5 – Conclusão:** reúne os principais resultados do trabalho, as decisões tomadas ao longo das fases desenvolvidas e as limitações identificadas. **Capítulo 6 – Próximos Passos:** apresenta as atividades previstas para dar continuidade ao projeto, tendo em vista as fases seguintes da metodologia CRISP-DM, nomeadamente a modelação, a avaliação e a eventual disponibilização dos resultados.

## 2. Business Understanding

### 2.1 Determinar Objetivos de Negócio

### 2.1.1 Apresentação da Organização

A NeoData Clinics atua no sector da análise de dados clínicos neonatais com o objetivo de compreender de que forma os sinais vitais e os episódios clínicos evoluem ao longo do internamento. Num contexto em que a monitorização contínua de recém-nascidos gera volumes crescentes de dados, torna-se fundamental identificar padrões fisiológicos que possam estar associados a eventos críticos, tais como dessaturações de oxigénio ou alterações da frequência cardíaca.

Através de metodologias rigorosas de análise de dados, a NeoData Clinics transforma registos horários de sinais vitais, saturação de oxigénio, frequência cardíaca e perfusão, em conhecimento clínico com aplicação direta na prática assistencial, apoiando as equipas médicas na tomada de decisão e na melhoria da qualidade dos cuidados prestados em unidades de neonatologia.

### 2.1.2 Informação do Negócio (Background)

O internamento neonatal é um serviço de cuidados intensivos dedicado a recém-nascidos que, por prematuridade, malformação congénita ou complicações do parto, necessitam de vigilância clínica permanente. Estes doentes são incapazes de comunicar sintomatologia e a sua condição pode deteriorar-se em minutos. A monitorização contínua de parâmetros fisiológicos é, por isso, o pilar central da prática assistencial: os equipamentos de cabeceira registam, ao longo de todo o internamento, indicadores como a saturação de oxigénio, a frequência cardíaca e a qualidade da perfusão periférica.

Apesar deste acompanhamento intensivo, o serviço defronta-se com três dificuldades práticas que este projeto se propõe mitigar:

1. Sobrecarga de informação. O volume de registos gerado por cada internamento é elevado. A análise manual do historial fisiológico de cada doente é demorada e suscetível a erros humanos por fadiga.

2. Ausência de perfis de risco estruturados. O serviço não dispõe de um método sistemático para agrupar doentes com comportamentos fisiológicos semelhantes, o que limita a capacidade de antecipar complicações com base na experiência acumulada de episódios anteriores.
3. Diagnóstico tardio. Em certos casos, o padrão de alterações fisiológicas precede o diagnóstico formal. Se este padrão pudesse ser reconhecido automaticamente, seria possível agir mais cedo e reduzir o tempo até à intervenção clínica adequada. O projeto AASE aplica metodologias de prospeção de dados a registos clínicos de 58 episódios de internamento, com o objetivo de gerar conhecimento diretamente útil para a gestão clínica deste serviço.
### 2.1.3 Objetivos de Negócio

Os objetivos abaixo descrevem o valor esperado para o serviço de neonatologia. São enunciados em linguagem clínica e organizacional, sem referência a técnicas de análise de dados.

ON1. Identificar perfis fisiológicos distintos dos doentes internados.

O serviço necessita de identificar, de entre os doentes em internamento, grupos com perfis fisiológicos distintos (p.ex., diferentes combinações de saturação de oxigénio, frequência cardíaca e índice de perfusão). A identificação sistemática destes perfis permite demonstrar a viabilidade de uma futura afetação diferenciada de recursos de vigilância; a associação de cada perfil a maior risco clínico ou a maior probabilidade de eventos adversos não é estabelecida por este método e requer validação clínica externa, com acesso a outcomes reais.

ON2. Antecipar a severidade do percurso clínico.

Conhecer, numa fase inicial do internamento, quais os recém-nascidos que poderão acumular maior carga de dessaturação nas observações posteriores permite ao clínico identificar precocemente episódios que poderão apresentar maior compromisso da oxigenação. Esta informação poderá complementar a avaliação clínica e apoiar a definição de prioridades de vigilância e acompanhamento, sem substituir a decisão clínica.

### ON3. Apoiar o diagnóstico diferencial.

O reconhecimento de que determinados padrões fisiológicos globais, observados ao longo de todo o internamento, estão consistentemente associados a certas patologias pode constituir um argumento retrospetivo de apoio ao diagnóstico: a associação entre o perfil fisiológico global de um episódio e a sua patologia predominante ajuda a documentar e a rever esses padrões, podendo servir de referência na análise de casos semelhantes. Dado que os indicadores fisiológicos utilizados são calculados sobre o episódio completo, este objetivo não visa antecipar o diagnóstico numa fase precoce do internamento.

### 2.1.4 Critérios de Sucesso de Negócio

O projeto será considerado bem-sucedido, do ponto de vista do serviço, se os resultados produzidos satisfizerem os critérios da Tabela 3.

**Tabela 3 - Critérios de sucesso de negócio**

|ID|Critério|
|---|---|
|CS- N1|Os subgrupos de doentes identificados são clinicamente interpretáveis e distinguíveis em termos de perfil fisiológico. O clínico validador deve considerar viável a atribuição de um significado assistencial a cada grupo. A eventual associação destes perfis a maior risco clínico não é demonstrada pelo algoritmo de agrupamento e requer validação clínica externa, com acesso a outcomes (eventos adversos, mortalidade) não disponíveis neste projeto.|
|CS- N2|O modelo de estimação da carga de dessaturação futura demonstra capacidade para fornecer uma estimativa quantitativa da soma dos défices de SpO₂ observados após as primeiras 24h de monitorização.|
|CS- N3|O modelo de apoio ao diagnóstico demonstra potencial de discriminação entre patologias superior à atribuição por simples prevalência histórica.|
|CS- N4|Os resultados são apresentados em linguagem acessível a profissionais de saúde sem formação em análise de dados.|

### 2.2 Avaliar a Situação

### 2.2.1 Inventário dos Recursos Disponíveis

Dados clínicos

As Diretrizes do projeto preveem três ficheiros de dados: sinais vitais por hora, sinais vitais por dia e patologias por dia. O ficheiro de sinais vitais por dia (2_sinais_vitais_por_dia-1.csv) não foi disponibilizado pelo serviço, pelo que o projeto dispõe apenas de dois conjuntos de registos clínicos pseudonimizados, produzidos pelo sistema de monitorização do serviço de neonatologia:

- Registos de sinais vitais por hora, parâmetros fisiológicos (saturação de oxigénio, frequência cardíaca e índice de perfusão) medidos em contínuo e agregados por hora de internamento, para vários episódios ocorridos entre meses.
- Registo de patologias por dia, diagnóstico clínico atribuído a cada episódio, com granularidade diária, para o mesmo período.
Os episódios estão identificados apenas por códigos internos, garantindo a privacidade dos doentes.

### Equipa e infraestrutura

- Um analista de dados responsável pelo projeto, com acesso ao domínio clínico neonatal através da literatura especializada e das especificações fornecidas pelo serviço.
- Computador pessoal com ambiente de análise em Python 3, suficiente para o volume de dados em causa.
### 2.2.2 Requisitos, Pressupostos e Restrições

Requisitos

**R1.** Os resultados devem ser interpretáveis por profissionais de saúde sem formação em ciência de dados.

**R2.** Toda a análise deve ser documentada e reprodutível, para que o processo possa ser repetido com dados de épocas futuras.

**R3.** A confidencialidade dos dados dos doentes deve ser assegurada em todas as fases do projeto.

Pressupostos

**P1.** Os vários episódios são representativos da prática clínica do serviço no período coberto.

**P2.** A pseudonimização foi corretamente aplicada e não existe risco de reidentificação.

**P3.** Os registos fisiológicos fora dos intervalos normais serão avaliados contextualizadamente (ex: usando médias móveis) para distinguir artefactos de medição isolados de verdadeiros eventos clínicos de instabilidade, preservando estes últimos.

**P4.** A granularidade horária dos sinais vitais é suficiente para capturar padrões relevantes para a gestão clínica.

Restrições

**C1.** Não é possível enriquecer os dados com variáveis externas (dados laboratoriais, medicação, peso ao nascer).

**C2.** A dimensão reduzida de amostras pode limitar a generalização dos resultados.

**C3.** O projeto tem carácter académico e de investigação e não inclui implementação operacional dos modelos no serviço.

### 2.2.3 Riscos e Contingências

**Tabela 4 - Riscos identificados e planos de contingência**

|ID|Risco|Contingência|Prob.|
|---|---|---|---|
|R1|Desequilíbrio entre patologias, algumas muito raras, compromete a comparação entre grupos diagnósticos.|Agregar diagnósticos de baixa frequência; reportar as limitações desta simplificação.|Alta|
|R2|Amostra insuficiente para validar modelos preditivos com robustez estatística.|Usar validação cruzada maximizando o uso da amostra; interpretar os resultados com cautela.|Alta|
|R3|Episódios sem cobertura completa em ambas as fontes de dados, reduzindo o conjunto disponível para análises conjuntas.|Documentar a cobertura cruzada; realizar análises independentes quando necessário.|Média|

||AASE-Análise de Sinais e Episódios Clínicos|||||
|---|---|---|---|---|---|
|ID|Risco||Contingência||Prob.|
|R4|Inconsistências na nomenclatura diagnósticos nos registos originais, fragmentando artificialmente o número de patologias distintas.|de|Aplicar uma tabela de harmonização de nomes validada manualmente.||Média|
|R5|Artefactos de medição não detetados pelos filtros de validação, distorcendo os padrões fisiológicos.||Aplicar controlo de complementar; documentar metodologia.|qualidade a|Baixa|

### 2.2.4 Terminologia

**Tabela 5 - Glossário de termos clínicos utilizados no projeto**

|Termo|Definição|
|---|---|
|Episódio de internamento|Período de hospitalização de um recém-nascido, entre a admissão e a alta.|
|Saturação de oxigénio (SpO2)|Percentagem de hemoglobina saturada com oxigénio, medida por oximetria de pulso não invasiva. Valores normais em neonatologia: 91–100%.|
|Dessaturação|Registo de SpO₂ inferior ao limiar operacional de 90% utilizado neste projeto. A identificação de um registo abaixo deste limiar não permite, por si só, determinar a duração de um evento clínico contínuo nem confirmar hipoxemia sustentada.|
|Frequência cardíaca (FC)|Número de contrações cardíacas por minuto. Intervalo de referência neonatal: 100–180 bpm em repouso.|
|Índice de perfusão (IP)|Medida da qualidade da circulação periférica; valores muito baixos indicam má perfusão dos tecidos distais.|
|Carga de dessaturação|Indicador acumulado da magnitude dos défices de saturação periférica de oxigénio relativamente ao limiar operacional de 90%. É calculado pela soma das diferenças entre 90% e os valores de SpO₂ inferiores a 90%, considerando apenas os registos válidos. A unidade corresponde à soma de pontos percentuais de défice por registo. Não representa uma duração temporal nem permite determinar diretamente a duração ou a intensidade clínica de eventos contínuos de hipoxemia.|

||AASE-Análise de Sinais e Episódios Clínicos||
|---|---|---|
|Patologia predominante|Diagnóstico clínico principal registado para o episódio.||
|Artefacto de medição|mobilização do doente ou interferência eletromagnética.|Registo fisiológico tecnicamente inválido, resultante de falha do sensor,|
|Perfil de risco||Conjunto de características fisiológicas que descrevem o comportamento clínico de um doente e permitem antecipar a probabilidade de eventos adversos.|

### 2.2.5 Custos e Benefícios

Custos

O projeto não envolve custos financeiros diretos. Os dados existem, a infraestrutura é um computador pessoal e as ferramentas são de código aberto. O único custo real é o tempo de análise, estimado em 40 a 60 horas distribuídas pelas seis fases CRISP-DM.

### Benefícios esperados

- **Apoio à decisão clínica:** modelos que estratificam o risco e antecipam complicações permitem ao clínico agir preventivamente.
- **Eficiência assistencial:** a identificação de subgrupos de doentes com perfis distintos pode fundamentar a alocação diferenciada de recursos.
- **Diagnóstico mais célere:** o reconhecimento de padrões fisiológicos associados a patologias específicas pode reduzir o tempo até ao diagnóstico correto.
- **Reutilizabilidade:** o processo analítico desenvolvido pode ser aplicado a dados de épocas futuras com esforço mínimo.
### 2.3 Determinar Objetivos de Mineração de Dados

Esta secção traduz os três objetivos clínicos (Secção 2.1.2) em problemas analíticos concretos. De acordo com as diretrizes do projeto, são consideradas três abordagens de prospeção de dados: aprendizagem não supervisionada (agrupamento) e aprendizagem supervisionada (regressão e classificação).

### 2.3.1 Objetivos de Mineração de Dados

ODM1. Agrupamento: Identificar perfis clínicos de risco (aprendizagem não supervisionada).

### Objetivo de negócio: ON1.

Induzir automaticamente grupos de episódios de internamento com base nos indicadores fisiológicos resumidos de cada doente. O modelo não é informado sobre diagnósticos, o agrupamento é determinado exclusivamente pela semelhança entre os perfis fisiológicos observados.

**Questão clínica:** Existem subgrupos naturais de recém-nascidos internados com padrões fisiológicos consistentemente distintos, que possam ser associados a diferentes níveis de risco clínico e justificar protocolos de vigilância diferenciados?

ODM2. Regressão: Estimar a carga de dessaturação do internamento (aprendizagem supervisionada)

### Objetivo de negócio: ON2.

Construir um modelo que estime, para cada episódio, a carga de dessaturação acumulada nas observações posteriores às primeiras 24 horas de monitorização. A carga é definida como a soma dos défices de SpO₂ relativamente ao limiar operacional de 90%, considerando os registos válidos em que \(50 \leq \text{SpO₂} < 90\). A variável-alvo é quantitativa e não negativa. Os preditores são calculados exclusivamente a partir dos registos disponíveis nas primeiras 24 horas de monitorização.

**Questão clínica:** É possível estimar, a partir do perfil fisiológico observado nas primeiras 24 horas de monitorização, a carga de dessaturação que poderá ser acumulada nas observações posteriores, de modo a apoiar a identificação precoce de recém-nascidos que poderão necessitar de maior vigilância da oxigenação?

ODM3. Classificação: Prever a patologia predominante (aprendizagem supervisionada).

### Objetivo de negócio: ON3.

Construir um modelo que atribua a cada episódio uma patologia predominante prevista, com base em indicadores fisiológicos agregados ao longo de todo o episódio. A variável alvo é categórica; o modelo aprende a associação retrospetiva entre perfis fisiológicos globais e diagnósticos a partir dos episódios conhecidos.

**Questão clínica:** O padrão de alterações fisiológicas observadas ao longo de todo o internamento está suficientemente associado à patologia predominante para sustentar uma análise retrospetiva de associação entre perfil fisiológico global e diagnóstico, informando a revisão de casos e a documentação clínica?

### 2.3.2 Critérios de Sucesso de Mineração de Dados

Para cada modelo são definidos dois patamares de desempenho: um critério conservador e um critério ambicioso. O critério conservador representa o mínimo aceitável abaixo deste limiar o modelo não acrescenta valor face a uma estratégia ingénua. O critério ambicioso representa um desempenho que constitui uma contribuição analítica genuína, tendo em conta as limitações da amostra.

**Tabela 6 - Critérios de sucesso técnicos por modelo, com níveis conservador e ambicioso**

|ID|Nível|Critério|Justificação|
|---|---|---|---|
|CS- DM1|Conservador|Índice de silhueta > 0,20 para o k ótimo (2 ≤ k ≤ 6).|Acima do limiar de “estrutura fraca” (0,15) com dados clínicos ruidosos.|
||Ambicioso|Índice de silhueta > 0,40 e grupos validados clinicamente (pelo menos 2 grupos com perfil fisiológico distinto documentado).|Qualidade “estrutura razoável”; coerência com taxa de dessaturação e FC média por grupo.|
|CS- DM2|Conservador|MAE ≤ 0,90 × MAE_baseline e R² > 0,15.|R² > 0,15. Exige uma redução mínima de 10% no erro absoluto médio face ao baseline, acompanhada de capacidade explicativa positiva e não meramente residual.|
||Ambicioso|MAE ≤ 0,75 × MAE_baseline e R² > 0,35.|Exige uma redução de pelo menos 25% no erro absoluto médio face ao baseline e um desempenho explicativo mais expressivo.|

|||AASE-Análise de Sinais e Episódios Clínicos||||
|---|---|---|---|---|---|
|CS- DM3|Conservador|F1-Macro > 0,35 e Accuracy > 45%.|Balanced|Claramente superior ao baseline; com 6 classes e amostra pequena, a validação cruzada estratificada em 5 folds não é viável (há classes com episódios).|apenas 1-2|
||Ambicioso|F1-Macro > 0,55 e Accuracy > 60%.|Balanced|Bom desempenho dados fortemente (DMH = 61,5%).|multiclasse com desbalanceados|

Nota: com 6 classes de patologia predominante e apenas 39 episódios, várias classes têm 1 único caso,

o que não permite estimar um desempenho generalizável para essas classes. O baseline de referência é prever sempre a classe maioritária (DMH), correspondendo a uma exatidão de 61,5%.

Na regressão, o MAE é expresso nas mesmas unidades da variável-alvo, correspondendo à soma de pontos percentuais de défice de SpO₂ por registo. Por esse motivo, os erros não devem ser interpretados como horas ou dias de internamento. O baseline deverá ser um modelo simples que prevê, para cada episódio, a mediana da carga de dessaturação futura observada nos dados de treino, por ser o estimador que minimiza o MAE para um único valor previsto. A comparação entre o modelo e o baseline deverá ser realizada sobre exatamente as mesmas observações de avaliação. Dado que o LOO-CV produz, em cada iteração, um conjunto de teste com uma única observação, o R² não deve ser calculado por fold (não é definido com apenas 1 ponto); deve antes ser calculado uma única vez sobre o conjunto completo das previsões out-of-fold agregadas de todas as iterações.

### 2.4 Produzir Plano do Projeto

### 2.4.1 Plano do Projeto

**Tabela 7 - Plano de projeto AASE-tarefas CRISP-DM**

|Fases|Tarefa CRISP-DM|Fase|Data|
|---|---|---|---|
|1|Determinar objetivos de negócio|Business Understanding|21/09/2026 – 26/09/2026|
|1|Avaliar a situação|Business Understanding|21/09/2026 – 26/09/2026|

||AASE-Análise de Sinais e Episódios Clínicos||||
|---|---|---|---|---|
|Fases|Tarefa CRISP-DM|Fase|Data||
|1|Determinar objetivos de prospeção de dados|Business Understanding|21/09/2026 26/09/2026|–|
|1|Produzir plano do projeto|Business Understanding|21/09/2026 26/09/2026|–|
|2|Recolher dados iniciais|Data Understanding|28/09/2026 03/10/2026|–|
|2|Descrever dados|Data Understanding|28/09/2026 03/10/2026|–|
|2|Explorar dados|Data Understanding|05/10/2026 10/10/2026|–|
|2|Verificar qualidade dos dados|Data Understanding|05/10/2026 10/10/2026|–|
|3|Selecionar dados|Data Preparation|12/10/2026 17/10/2026|–|
|3|Limpar dados|Data Preparation|12/10/2026 17/10/2026|–|
|3|Construir atributos|Data Preparation|19/10/2026 24/10/2026|–|
|3|Integrar dados|Data Preparation|19/10/2026 24/10/2026|–|
|3|Formatar dados|Data Preparation|19/10/2026 24/10/2026|–|
|4|Selecionar técnica de modelação|Modeling|26/10/2026 31/10/2026|–|
|4|Gerar plano de teste|Modeling|02/11/2026 07/11/2026|–|
|4|Construir modelo|Modeling|09/11/2026 14/11/2026|–|
|4|Avaliar modelo|Modeling|16/11/2026 21/11/2026|–|

||AASE-Análise de Sinais e Episódios Clínicos||||
|---|---|---|---|---|
|Fases|Tarefa CRISP-DM|Fase|Data||
|5|Avaliar resultados|Evaluation|23/11/2026 28/11/2026|–|
|5|Rever processo|Evaluation|23/11/2026 28/11/2026|–|
|5|Determinar próximos passos|Evaluation|30/11/2026 05/12/2026|–|
|6|Planear deployment|Deployment|07/12/2026 12/12/2026|–|
|6|Planear monitorização e manutenção|Deployment|14/12/2026 19/12/2026|–|
|6|Produzir relatório final|Deployment|04/01/2027 09/01/2027|–|
|6|Rever projeto|Deployment|11/01/2027 16/01/2027|–|

### 2.4.2 Avaliação Inicial das Ferramentas e Técnicas

Ambiente de análise

O projeto é desenvolvido em Python 3 com notebooks Jupyter. Este ambiente combina código, resultados e interpretação clínica em documentos interativos e reprodutíveis, adequados tanto à exploração iterativa dos dados como à comunicação dos resultados a interlocutores sem formação técnica.

Ferramentas

**Tabela 8 - Ferramentas e respetiva aplicação**

|Ferramenta|Aplicação|
|---|---|
|Python stdlib (csv, statistics, collections)|Leitura dos ficheiros de dados e cálculo de estatísticas de resumo.|
|NumPy|Operações numéricas e cálculo de correlações.|

|AASE-Análise de Sinais e Episódios Clínicos|||
|---|---|---|
|Ferramenta|Aplicação||
|Matplotlib|comparações entre grupos.|Visualização de padrões clínicos: distribuições, evolução temporal,|
|Scikit-learn (fases 3 e 4)|regressão, classificação).|Implementação e avaliação dos três modelos (agrupamento,|

### Adequação ao contexto

**Agrupamento:** indicado porque a questão clínica é exploratória e pretende-se descobrir grupos, não confirmar categorias previamente definidas.

**Regressão:** a carga de dessaturação é uma variável numérica (contagem de horas), tornando a regressão o enquadramento natural do problema.

**Classificação:** a patologia predominante é uma variável categórica. A validação por leave-one-out é a estratégia mais robusta face à dimensão reduzida da amostra.

## 3. Data Understanding

### 3.1 Recolher Dados Iniciais

### 3.1.1 Identificação das Fontes de Dados

Os dados provêm de um sistema de monitorização contínua de uma unidade de neonatologia e cobrem o período de janeiro a abril de 2024. Das três fontes previstas nas Diretrizes do projeto (sinais vitais por hora, sinais vitais por dia e patologias por dia), o ficheiro de sinais vitais por dia (2_sinais_vitais_por_dia-

1.csv) não foi disponibilizado; a análise foi realizada apenas com os dois ficheiros efetivamente recebidos, em formato CSV:
**Tabela 9 - Ficheiros de dados fornecidos**

|Ficheiro|Descrição|Grão|
|---|---|---|
|1_sinais_vitais_por_hora- 1.csv|Sinais fisiológicos horários por episódio de internamento|episódio × hora|
|3_patologias_por_dia-1.csv|Diagnósticos registados por dia de internamento|episódio × dia|

Cada episódio corresponde a um internamento neonatal pseudonimizado com um identificador do tipo EP001 a EP058. Não foi utilizado nenhum dado de identificação pessoal.

### 3.1.2 Processo de Recolha e Carregamento dos Dados

Os ficheiros foram carregados em Python com a biblioteca csv nativa. Não foi utilizada a biblioteca pandas por opção metodológica, recorrendo-se a csv, statistics e collections para toda a manipulação. O carregamento incluiu uma verificação inicial dos cabeçalhos, tipagem dos campos e registo de erros de parsing.

Durante o carregamento verificou-se que os identificadores de episódio apresentam variantes de formatação nos ficheiros originais: espaços à esquerda, espaços no meio e capitalização mista. Para garantir a consistência das análises, foi aplicada uma função de normalização determinística ( norm_ep() ) que remove espaços e converte para maiúsculas. Esta operação é realizada em memória, sem alterar os ficheiros originais.

### 3.1.3 Caracterização Inicial dos Conjuntos de Dados

**Tabela 10 - Caracterização inicial dos conjuntos de dados**

|Indicador|Sinais Vitais|Patologias|
|---|---|---|
|Registos brutos|9 857|696|
|IDs de episódio brutos (distintos)|58|45|
|IDs após normalização (norm_ep)|47|39|
|IDs com formatação irregular|11|6|
|Colunas|6|3|
|Total de registos brutos|9 857|696|
|Total combinado|10 553|-|

Após normalização, os dados de sinais vitais cobrem 47 episódios únicos e os dados de patologias cobrem 39 episódios únicos. Todos os 39 episódios com patologia estão presentes nos sinais vitais. Existem 8 episódios com sinais vitais, mas sem qualquer diagnóstico registado.

### 3.2 Descrever os Dados

### 3.2.1 Estrutura e Granularidade dos Dados

O ficheiro de sinais vitais regista, para cada episódio e cada hora, três variáveis fisiológicas contínuas. O ficheiro de patologias regista, para cada episódio e cada dia, o diagnóstico clínico observado. Os dois ficheiros partilham o identificador de episódio e a data como chaves de ligação, mas diferem na granularidade temporal (horária vs. diária).

### 3.2.2 Descrição das Variáveis

Sinais vitais:

**Tabela 11 - Variáveis do ficheiro de sinais vitais**

|Campo|Tipo|Descrição|Intervalo esperado|
|---|---|---|---|
|episodio|Categórico|Identificador do episódio de internamento|EP001–EP058|
|data|Data|Data do registo (formatos variados)|Jan–Abr 2024|
|hora|Numérico inteiro|Hora do registo|[0, 23]|

|Campo|Tipo|Descrição|Intervalo esperado|
|---|---|---|---|
|sat_o2|Numérico real|Saturação de oxigénio (SpO₂)|[50, 100] %|
|puls_rate|Numérico real|Frequência de pulso|[50, 350] bpm|
|perfusion|Numérico real|Índice de perfusão|[0, 20]|

Patologias:

**Tabela 12 - Variáveis do ficheiro de patologias**

|Campo|Tipo|Descrição|
|---|---|---|
|episodio|Categórico|Identificador do episódio|
|data|Data|Data do diagnóstico|
|patologia|Categórico|Nome do diagnóstico|

### 3.2.3 Dimensão e Cobertura dos Dados

O período de recolha abrange janeiro a abril de 2024, com distribuição mensal desigual: janeiro contém apenas 112 registos de sinais vitais (3 episódios), indicando que a monitorização se iniciou a meio do mês. Fevereiro, março e abril apresentam volumes semelhantes (entre 2 700 e 3 700 registos por mês) e entre 18 a 24 episódios ativos.

**Tabela 13 - Distribuição mensal dos registos de sinais vitais**

|Mês|Registos SV|Episódios ativos|Novos episódios|
|---|---|---|---|
|Janeiro 2024|112|3|3|
|Fevereiro 2024|3 017|22|19|
|Março 2024|3 737|24|18|
|Abril 2024|2 746|20|18|

### 3.2.4 Estatísticas Descritivas Iniciais

Sinais vitais (n = 9 555 registos válidos):

**Tabela 14 - Estatísticas descritivas dos sinais vitais**

Variável Média Mediana Desvio-padrão Mínimo Máximo SpO₂ (%) 95,98 96,26 2,25 82,2 100,0

|AASE-Análise de Sinais e Episódios Clínicos||||||
|---|---|---|---|---|---|
|Frequência de Pulso (bpm)|147,74|149,41|14,15|94,8|187,6|
|Índice de Perfusão|1,22|1,15|0,45|0,3|5,1|

A SpO₂ apresenta valores predominantemente acima de 90%, com 119 registos de dessaturação - definida como SpO₂ < 90% - correspondendo a 1,2% dos registos válidos. A frequência de pulso situa- se na gama típica para neonatos. O índice de perfusão é assimétrico à direita, com mediana de 1,15 e alguns valores elevados (máximo 5,1) fisiologicamente plausíveis.

### 3.3 Explorar os Dados

### 3.3.1 Distribuição dos Sinais Vitais

A SpO₂ concentra-se na gama [94–100%], com uma cauda esquerda correspondente aos episódios de dessaturação. O limiar clínico de 90% separa 119 registos (1,2%) do restante. A frequência de pulso segue uma distribuição aproximadamente simétrica centrada em 148 bpm. O índice de perfusão é fortemente assimétrico à direita: a maioria dos valores está abaixo de 2, com outliers até 5,1 que se mantêm dentro do intervalo fisiologicamente válido.

**Figura 1 - Distribuições dos sinais vitais**

### 3.3.2 Evolução Temporal dos Sinais Vitais

A análise do padrão circadiano (médias horárias ao longo das 24 horas) revela variação moderada nos três sinais:

- SpO₂: oscila entre 95,6% (hora 7h) e 96,8% (hora 22h), sem tendência dominante.
- Frequência de Pulso: varia entre 143 bpm (madrugada) e 152 bpm (tarde), sugerindo atividade ligeiramente superior nas horas diurnas.

- Perfusão: mantém-se estável ao longo do dia (1,05–1,45), sem padrão circadiano evidente.
A nível mensal, a SpO₂ média permanece estável entre janeiro e abril (95,60%–96,06%), sem degradação ao longo do período de observação.

**Figura 2 - Padrão circadiano: médias horárias de SpO₂, FC e perfusão**

### 3.3.3 Distribuição e Frequência das Patologias

Foram identificadas 10 patologias distintas após normalização dos nomes (remoção de variantes ortográficas, acentuação e abreviaturas). A distribuição é fortemente desequilibrada:

**Tabela 15 - Distribuição de frequência das patologias**

|Patologia|Registos (episódio × dia)|%|
|---|---|---|
|Doença das Membranas Hialinas|286|41,1%|
|Icterícia Neonatal|169|24,3%|
|Anemia|56|8,1%|
|Citomegalovírus|51|7,3%|
|Displasia Broncopulmonar|38|5,5%|
|Persistência do Canal Arterial|32|4,6%|
|Refluxo Gastroesofágico|28|4,0%|
|Sépsis|19|2,7%|
|Lesão Renal Aguda|3|0,4%|
|Retinopatia da Prematuridade|2|0,3%|

As duas patologias mais frequentes (DMH e Icterícia Neonatal) representam 65,4% dos registos. Lesão Renal Aguda e Retinopatia da Prematuridade têm apenas 2–3 registos, o que limita a sua representatividade em qualquer modelo de classificação.

**Figura 3 - Frequência das patologias (barras horizontais, ordenadas por frequência)**

A análise de co-ocorrência mostra que muitos episódios apresentam múltiplos diagnósticos simultâneos. O par mais frequente é DMH + Icterícia Neonatal (17 episódios), seguido de Anemia + DMH e Anemia + Icterícia (4 episódios cada). Este padrão de comorbilidade implica a necessidade de uma regra explícita para selecionar a patologia predominante por episódio, o que é abordado na fase de Data Preparation.

**Figura 4 - Heatmap de co-ocorrência de patologias (nº de episódios com cada par)**

### 3.3.4 Relações entre Variáveis Fisiológicas

Os coeficientes de correlação de Pearson entre os três sinais vitais são fracos:

**Tabela 16 - Correlação de Pearson entre sinais vitais**

|Par de variáveis|r de Pearson|
|---|---|
|SpO₂ × Frequência de Pulso|−0,196|
|SpO₂ × Índice de Perfusão|−0,161|
|Frequência de Pulso × Índice de Perfusão|+0,021|

A associação negativa SpO₂–FC é clinicamente plausível (taquicardia compensatória em resposta à hipoxemia), mas de magnitude reduzida. A quasi-nulidade da correlação FC–Perfusão sugere independência prática entre estas variáveis ao nível de registo horário.

Nota metodológica: estas correlações são calculadas sobre 9 555 observações provenientes de apenas 47 episódios, com múltiplas medições por episódio. As observações de um mesmo episódio não são independentes entre si, pelo que os coeficientes não devem ser interpretados como se proviessem de 9 555 pacientes independentes.

A análise de sinais vitais médios por episódio por patologia mostra diferenças modestas entre grupos: a Anemia apresenta a maior taxa de dessaturação (1,86%) e a Citomegalovírus a menor (0,16%). A sobreposição entre grupos é considerável, o que antecipa limitações no poder discriminativo dos sinais vitais como único preditor da patologia.

### 3.3.5 Principais Observações da Análise Exploratória

### 3.4 Verificar a Qualidade dos Dados

### 3.4.1 Valores em Falta e Registos Incompletos

Sinais vitais:

**Tabela 17 - Valores em falta nos sinais vitais**

|Campo|Registos com valor vazio ou não numérico|%|
|---|---|---|
|sat_o2|44|0,4%|
|puls_rate|64|0,6%|
|perfusion|42|0,4%|
|episodio, data, hora|0|0,0%|

Patologias: 12 registos (1,7%) têm o campo patologia em branco. Estes são excluídos das análises categóricas, mas a linha episódio × dia é mantida para fins de contagem de cobertura temporal.

### 3.4.2 Valores Fora dos Intervalos de Validade

Foram definidos intervalos de plausibilidade biológica para neonatologia, que servem simultaneamente como critério de validação:

**Tabela 18 - Registos fora dos intervalos de validade**

||AASE-Análise de Sinais e Episódios Clínicos|||
|---|---|---|---|
|Variável|Intervalo válido|Registos inválidos|%|
|SpO₂|[50, 100] %|74|0,75%|
|Frequência de Pulso|[50, 350] bpm|91|0,92%|
|Índice de Perfusão|[0, 20]|70|0,71%|
|Hora|[0, 23]|8|0,08%|

Um registo é excluído se qualquer campo falhar os critérios-a validade é conjunta. Após filtragem, o dataset conta com 9 555 registos válidos (97,5%) e 242 excluídos (2,5%).

Nota importante: valores estatisticamente extremos mas fisiologicamente possíveis (e.g., SpO₂ de 83% ou FC de 185 bpm) são mantidos, pois correspondem a estados clínicos reais e informativos para os modelos.

### 3.4.3 Duplicados e Inconsistências

Identificaram-se 60 grupos (episódio, data, hora) com dois registos simultâneos no ficheiro de sinais vitais, totalizando 120 registos envolvidos. Estes correspondem provavelmente a leituras redundantes do sistema de monitorização. A resolução deste problema é realizada na fase de Data Preparation (ver secção 4.2.1).

Adicionalmente, detetaram-se inconsistências nos formatos de data:

- Formato DD/MM/YYYY (maioritário);
- Formato YYYY-MM-DD (padrão ISO);
- Formato YYYY-MM-DD com mês > 12, interpretado como YYYY-DD-MM (ex.: 2024-13-02 = 13 de fevereiro).
Um registo apresenta uma data inválida que não pode ser interpretada por qualquer dos formatos acima-é excluído da análise temporal, mas mantido para estatísticas agregadas do episódio.

### 3.4.4 Consistência entre Fontes de Dados

**Tabela 19 - Consistência entre fontes de dados**

Indicador Valor Episódios com sinais vitais (após normalização)

|Indicador|Valor|
|---|---|
|Episódios com patologias (após normalização)|39|
|Episódios presentes em ambos os ficheiros|39|
|Episódios apenas com sinais vitais (sem diagnóstico)|8|
|Episódios apenas com patologias (sem sinais vitais)|0|

A cobertura temporal cruzada ao nível de dia × episódio revela lacunas bidirecionais: existem dias em que há sinais vitais registados, mas nenhum diagnóstico, e dias em que há diagnósticos, mas sem sinais vitais. Estas lacunas podem refletir diferenças no protocolo de registo entre equipas ou períodos de alta temporária, e não necessariamente ausência de dados.

### 3.4.5 Síntese dos Problemas de Qualidade Identificados

**Tabela 20 - Síntese dos problemas de qualidade identificados**

|Problema|Dimensão|Estratégia de resolução|
|---|---|---|
|IDs com formatação irregular|11 em SV, 6 em Pat|Normalização norm_ep() em memória|
|Nomes de patologias com variantes|Múltiplas abreviaturas e acentuações|Dicionário MAPA_PAT + norm_pat()|
|Registos com valores em falta ou inválidos|242 (2,5%)|Exclusão|
|Timestamps duplicados|60 grupos (120 registos)|Consolidação pela mediana|
|Formatos de data múltiplos|3 formatos distintos + 1 inválido|Parser com fallback por ordem|
|Episódios sem diagnóstico|8 episódios|Mantidos em dataset geral, excluídos do split de classificação|

### 3.5 Síntese da Fase de Data Understanding

A análise exploratória permitiu caracterizar o conjunto de dados de forma abrangente e fundamentar as decisões de preparação. Os principais resultados são:

- Os dados cobrem 47 episódios de internamento neonatal num período de quatro meses, com um total de 9 555 registos fisiológicos válidos após limpeza.
- A qualidade global dos dados é elevada (97,5% de registos válidos), com problemas localizados e tratáveis: formatação irregular de identificadores, duplicados temporais, e uma pequena percentagem de leituras fora dos limites fisiológicos.
- As dessaturações (SpO₂ < 90%) são eventos raros (1,2% dos registos), o que condiciona a distribuição da variável-alvo de regressão.
- A distribuição das patologias é desequilibrada, com predominância da DMH (41,1% dos registos). Quatro classes têm representação muito reduzida a nível de episódio, o que limita a generalização de modelos de classificação.
- As correlações entre sinais vitais são fracas, sendo os três sinais parcialmente independentes entre si.
- A heterogeneidade de duração e volume de observações por episódio é um fator estrutural que influencia diretamente a construção dos alvos de regressão e a elegibilidade temporal dos episódios.
Estas conclusões fundamentam diretamente as decisões de limpeza, transformação e construção de variáveis descritas na fase seguinte.

## 4. Data Preparation

### 4.1 Selecionar os Dados

### 4.1.1 Critérios de Seleção dos Episódios

Foram considerados todos os 47 episódios com registos de sinais vitais válidos após normalização de identificadores. Para o dataset de classificação e clustering, nenhum episódio é excluído à partida-os 8 episódios sem diagnóstico registado recebem o valor pat_label = -1 e são mantidos no dataset geral, sendo excluídos apenas da partição treino/teste de classificação.

Para o dataset de regressão preditiva (janela 24h), é aplicado um critério de elegibilidade temporal adicional descrito em 4.1.3.

### 4.1.2 Seleção das Variáveis Relevantes

Das seis colunas do ficheiro de sinais vitais, as três variáveis fisiológicas-SpO₂, frequência de pulso e índice de perfusão-constituem a base de todas as features numéricas. O identificador, a data e a hora são usados exclusivamente para agregação e construção das janelas temporais, não entrando como preditores nos modelos.

Das três colunas do ficheiro de patologias, apenas a coluna patologia é utilizada para construir o alvo de classificação, após normalização dos nomes.

### 4.1.3 Definição das Janelas Temporais

Para o problema de regressão preditiva, os dados de cada episódio são divididos em duas janelas mutuamente exclusivas:

- Janela inicial [0h, 24h[: todas as medições com Δh < 24 horas a partir do primeiro timestamp válido do episódio. Usada para calcular os preditores.
- Janela futura [24h, +∞[: todas as medições com Δh ≥ 24 horas. Usada exclusivamente para calcular o alvo (carga_dessaturacao_futura).
Âncora temporal (t0): o primeiro timestamp com data e hora válidas no episódio. Corresponde ao início da monitorização registada, não necessariamente à hora de admissão hospitalar (dado não disponível nos ficheiros).

### 4.1.4 Exclusão de Episódios e Justificação

Para o dataset de regressão foram excluídos 7 dos 47 episódios por não cumprirem os critérios mínimos de cobertura:

**Tabela 21 - Episódios excluídos do dataset de regressão 24h**

|Episódio|SpO₂ válidos na janela inicial|SpO₂ válidos no futuro|Motivo|
|---|---|---|---|
|EP018|1|482|Janela inicial insuficiente (< 5)|
|EP042|1|172|Janela inicial insuficiente (< 5)|
|EP030|4|0|Ambas as janelas insuficientes|
|EP010|18|0|Sem dados futuros (< 3)|
|EP024|17|0|Sem dados futuros (< 3)|
|EP029|22|0|Sem dados futuros (< 3)|
|EP028|23|2|Dados futuros insuficientes (< 3)|

O critério mínimo de 5 registos SpO₂ válidos na janela inicial e 3 registos SpO₂ válidos na janela futura foi definido para garantir que os preditores caracterizam de forma minimamente estável o estado fisiológico inicial e que o alvo é mensurado com cobertura suficiente.

### 4.2 Limpar os Dados

### 4.2.1 Tratamento de Registos Duplicados

Identificaram-se 60 grupos (episódio, data, hora) com dois registos simultâneos, totalizando 120 registos envolvidos. Para cada grupo, os três sinais vitais foram consolidados pelo valor mediano dos dois registos. A mediana foi escolhida pela sua robustez a leituras espúrias pontuais.

Resultado: de 9 857 registos brutos passou-se a 9 797 registos após remoção dos duplicados por consolidação.

### 4.2.2 Tratamento de Valores Inválidos

Aplicaram-se filtros de plausibilidade biológica a todos os registos:

**Tabela 22 - Registos excluídos por valores fora do intervalo fisiológico válido**

||AASE-Análise de Sinais e Episódios Clínicos||
|---|---|---|
|Variável|Intervalo fisiológico válido|Registos excluídos|
|SpO₂|[50, 100] %|74|
|Frequência de Pulso|[50, 350] bpm|91|
|Índice de Perfusão|[0, 20]|70|
|Hora|[0, 23]|8|

Um registo é excluído se qualquer campo falhar estes critérios. Foram excluídos 242 registos (2,5%), resultando em 9 555 registos fisiologicamente válidos. Esta estratégia de exclusão é preferida à imputação porque os valores fora de intervalo representam erros de sensor, não estados clínicos plausíveis-a sua imputação introduziria ruído artificial.

Exceção para o cálculo de dessaturação: o cálculo da carga de dessaturação e a contagem de episódios de SpO₂ < 90% requerem apenas que a SpO₂ seja válida. Registos com FC ou perfusão inválidas mas SpO₂ válida contribuem para estas métricas.

**Figura 5 - Limpeza dos dados: volume de registos válidos vs inválidos e breakdown por tipo de problema**

### 4.2.3 Harmonização da Nomenclatura das Patologias

O ficheiro de patologias contém variantes ortográficas, de acentuação e abreviaturas para a mesma patologia (e.g., 'dmh', 'Doença das Membranas Hialinas', 'doenca das membranas hialinas'). Foi construído um dicionário de mapeamento (MAPA_PAT) que normaliza todas as variantes para uma forma canónica:

**Tabela 23 - Mapeamento de normalização das variantes de patologias**

|AASE-Análise de Sinais e Episódios Clínicos|||
|---|---|---|
|Variante nos dados|Forma canónica||
|dmh, doenca das membranas hialinas||Doença das Membranas Hialinas|
|ictericia, icterícia, ictericia neonatal|Icterícia Neonatal||
|cmv, citomegalovirus|Citomegalovírus||
|rge, refluxo gastroesofagico||Refluxo Gastroesofágico|
|sepsis|Sépsis||

Após normalização, contam-se 10 patologias distintas no conjunto total dos dados.

### 4.2.4 Tratamento de Valores em Falta

Os valores em falta em campos numéricos de sinais vitais (44 a 64 registos por campo, < 0,7%) são tratados como inválidos e excluídos conjuntamente com os valores fora de intervalo-não é realizada imputação nesta fase. Os 12 registos de patologias com campo vazio são excluídos das análises categóricas.

### 4.3 Construir Atributos

### 4.3.1 Criação de Variáveis Temporais

A partir das colunas data e hora, foi construído um timestamp completo para cada registo. Os formatos de data foram normalizados com suporte a três padrões (DD/MM/YYYY, YYYY-MM-DD e YYYY-DD-MM quando o mês > 12). A duração do episódio (duracao_dias) é calculada como o número de datas de calendário distintas com pelo menos um registo de sinais vitais, o que serve como proxy operacional da duração de monitorização.

### 4.3.2 Cálculo de Indicadores Fisiológicos

Para cada episódio, foram calculadas as seguintes estatísticas a partir dos registos válidos:

**Tabela 24 - Indicadores fisiológicos calculados por episódio**

|Feature|Descrição|
|---|---|
|sat_o2_{mean, std, min, max}|Média, desvio-padrão, mínimo e máximo de SpO₂|
|puls_rate_{mean, std, min, max}|Média, desvio-padrão, mínimo e máximo de frequência de pulso|
|perfusion_{mean, std, min, max}|Média, desvio-padrão, mínimo e máximo de índice de perfusão|

|Feature|Descrição|
|---|---|
|desat_count|Número de registos com SpO₂ < 90%|
|desat_pct|Percentagem de registos com SpO₂ < 90%|

### 4.3.3 Construção de Variáveis Derivadas

Carga de dessaturação

A carga de dessaturação é um indicador acumulado da magnitude dos défices de saturação periférica de oxigénio (SpO₂) relativamente ao limiar operacional de 90%. É calculada através da soma das diferenças entre esse limiar e os valores de SpO₂ inferiores a 90%, considerando apenas os registos válidos.

A carga de dessaturação de cada episódio é determinada pela seguinte expressão:

𝐶total= # $90 − 𝑆𝑝𝑂!(𝑖). ": %&'()*!(")-.&

em que 𝑆𝑝𝑂!(𝑖)representa o valor de saturação periférica de oxigénio no registo i.

Esta variável traduz a soma dos défices de saturação observados ao longo do período de monitorização disponível. A sua unidade corresponde à soma de pontos percentuais de défice por registo. Consequentemente, não representa o número de horas em dessaturação nem a duração de eventos contínuos de hipoxemia.

### Carga de dessaturação futura

Para o problema de regressão, é calculada uma segunda variável, correspondente à carga de dessaturação acumulada na janela de observação futura, isto é, após as primeiras 24 horas de monitorização do episódio.

A variável é calculada através da seguinte expressão:

𝐶futura= # $90 − 𝑆𝑝𝑂!(𝑖). ": /0"1!2 %&'()*!(")-.&

em que Δℎ"representa o número de horas decorridas entre o início da monitorização do episódio e o registo i.

Esta variável constitui o alvo do modelo de regressão, permitindo estimar a carga de dessaturação acumulada após as primeiras 24 horas, com base nas características fisiológicas observadas durante a janela inicial.

A separação temporal é assegurada através da utilização exclusiva dos registos das primeiras 24 horas para o cálculo dos preditores e dos registos posteriores para o cálculo da variável-alvo.

### 4.3.4 Definição da Variável-Alvo

### Classificação da patologia predominante:

Para cada episódio com diagnósticos registados, a patologia predominante é a que apresenta maior número de dias registados no episódio. Em caso de empate, seleciona-se a primeira por ordem alfabética (critério determinístico). Os 39 episódios com patologia distribuem-se por 6 classes:

**Tabela 25 - Distribuição das classes de patologia predominante**

|Classe|Patologia|Episódios|%|
|---|---|---|---|
|0|Doença das Membranas Hialinas|24|61,5%|
|1|Icterícia Neonatal|7|17,9%|
|2|Citomegalovírus|4|10,3%|
|3|Anemia|2|5,1%|
|4|Displasia Broncopulmonar|1|2,6%|
|5|Persistência do Canal Arterial|1|2,6%|

Nota metodológica: o episódio EP001 apresentava inicialmente um empate de 26 dias registados para Refluxo Gastroesofágico contra 25 para Displasia Broncopulmonar, calculado sobre

patologias_limpo.csv antes da remoção de duplicados. Após eliminar o registo duplicado de 2024-02- 15 (Refluxo Gastroesofágico) desse episódio, a contagem corrige-se para um empate de 25–25 dias, resolvido pelo critério determinístico de ordem alfabética definido na secção 4.3.4, atribuindo a EP001 a patologia predominante Displasia Broncopulmonar.

A distribuição é desequilibrada, com a DMH a representar 61,5% dos episódios classificados.

### Regressão-carga de dessaturação futura:

O alvo de regressão apresenta uma distribuição fortemente assimétrica: 28 dos 40 episódios elegíveis (70%) têm carga futura igual a zero (sem qualquer dessaturação após as primeiras 24h). O máximo é 85,57 e a média 3,45. Esta distribuição zero-inflated deve ser considerada na escolha e avaliação do modelo.

**Figura 6 - Distribuição do alvo de regressão (carga_dessaturacao_futura)**

**Figura 7 - Distribuição da duração da monitorização registada (variável descritiva), da carga de dessaturação futura (alvo**

**de regressão) e da patologia predominante (alvo de classificação)**

### 4.4 Integrar os Dados

### 4.4.1 Integração dos Sinais Vitais e das Patologias

A integração é realizada pelo identificador do episódio (após normalização norm_ep). Para cada episódio com sinais vitais, procura-se o conjunto de diagnósticos no ficheiro de patologias. A ligação é de muitos-para-muitos ao nível de registo (múltiplas horas para um episódio, múltiplos dias para um episódio), pelo que a integração é efectuada após agregação separada de cada fonte ao grão do episódio.

### 4.4.2 Agregação dos Registos por Episódio

A agregação produz um dataset com 1 linha por episódio e 20 colunas: 2 de identificação, 14 features numéricas, 1 variável descritiva (duracao_dias, proxy de duração de monitorização) e 3 colunas de alvos (carga_dessaturacao, pat_predominante, pat_label).

### 4.4.3 Verificação da Correspondência entre Episódios

**Tabela 26 - Correspondência entre episódios de sinais vitais e de patologia**

|Indicador|Valor|
|---|---|
|Episódios com sinais vitais|47|
|Episódios com patologia definida|39|
|Episódios sem patologia (pat_label = −1)|8|
|Episódios elegíveis para regressão 24h|40|
|Episódios excluídos da regressão|7|

### 4.5 Formatar os Dados

### 4.5.1 Normalização dos Tipos de Dados

Todos os valores numéricos são arredondados a 4 casas decimais. Os identificadores são convertidos para string maiúscula sem espaços. As datas são internamente representadas como objetos date do Python durante o processamento, sendo exportadas no formato original dos ficheiros de origem.

### 4.5.2 Organização dos Conjuntos de Dados Finais

**Tabela 27 - Ficheiros de dados produzidos na fase de Data Preparation**

|AASE-Análise de Sinais e Episódios Clínicos|||||||
|---|---|---|---|---|---|---|
|Ficheiro|Linhas|Colunas||Finalidade|||
|dataset_final.csv|47|20||Agregado global por episódio Classificação)|(Clustering e||
|dataset_regressao_24h.csv|40|22||Preditores 24h + alvo futuro (Regressão)|||
|train.csv|32|34||Subconjunto de treino 80% (Classificação)|estratificado||
|test.csv|7|34||Subconjunto de teste 20% (Classificação)|estratificado||
|metadata.csv|6|3||Mapeamento label → patologia + frequências|||
|normalisation_params.csv|14|3||Parâmetros Z-score calculados no treino|||
|sinais_vitais_limpo.csv|9 857|6||Sinais vitais com IDs registos)|normalizados (todos os||
|patologias_limpo.csv|696|3||Patologias com IDs normalizados|||

Nota: apesar do nome, sinais_vitais_limpo.csv e patologias_limpo.csv aplicam apenas a normalização

dos identificadores de episódio (norm_ep()); o número de linhas coincide com o dos ficheiros de origem. A limpeza efetiva (remoção de duplicados, correção de vírgulas decimais, tratamento de valores inválidos) é aplicada programaticamente no notebook, não nestes ficheiros intermediários.

Os ficheiros train.csv, test.csv e normalisation_params.csv são produzidos na Fase 4 (Modelação).

Os ficheiros train.csv e test.csv incluem as 14 features originais e as respetivas versões normalizadas por Z-score (calculadas exclusivamente no treino), totalizando 34 colunas.

### 4.5.3 Preparação dos Dados para as Fases de Modelação

Foram identificadas as colunas que não devem ser usadas como preditores em cada problema, para prevenir fuga de informação (data leakage):

### Para regressão (dataset_regressao_24h.csv):

- episodio-identificador
- carga_dessaturacao_futura-alvo
- n_registos_futuro, n_spo2_futuro_validos-informação do período futuro

- desat_count, desat_pct-redundantes com carga_desat_janela
### Para classificação (train/test.csv):

- episodio, pat_predominante-identificadores e alvo não numérico
- carga_dessaturacao, duracao_dias - calculados com o episódio completo (disponíveis apenas após a monitorização total)
Nota de limitação: a exclusão de carga_dessaturacao e duracao_dias não elimina integralmente a fuga de informação temporal. Os restantes preditores (p.ex. SpO₂ média, FC média, índice de perfusão médio) são calculados sobre o episódio completo, incluindo observações posteriores ao momento do diagnóstico. Por este motivo, o modelo de classificação não deve ser interpretado como uma ferramenta de apoio ao diagnóstico precoce ou de antecipação da patologia: constitui antes uma análise de associação retrospetiva entre o perfil fisiológico global de um episódio e a sua patologia predominante.

### 4.6 Validação dos Dados Preparados

A validação foi implementada num notebook dedicado (validacao_data_preparation.ipynb) que executa verificações automáticas sobre todos os ficheiros produzidos:

**Tabela 28 - Resultados da validação automática dos datasets preparados**

|Verificação|Resultado|
|---|---|
|Colunas únicas em todos os CSVs|✅|
|Features ∩ Targets = ∅ (sem sobreposição direta de colunas; ver limitação de fuga temporal residual na classificação, secção 4.5.3)|✅|
|Alvo de regressão não-negativo e finito|✅ [0,00; 85,57]|
|Episódios únicos e não nulos no dataset de regressão|✅ 40|
|Todos os episódios com ≥ 5 SpO₂ válidos na janela inicial|✅|
|Todos os episódios com ≥ 3 SpO₂ válidos na janela futura|✅|
|Datasets originais intactos|✅ 9 857 e 696 registos|

Foram também executados 10 testes de fronteira sobre a lógica do pipeline (separação de janelas, cálculo da carga, critérios de elegibilidade), todos aprovados.

A cobertura de classes no split treino/teste revela uma limitação estrutural: três das seis classes (Anemia, Displasia Broncopulmonar, Persistência do Canal Arterial) não têm representação no conjunto de teste, por terem apenas 1–2 episódios no total. Esta situação decorre da dimensão da amostra e não constitui um erro do pipeline-deve ser assumida como limitação na fase de avaliação dos modelos.

**Figura 8 - Cobertura de classes no split treino/teste (barras agrupadas)**

### 4.7 Síntese da Fase de Data Preparation

A fase de Data Preparation transformou dois ficheiros CSV de origem em oito datasets analíticos prontos para modelação, com as seguintes características:

- Dataset principal (dataset_final.csv): 47 episódios × 20 colunas, com 14 features numéricas e 4 colunas de alvos; sem valores omissos; sem normalização (aplicada na Fase 4).
- Dataset de regressão (dataset_regressao_24h.csv): 40 episódios elegíveis × 22 colunas; preditores estritamente da janela inicial; alvo calculado na janela futura; separação temporal garantida e verificada automaticamente.
- Split de classificação: 32 episódios de treino + 7 de teste, estratificado por patologia predominante; parâmetros de normalização calculados exclusivamente no treino.
As principais decisões metodológicas e as suas justificações estão documentadas em notas_data_preparation.md. As limitações identificadas -distribuição zero-inflated do alvo de regressão, desequilíbrio de classes, classes raras sem representação no teste - são estruturais e decorrentes da dimensão da amostra, devendo ser explicitamente assumidas na fase de avaliação.

## Conclusão

Este relatório desenvolveu três fases do processo CRISP-DM — Business Understanding, Data Understanding e Data Preparation — estabelecendo o enquadramento clínico e analítico do projeto AASE e preparando os dados para a fase de modelação. Os principais resultados de cada fase são:

- **Missão clara:** o projeto visa apoiar a prática clínica neonatal através da identificação de subgrupos fisiológicos distintos, da estimação da carga de dessaturação futura e do apoio retrospetivo ao diagnóstico diferencial.
- **Três perguntas clínicas concretas:** cada uma traduzida num problema analítico distinto, agrupamento para descobrir perfis de risco, regressão para estimar a severidade respiratória esperada e classificação para apoiar o diagnóstico pela leitura dos sinais vitais.
- **Riscos conhecidos e mitigados:** o desequilíbrio entre patologias e a dimensão reduzida da amostra são os principais condicionantes; ambos têm estratégias de contingência definidas.
- **Plano estruturado:** as seis fases do CRISP-DM estão mapeadas em tarefas e entregáveis específicos para este projeto.
- **Data Understanding — dados caracterizados:** os dados cobrem 47 episódios de internamento neonatal num período de quatro meses, com 9 555 registos fisiológicos válidos após limpeza (96,9% do total bruto).
- **Data Understanding — qualidade elevada e problemas tratáveis:** identificaram-se problemas localizados (formatação irregular de identificadores, duplicados temporais, valores fora de intervalo), todos com estratégia de tratamento definida.
- **Data Understanding — desequilíbrio estrutural:** as dessaturações (SpO₂ < 90%) são eventos raros e a distribuição das patologias é desequilibrada, com predominância da DMH; estas características condicionam diretamente os alvos de regressão e classificação.
- **Data Preparation — datasets prontos para modelação:** a fase transformou os dois ficheiros CSV de origem em oito datasets analíticos, incluindo o dataset principal (47 episódios × 20 colunas, sem valores omissos) e o dataset de regressão (40 episódios elegíveis × 22 colunas, com separação temporal garantida).

- **Data Preparation — split de classificação definido:** 32 episódios de treino e 7 de teste, estratificados por patologia predominante, com parâmetros de normalização calculados exclusivamente no treino.
- **Data Preparation — limitações assumidas:** a distribuição zero-inflated do alvo de regressão, o desequilíbrio de classes e as classes raras sem representação no teste são limitações estruturais, decorrentes da dimensão da amostra, a considerar na fase de avaliação dos modelos.
- **Data Preparation — âmbito do modelo de classificação:** os preditores de classificação são calculados sobre o episódio completo, pelo que o modelo de patologia predominante deve ser interpretado como uma análise retrospetiva de associação entre perfil fisiológico global e diagnóstico, e não como uma ferramenta de diagnóstico precoce ou de antecipação clínica.
## 6. Próximos Passos

A fase seguinte do CRISP-DM é o Modeling, que decorrerá em três etapas, alinhadas com os objetivos de mineração de dados definidos na secção 2.3.1:

- Agrupamento (ODM1): aplicar o algoritmo K-Means sobre os episódios para identificar perfis de risco fisiológico, selecionando o número ótimo de grupos através do índice de silhueta e validando clinicamente os grupos obtidos, conforme os critérios CS-DM1.
- Regressão (ODM2): estimar a carga de dessaturação futura a partir dos preditores calculados na janela inicial de 24h, avaliando o desempenho por validação cruzada leave- one-out (LOO-CV) dada a reduzida dimensão da amostra (40 episódios elegíveis) e comparando com o baseline, conforme os critérios CS-DM2.
- Classificação (ODM3): prever a patologia predominante de cada episódio, usando como baseline de referência a previsão constante da classe maioritária (DMH, 61,5% de exatidão); dada a inviabilidade da validação cruzada estratificada em 5 folds com 6 classes e amostra pequena, deve adotar-se uma estratégia de validação alternativa (e.g., leave- one-out), conforme os critérios CS-DM3.
