# Deployment AASE (Streamlit + DuckDB + ETL) — Plano de implementação

> **Para agentes:** SUB-SKILL OBRIGATÓRIA: usar superpowers:subagent-driven-development (recomendado) ou superpowers:executing-plans para implementar este plano tarefa a tarefa. Os passos usam checkboxes (`- [ ]`).
>
> **NUNCA fazer `git commit` nem `git add`** (regra do utilizador). No fim de cada tarefa, o passo "Checkpoint" só corre os testes e lista os ficheiros alterados para o utilizador rever.

**Objetivo:** construir o sistema de BI do Projeto 2. Um ETL em Python lê os CSV brutos, limpa, calcula features, pontua com os modelos congelados e calcula previsões OOF, e carrega tudo num DuckDB em estrela. Uma app Streamlit multipágina com Plotly serve KPIs, a ficha de episódio, um simulador, o upload de um episódio novo, model cards, monitorização e o percurso CRISP-DM.

**Arquitetura:** o pacote `etl` é a fonte única das regras de limpeza, das features e da pontuação. A app importa o `etl` para a inferência ao vivo e para o ETL incremental. O DuckDB é aberto por uma única ligação de leitura/escrita, partilhada na app (`st.cache_resource`), porque o DuckDB não aceita uma ligação de leitura e outra de escrita ao mesmo ficheiro no mesmo processo.

**Stack:** Python 3.12 (`.venv`), scikit-learn 1.9.1 (fixo), DuckDB, pandas, Streamlit 1.68 (`st.navigation`/`st.Page`), Plotly 6.9, pytest e `streamlit.testing.v1.AppTest`.

**Desenho:** `06_deployment/design_deployment.md`. Ler antes de cada tarefa: §6 (esquema), §7 (páginas) e §8 (avisos).

## Restrições globais

- Correr tudo a partir de `06_deployment/`: `cd 06_deployment && ../.venv/bin/python -m pytest -q tests`. Os imports são `from etl import …` e `from app.lib import …`, com `06_deployment/` no `sys.path` (`tests/conftest.py` e `app/Inicio.py` acrescentam-no).
- `scikit-learn==1.9.1`. Acrescentar ao `requirements.txt` da raiz: `duckdb`, `pandas`, `streamlit==1.68.*`, `plotly==6.9.*` (fixar as versões instaladas com `pip freeze`).
- Os artefactos das Fases 3, 4 e 5 (`03_data_preparation/`, `04_modeling/`, `05_evaluation/`) **só são lidos, nunca escritos**.
- Limiares: SpO₂ ∈ [50,100], FC ∈ [50,350], perfusão ∈ [0,20], hora ∈ [0,23]; dessaturação = SpO₂ < 90; carga = Σ(90 − SpO₂) para SpO₂ < 90.
- Paleta (`app/lib/charts.py`, igual ao `C` do EDA): blue `#2a78d6`, orange `#eb6834`, teal `#1baf7a`, yellow `#eda100`, red `#d03b3b`, grey `#8996ae`, bg `#f4f7fc`, surf `#ffffff`, text `#0d1219`, text2 `#4a5568`.
- Toda a interface em português de Portugal, com acentos. Os avisos dos modelos usam os textos exatos de `design_deployment.md` §8.
- Nenhuma previsão aparece sem o aviso do modelo. Comparações "previsto vs. real" usam sempre `tipo = 'oof'`.
- O ficheiro `06_deployment/dw/aase.duckdb` vai para o `.gitignore`. O caminho da BD pode ser alterado com a variável de ambiente `AASE_DB`.

## Foco da revisão

1. **CSV carregado com outro formato** (separador `;`, colunas em falta, datas `DD/MM/YYYY`, IDs com espaços): é aceite se o formato do bruto o permitir (as datas e os IDs são normalizados como na DP). Caso contrário, a página mostra um erro claro e o DW não é alterado. Testes: Tarefa 6.
2. **Upload de um episódio cujo código já existe no DW:** é recusado com mensagem, sem duplicar. Teste: Tarefa 6.
3. **Episódio novo com menos de 24h de SpO₂ válida** (não elegível para LOS/hurdle): entra no DW com os modelos do episódio completo, e a ficha mostra "sem previsão: critério de elegibilidade não cumprido". Teste: Tarefa 6.
4. **Filtros do Início que deixam zero episódios:** os KPIs mostram "—" e os gráficos um estado vazio, sem exceção nem divisão por zero. Teste: Tarefa 7.
5. **Consola SQL com escrita** (`DELETE`, `DROP`, `INSERT`, várias instruções com `;`): é recusada antes de executar. Teste: Tarefa 10.

---

### Tarefa 1: Ambiente, extração e limpeza

**Ficheiros:**
- Criar: `06_deployment/etl/__init__.py`, `etl/extract.py`, `etl/transform.py`, `06_deployment/tests/conftest.py`, `tests/test_transform_limpeza.py`
- Alterar: `requirements.txt` (raiz) e `.gitignore` (raiz: `06_deployment/dw/*.duckdb`, `06_deployment/dw/*.wal`)

**Interfaces:**
- Produz `etl/extract.py`:
  - `ler_sinais(path) -> list[dict]` e `ler_patologias(path) -> list[dict]`. Lêem o CSV como texto, sem converter, e já aplicam `norm_ep` ao `episodio`.
  - Aceitam `path` como `Path` ou como objeto de ficheiro (para o upload).
  - Detetam o separador (`,` ou `;`) com `csv.Sniffer`.
- Produz `etl/transform.py`: `safe_float`, `norm_ep`, `MAPA_PAT`, `norm_pat`, `parse_data` (cópia literal das células 4 e 6 de `03_data_preparation/data_preparation.ipynb`).
- Produz `etl/transform.py`: `validar_registos(sv: list[dict]) -> tuple[list[dict], list[dict]]` com a regra da célula 10. Cada registo inválido recebe `motivo` (texto, motivos separados por `; `, com os rótulos da célula 10: `"SpO₂ fora [50,100]"`, `"FC fora [50,350]"`, `"Perfusão fora [0,20]"`, `"Hora inválida"`).
- Produz `tests/conftest.py`:
  - Acrescenta `06_deployment/` ao `sys.path`.
  - Define as constantes `RAIZ`, `DADOS_BRUTOS`, `DP`, `MODELOS` e as *fixtures* `sinais_brutos`, `patologias_brutas` (scope `session`).

- [ ] **Passo 1: instalar dependências.** `../.venv/bin/pip install duckdb pandas`. Confirmar `streamlit` 1.68 e `plotly` 6.9 já instalados. Acrescentar as 4 linhas ao `requirements.txt`.
- [ ] **Passo 2: escrever os testes que falham** em `tests/test_transform_limpeza.py`:
  - `test_contagens_brutas`: `len(sinais_brutos) == 9857`, `len(patologias_brutas) == 696`, `len({r["episodio"] for r in sinais_brutos}) == 47`.
  - `test_validos_invalidos`: `validar_registos` devolve 9615 válidos e 242 inválidos, e todos os inválidos têm `motivo != ""`.
  - `test_norm`: `norm_ep(" ep 016") == "EP016"`, `norm_pat("DMH") == "Doença das Membranas Hialinas"`, `parse_data("2024-31-01") == date(2024,1,31)`, `parse_data("30/01/2024") == date(2024,1,30)`.
  - `test_separador_ponto_e_virgula`: `ler_sinais(io.StringIO("episodio;data;hora;sat_o2;puls_rate;perfusion\nep 1;2024-01-30;9;93.5;158;0.9\n"))[0]["episodio"] == "EP1"`.
- [ ] **Passo 3:** `cd 06_deployment && ../.venv/bin/python -m pytest -q tests/test_transform_limpeza.py`. Esperado: FAIL (módulo não existe).
- [ ] **Passo 4: implementar** `extract.py` e `transform.py` como descrito nas Interfaces.
- [ ] **Passo 5:** mesmo comando. Esperado: PASS.
- [ ] **Checkpoint (sem commit):** `git status --short` e mostrar a lista ao utilizador.

### Tarefa 2: Features (episódio completo e primeiras 24h) com paridade

**Ficheiros:**
- Alterar: `etl/transform.py`
- Testes: `tests/test_features_paridade.py`

**Interfaces:**
- Produz `features_episodio(sv: list[dict], pat: list[dict]) -> list[dict]`.
  - Porta as células 10, 14 e 16 da DP: features sobre os válidos da célula 10, `duracao_dias`, `pat_predominante` (empate desfeito pela ordem alfabética, `None` se não houver patologia).
  - Colunas e arredondamentos iguais aos de `dataset_final.csv`, sem `pat_label`.
- Produz `deduplicar(sv: list[dict]) -> list[dict]` (células 6 e 8: timestamps duplicados consolidados pela mediana).
- Produz `features_24h(sv: list[dict]) -> list[dict]`.
  - Porta as células 23 e 26: janela das 24h ancorada no 1.º timestamp válido; `stats_spo2`/`stats_all`.
  - Elegibilidade: ≥ 5 SpO₂ válidas na janela e ≥ 3 no futuro.
  - Uma linha por episódio elegível, com todas as colunas de `dataset_los_24h.csv` mais `carga_dessaturacao_futura`, `n_registos_futuro` e `n_spo2_futuro_validos` (as de `dataset_regressao_24h.csv`).
  - Em episódios não elegíveis devolve nada para esse episódio. Expõe ainda `motivo_inelegivel_24h(sv_ep: list[dict]) -> str | None`.
- `FEATS_EPISODIO_6 = ["sat_o2_mean","sat_o2_min","sat_o2_std","desat_pct","puls_rate_mean","perfusion_mean"]` (ordem dos `.json` de classificação e clustering).

- [ ] **Passo 1: escrever os testes que falham:**
  - `test_paridade_dataset_final`: para os 47 episódios, cada coluna numérica de `dataset_final.csv` (exceto `pat_label`) difere no máximo 1e-3 do ETL, e `pat_predominante` é igual (vazio ↔ `None`).
  - `test_paridade_los_24h`: o conjunto de episódios é igual ao de `dataset_los_24h.csv` (40) e todas as colunas diferem no máximo 1e-3.
  - `test_paridade_regressao_24h`: `carga_dessaturacao_futura` coincide com `dataset_regressao_24h.csv` (diferença no máximo 1e-3).
  - `test_inelegivel_motivo`: um episódio sintético com 4 horas de dados devolve um `motivo_inelegivel_24h` não vazio e não aparece em `features_24h`.
- [ ] **Passo 2:** correr. Esperado: FAIL.
- [ ] **Passo 3: implementar** a porta das células indicadas. Copiar a lógica: a paridade com tolerância 1e-3 é o contrato.
- [ ] **Passo 4:** correr. Esperado: PASS.
- [ ] **Checkpoint (sem commit).**

### Tarefa 3: Registo de modelos e pontuação dos modelos congelados

**Ficheiros:**
- Criar: `etl/modelos.py` e `etl/score.py`
- Testes: `tests/test_score.py`

**Interfaces:**
- Produz `etl/modelos.py`:
  - `@dataclass ModeloInfo(id: str, estimador, meta: dict, features: list[str], grao: Literal["episodio","24h"], aprovado: bool, aviso: str)`.
  - `carregar_modelos(pasta: Path) -> dict[str, ModeloInfo]`:
    - lê os 8 pares `.joblib`/`.json`;
    - os campos `features`, `centroides`, `regras` e `agrupamento` que venham como texto são convertidos com `ast.literal_eval`;
    - `grao = "24h"` para `reg_los_rf`, `reg_hurdle_parte1_logreg` e `reg_ridge_log1p`, `"episodio"` para os restantes;
    - `aprovado = True` só para `clu_kmeans_k2`, `cls_C_knn5`, `cls_D_rf` e `cls_D_arvore`;
    - `aviso` = texto de `design_deployment.md` §8 (dicionário `AVISOS` neste módulo, a fonte única dos avisos).
- Produz `etl/modelos.py`: `agrupar(patologia: str | None, formulacao: Literal["A","C","D"]) -> str | None`. `RESP = {"Displasia Broncopulmonar","Doença das Membranas Hialinas"}`. C → `Respiratória`/`Icterícia`/`Outras`; D → `Respiratória`/`Não respiratória`; A → a própria patologia.
- Produz `etl/score.py`: `prever_um(m: ModeloInfo, x: dict) -> dict`, com o resultado `{"valor_previsto": str, "valor_num": float | None, "score": float | None}`.
  - Monta `X` com `m.features` por esta ordem (os modelos `cls_D_*` não têm nomes de colunas).
  - `clu_kmeans_k2` → `valor_previsto` = `meta["mapa_cluster_perfil"][str(label)]`, `score` = None.
  - Classificadores → classe e `score` = max `predict_proba`.
  - `reg_los_rf` e `reg_ridge_log1p` → `valor_num` = `max(pred, 0)`, `valor_previsto` = f"{pred:.1f}".
  - `reg_hurdle_parte1_logreg` → `score` = P(classe 1), `valor_previsto` = `"Sim"` se ≥ 0,5, senão `"Não"`.
- Produz `etl/score.py`: `pontuar(modelos, feats_ep: list[dict], feats_24h: list[dict]) -> list[dict]`. Devolve linhas `{"episodio", "modelo_id", "tipo": "congelado", "valor_previsto", "valor_num", "score"}`. Cada modelo usa a lista do seu `grao`.

- [ ] **Passo 1: escrever os testes que falham:**
  - `test_carrega_8_modelos`: 8 modelos; `carregar_modelos(...)["reg_los_rf"].features` é `list` com 16 elementos.
  - `test_paridade_previsoes`: para cada modelo, `pontuar` com as features do ETL dá o mesmo `valor_previsto` que `prever_um` com as linhas de `dataset_final.csv`/`dataset_los_24h.csv` (e os `valor_num` diferem no máximo 1e-6).
  - `test_kmeans_perfis`: há 36 episódios `"Perfil estável"` e 11 `"Perfil com dessaturações"` (`avaliacao_resultados.md` §1).
  - `test_agrupar`: `agrupar("Icterícia Neonatal","C") == "Icterícia"`, `agrupar("Anemia","D") == "Não respiratória"`, `agrupar(None,"C") is None`.
- [ ] **Passo 2:** correr. Esperado: FAIL.
- [ ] **Passo 3: implementar.**
- [ ] **Passo 4:** correr. Esperado: PASS.
- [ ] **Checkpoint (sem commit).**

### Tarefa 4: Previsões out-of-fold (OOF)

**Ficheiros:**
- Criar: `etl/oof.py`
- Testes: `tests/test_oof.py`

**Interfaces:**
- Produz `previsoes_oof(modelos, feats_ep, feats_24h) -> list[dict]`. As linhas têm o mesmo formato de `pontuar`, com `tipo: "oof"`. Usa `sklearn.base.clone(m.estimador)` e `cross_val_predict`. Só considera episódios com alvo. Configuração (igual à da Fase 4, uma repetição):

| Modelo | Alvo | CV |
|---|---|---|
| `cls_A_knn5` | `pat_predominante` | `LeaveOneOut()` |
| `cls_C_knn5`, `cls_D_rf`, `cls_D_arvore` | `agrupar(pat, "C"/"D")` | `StratifiedKFold(5, shuffle=True, random_state=42)`, `method="predict_proba"` |
| `reg_los_rf` | `los_dias` | `StratifiedKFold(5, shuffle=True, random_state=42).split(X, np.digitize(y, np.quantile(y,[1/3,2/3])))`, previsão com `clip` a ≥ 0 |
| `reg_hurdle_parte1_logreg` | `carga_dessaturacao_futura > 0` | `StratifiedKFold(5, shuffle=True, random_state=42)` sobre o alvo binário, `predict_proba[:,1]` |
| `reg_ridge_log1p` | `carga_dessaturacao_futura` | estratificado por `carga > 0`, com `clip` a ≥ 0 |
| `clu_kmeans_k2` | — | sem OOF (não supervisionado) |

- Produz `metricas_oof(linhas_oof, reais: dict[str, dict]) -> dict[str, dict]`: acc/bac/kappa nos classificadores, MAE/R² nas regressões, AUC no hurdle. Usado pelos model cards.

- [ ] **Passo 1: escrever os testes que falham:**
  - `test_oof_cls_A_deterministico`: a `acc` OOF de `cls_A_knn5` é igual a 0,641 (±0,001) e a `bac` a 0,2073 (±0,001). O LOO é determinístico e tem de reproduzir o `.json`.
  - `test_oof_los_proximo`: o MAE OOF de `reg_los_rf` fica em 6,30 ± 1,0.
  - `test_oof_hurdle_proximo`: a AUC fica em 0,643 ± 0,10.
  - `test_oof_nao_altera_congelado`: depois de `previsoes_oof`, `modelos["cls_D_rf"].estimador.predict(X)` continua igual ao de antes (o `clone` não contamina).
  - `test_oof_so_com_alvo`: nenhuma linha OOF de classificação para os 8 episódios sem patologia.
- [ ] **Passo 2:** correr. Esperado: FAIL.
- [ ] **Passo 3: implementar.**
- [ ] **Passo 4:** correr. Esperado: PASS.
- [ ] **Checkpoint (sem commit).**

### Tarefa 5: Esquema em estrela, carga e `run_etl`

**Ficheiros:**
- Criar: `etl/schema.sql`, `etl/load.py`, `etl/run_etl.py`
- Testes: `tests/test_dw.py`

**Interfaces:**
- `schema.sql`: as tabelas do §6 do desenho, mais `etl_execucao(execucao_id INTEGER, inicio TIMESTAMP, fim TIMESTAMP, tipo VARCHAR /* 'completo'|'incremental' */, n_episodios INTEGER, n_registos INTEGER)`.
  - Chaves: `dim_episodio.episodio_key` = código (VARCHAR, PK); `dim_tempo.tempo_key` = `YYYYMMDDHH` (INTEGER); `dim_patologia.patologia_key` = nome normalizado; `dim_modelo.modelo_key` = id.
  - `fact_sinais_hora` guarda todos os 9 857 registos brutos com `valido` e `motivo_invalido`. Os registos sem timestamp válido ficam com `tempo_key` NULL.
  - `dim_tempo.turno`: manhã 8–15, tarde 16–23, noite 0–7.
  - `dim_episodio`: `mes_admissao`, `duracao_dias`, `origem` (`base`/`demo`), `perfil` (do `clu_kmeans_k2` congelado), `pat_predominante`, `grupo_C`, `grupo_D`, `los_dias` (NULL se não for elegível), `motivo_inelegivel_24h`, `nota` (VARCHAR, ex.: "réplica de EPxxx").
  - `fact_episodio`: as features do episódio completo e das 24h (colunas das 24h com prefixo `j24_`).
  - `fact_predicao`: o §6 do desenho; `in_sample = (tipo == 'congelado' and origem == 'base')`.
- Produz `etl/load.py`:
  - `construir_dw(con: duckdb.DuckDBPyConnection, sinais_path, patologias_path, modelos_dir) -> dict`: faz *drop* e *create* (idempotente), carrega tudo, regista em `etl_execucao` e devolve `{"n_episodios": 47, "n_registos": 9857, ...}`.
  - `abrir(db_path: Path | None = None) -> duckdb.DuckDBPyConnection`: usa `AASE_DB` ou `06_deployment/dw/aase.duckdb` e cria a pasta se for preciso.
- Produz `etl/run_etl.py`: `python -m etl.run_etl [--db PATH] [--episodio CSV ...]`. Sem `--episodio` corre o ETL completo; com `--episodio` chama `adicionar_episodio` (Tarefa 6). Imprime o resumo.
- Fixture em `conftest.py`: `dw` (scope `session`) constrói a BD num `tmp_path_factory` e devolve a ligação.

- [ ] **Passo 1: escrever os testes que falham:**
  - `test_contagens_dw`: `fact_sinais_hora` = 9857 linhas, das quais 9615 com `valido`; `fact_patologia_dia` = 696; `dim_episodio` = 47.
  - `test_sem_orfaos`: todos os `episodio_key`, `tempo_key` (não nulos), `patologia_key` e `modelo_key` dos factos existem nas dimensões.
  - `test_idempotente`: `construir_dw` duas vezes na mesma ligação dá as mesmas contagens.
  - `test_predicoes`: `fact_predicao` tem `tipo='congelado'` para os 8 modelos e `tipo='oof'` para 7 (todos menos o `clu_kmeans_k2`).
  - `test_kpi_sql`: `SELECT avg(dessaturacao::INT) FROM fact_sinais_hora WHERE valido` dá ≈ 119/9615 (±1e-4).
- [ ] **Passo 2:** correr. Esperado: FAIL.
- [ ] **Passo 3: implementar.** Correr `python -m etl.run_etl` e confirmar que é criado `dw/aase.duckdb`.
- [ ] **Passo 4:** correr os testes. Esperado: PASS.
- [ ] **Checkpoint (sem commit).**

### Tarefa 6: ETL incremental e episódio de demonstração

**Ficheiros:**
- Criar: `etl/incremental.py`, `06_deployment/dados_demo/gerar_demo.py` (gera `dados_demo/EPN01.csv`)
- Testes: `tests/test_incremental.py`

**Interfaces:**
- Produz `adicionar_episodio(con, sinais_csv, modelos_dir, patologias_csv=None, origem="demo") -> dict`, que devolve `{"episodio": str, "n_registos": int, "n_validos": int, "elegivel_24h": bool, "motivo": str | None}`.
  - Valida o cabeçalho (`episodio,data,hora,sat_o2,puls_rate,perfusion`).
  - Exige um só episódio por ficheiro.
  - Recusa um código que já exista em `dim_episodio`.
  - Corre a limpeza, as features e `pontuar` só com esse episódio (sem OOF) e insere-o numa transação: `BEGIN`/`COMMIT`, com `ROLLBACK` em caso de erro.
  - Regista `etl_execucao(tipo='incremental')`.
  - Os erros levantam `ErroEpisodio(mensagem_pt: str)`.
- Produz `gerar_demo.py --origem EPxxx --codigo EPN01 --seed 7`: copia os sinais brutos do episódio de origem e muda o código. Acrescenta ruído gaussiano (SpO₂ σ = 0,3 com clip a [50,100]; FC σ = 1,0; perfusão σ = 0,02 com clip a ≥ 0) e desloca as datas para maio de 2024.
  - **Origem:** escolher um episódio `base` com `perfil = "Perfil com dessaturações"` e que seja elegível para as 24h.
  - Fixar a origem escolhida no `--origem` por defeito e no cabeçalho do CSV gerado (comentário no `README`).
  - Na app aparece como "Episódio de demonstração (réplica de EPxxx)". A origem é guardada em `dim_episodio.nota`.

- [ ] **Passo 1: escrever os testes que falham** (cada teste usa uma BD nova em `tmp_path`):
  - `test_adiciona_demo`: depois de `adicionar_episodio(EPN01.csv)`, `dim_episodio` tem 48 linhas e `EPN01` tem `origem='demo'`. Há 8 previsões `congelado` com `in_sample = false` e 0 previsões `oof`. O perfil é `"Perfil com dessaturações"`.
  - `test_recusa_duplicado`: a segunda chamada levanta `ErroEpisodio` e as contagens não mudam.
  - `test_recusa_formato`: um CSV sem a coluna `perfusion` levanta `ErroEpisodio` e as contagens não mudam. Um CSV com dois episódios também.
  - `test_inelegivel_24h`: um episódio com 4 horas entra, com `elegivel_24h = False`, um `motivo` não vazio, os 5 modelos do episódio pontuados e nenhum modelo das 24h.
  - `test_datas_ddmmyyyy`: um CSV com datas `30/05/2024` é aceite.
- [ ] **Passo 2:** correr. Esperado: FAIL.
- [ ] **Passo 3: implementar** `incremental.py` e `gerar_demo.py`. Gerar o `EPN01.csv`.
- [ ] **Passo 4:** correr. Esperado: PASS.
- [ ] **Checkpoint (sem commit).**

### Tarefa 7: Base da app, Início (KPIs) e Episódios

**Ficheiros:**
- Criar: `app/__init__.py`, `app/Inicio.py` (entrada; define `st.navigation`), `app/lib/__init__.py`, `app/lib/db.py`, `app/lib/kpis.py`, `app/lib/charts.py`, `app/lib/ui.py`, `app/paginas/inicio.py`, `app/paginas/episodios.py`, `.streamlit/config.toml` (tema com a paleta)
- Testes: `tests/test_kpis.py`, `tests/test_app_smoke.py`

**Interfaces:**
- `app/Inicio.py`: `st.set_page_config(layout="wide", page_title="NeoData · Neonatologia")` e `st.navigation` com as secções `{"Serviço": [Início, Episódios, Ficha do episódio, Simulador, Novo episódio], "Modelos": [Model cards, Monitorização], "Como foi construído": [CRISP-DM e resultados, Arquitetura e DW]}`. As páginas das tarefas seguintes começam como *stubs* com `st.info("Em construção")`. Se a BD não existir, constrói-a com `construir_dw` (com `st.spinner`).
- `app/lib/db.py`: `ligacao() -> DuckDBPyConnection` (`@st.cache_resource`, chama `etl.load.abrir`) e `consulta(sql: str, params: list | None = None) -> pd.DataFrame` (sem cache, porque o DW muda com os uploads).
- `app/lib/kpis.py`: `@dataclass Filtros(meses: list[int] | None = None, perfis: list[str] | None = None, grupos_C: list[str] | None = None)`.
  - `kpis_servico(con, f: Filtros) -> dict[str, float | None]` com as chaves `n_episodios`, `los_mediana_dias` (real), `pct_horas_dessaturacao`, `pct_perfil_dessaturacoes`, `pct_registos_validos`, `pct_previsto_respiratorio` (`cls_D_rf` congelado).
  - Com zero episódios, tudo é `None` exceto `n_episodios = 0`.
  - O SQL é parametrizado, sem f-strings com valores do utilizador.
- `app/lib/charts.py`: `C` (paleta), `tema(fig) -> fig` e funções que devolvem `go.Figure`: `barras_perfil_grupo(df)`, `dessat_por_hora(df)`, `serie_sinais(df, episodio)` (SpO₂/FC/perfusão em 3 subplots com eixo partilhado e banda < 90% a vermelho), `figura_vazia(msg)`.
- `app/lib/ui.py`: `selo(modelo_id)` (mostra o aviso com `st.warning` nos modelos não aprovados e com `st.caption` nos aprovados) e `kpi(label, valor, fmt)` (mostra "—" quando o valor é None).
- Página Início: filtros na sidebar, 5 ou 6 `st.metric`, `barras_perfil_grupo`, `dessat_por_hora` e a tabela "episódios no perfil com dessaturações". Só aparecem dados reais e modelos aprovados (design §7.1).
- Página Episódios: `st.dataframe` com seleção de linha (`on_select="rerun"`, `selection_mode="single-row"`) e colunas episódio, origem, duração, perfil, grupo real, grupo OOF, LOS real e LOS OOF. A linha selecionada guarda `st.session_state["episodio"]` e abre a ficha com `st.switch_page`.

- [ ] **Passo 1: escrever os testes que falham:**
  - `test_kpis_totais`: com `Filtros()`, `n_episodios == 47`, `pct_horas_dessaturacao` ≈ 119/9615×100 (±0,01) e `pct_perfil_dessaturacoes` ≈ 11/47×100.
  - `test_kpis_vazio`: com `Filtros(meses=[12])`, `n_episodios == 0` e as restantes chaves são `None`.
  - `test_app_smoke`: `AppTest.from_file("app/Inicio.py", default_timeout=60)` com `AASE_DB` a apontar para a BD da fixture; `at.run()` corre sem exceção. Para cada página, `at.switch_page(...)` e `run()` correm sem exceção (este teste cresce nas tarefas seguintes).
- [ ] **Passo 2:** correr. Esperado: FAIL.
- [ ] **Passo 3: implementar.**
- [ ] **Passo 4:** correr. Esperado: PASS. Correr também `../.venv/bin/streamlit run app/Inicio.py` e abrir o Início e os Episódios no browser, para confirmar visualmente.
- [ ] **Checkpoint (sem commit).**

### Tarefa 8: Ficha do episódio e Simulador

**Ficheiros:**
- Criar: `app/paginas/ficha.py`, `app/paginas/simulador.py`, `app/lib/inferencia.py`
- Testes: `tests/test_inferencia.py`; o smoke test é estendido

**Interfaces:**
- `app/lib/inferencia.py`: `modelos() -> dict[str, ModeloInfo]` (`@st.cache_resource`, chama `carregar_modelos`) e `prever_tudo(mods, x_ep: dict, x_24h: dict | None) -> dict[str, dict]`, que chama `etl.score.prever_um` para cada modelo do grão disponível.
- Ficha:
  - Seletor de episódio (por defeito `st.session_state["episodio"]`).
  - Cabeçalho com a origem (e o selo "Episódio de demonstração (réplica de …)" quando `origem='demo'`).
  - `serie_sinais` e um gráfico de patologias por dia (faixas tipo Gantt).
  - Um cartão por modelo: previsão congelada marcada "em treino" quando `in_sample`, previsão OOF ao lado, `score` e `selo(modelo_id)`. A LOS e o `cls_A` levam o selo "experimental / desempenho fraco".
  - SHAP: se o episódio existir em `05_evaluation/shap_por_episodio.csv`, gráfico de barras horizontais das contribuições.
  - Os modelos das 24h, em episódios não elegíveis, mostram "Sem previsão: {motivo}".
- Simulador:
  - Seletor "partir de" (um episódio ou um dos 2 centroides do `clu_kmeans_k2`).
  - Um `st.slider` por feature das 6 do episódio, com o intervalo [min, max] do treino.
  - Expander "Primeiras 24h" com as 16 features (iniciadas no episódio escolhido se for elegível; senão, na mediana do treino).
  - Resultados ao vivo com `prever_tudo`, sempre com o `selo`.
  - Explicação: a regra da árvore `cls_D_arvore` que se aplica (de `meta["regras"]`), destacando "SpO₂ mín. ≤ 94%" quando for o caso.

- [ ] **Passo 1: escrever os testes que falham:**
  - `test_prever_tudo_centroide`: `prever_tudo` sobre o centroide "Perfil estável" (`meta["centroides"]`) dá `clu_kmeans_k2 == "Perfil estável"`, e sobre o outro centroide dá `"Perfil com dessaturações"`.
  - `test_prever_tudo_sem_24h`: com `x_24h=None`, o resultado não tem chaves dos modelos das 24h.
  - Smoke: a ficha abre com `session_state["episodio"]="EP001"` e com um episódio sem patologia (EP007) sem exceções; o simulador abre e `at.slider[0].set_value(...).run()` não dá exceção.
- [ ] **Passo 2:** correr. Esperado: FAIL.
- [ ] **Passo 3: implementar.**
- [ ] **Passo 4:** correr. Esperado: PASS. Confirmar visualmente no browser.
- [ ] **Checkpoint (sem commit).**

### Tarefa 9: Novo episódio, Model cards e Monitorização

**Ficheiros:**
- Criar: `app/paginas/novo_episodio.py`, `app/paginas/model_cards.py`, `app/paginas/monitorizacao.py`, `app/lib/monitor.py`
- Testes: `tests/test_monitor.py`; o smoke test é estendido

**Interfaces:**
- Novo episódio:
  - `st.file_uploader` (CSV dos sinais e, opcionalmente, CSV das patologias) e um botão "Usar episódio de demonstração (EPN01)", que lê `dados_demo/EPN01.csv`.
  - Pré-visualização das primeiras linhas, depois `adicionar_episodio`. Com `ErroEpisodio`: `st.error(mensagem_pt)`. Com sucesso: `st.success`, um resumo (registos, válidos, elegível 24h) e um botão "Abrir ficha".
  - Botão "Repor DW" (com confirmação) que volta a correr `construir_dw`, para repetir a demo.
- Model cards: um `st.tabs` por modelo, gerado a partir de `dim_modelo` e de `metricas_oof`. Mostra uso previsto, ODM/ON, algoritmo, features, `n_treino`, validação, métricas do `.json` vs. métricas OOF, estado (aprovado / experimental / não aprovado) e aviso. Nos classificadores, inclui a matriz de confusão OOF (heatmap Plotly).
- `app/lib/monitor.py`: `drift_episodio(con, episodio: str) -> pd.DataFrame` com as colunas `feature, valor, min_treino, max_treino, percentil, fora_intervalo`. O treino são os episódios `origem='base'`; o percentil é calculado pela posição na distribuição do treino.
- Monitorização: tabela `etl_execucao`, contagem de previsões por modelo e tipo, e, para cada episódio `demo`, a tabela de `drift_episodio` com as features fora do intervalo a vermelho.

- [ ] **Passo 1: escrever os testes que falham:**
  - `test_drift_base_dentro`: num episódio `base`, todas as linhas têm `fora_intervalo == False`.
  - `test_drift_extremo`: num episódio com `sat_o2_min = 60` (inserido em `fact_episodio` num DW temporário), `fora_intervalo` é `True` nessa feature.
  - Smoke: o Novo episódio carrega o EPN01 pelo botão e a página mostra o `st.success`; ao repetir, mostra o `st.error` com "já existe". Os model cards e a Monitorização abrem sem exceções.
- [ ] **Passo 2:** correr. Esperado: FAIL.
- [ ] **Passo 3: implementar.**
- [ ] **Passo 4:** correr. Esperado: PASS. Confirmar visualmente o fluxo da demo: carregar o EPN01 → ficha → monitorização.
- [ ] **Checkpoint (sem commit).**

### Tarefa 10: Como foi construído, Arquitetura/DW e README

**Ficheiros:**
- Criar: `app/paginas/crisp_dm.py`, `app/paginas/arquitetura.py`, `app/lib/sql_seguro.py`, `06_deployment/README.md`
- Testes: `tests/test_sql_seguro.py`; o smoke test fica completo

**Interfaces:**
- CRISP-DM e resultados, em `st.tabs` por fase:
  - **BU:** ON1 a ON3 e critérios de sucesso.
  - **DU:** qualidade dos dados (válidos/inválidos por motivo, a partir de `fact_sinais_hora`), distribuições de SpO₂/FC/perfusão e dessaturações por hora.
  - **DP:** funil 9 857 → 9 615 → 47 episódios → 40 elegíveis para as 24h.
  - **Modeling:**
    - silhueta por k = 2…6, calculada ao vivo com `KMeans(k, n_init=20, random_state=12345)` sobre as 6 features escalonadas;
    - centroides (radar ou barras);
    - comparação de métodos com as métricas dos `.json`.
  - **Evaluation:**
    - LOS real vs. OOF (scatter com a diagonal e a linha da mediana);
    - matrizes de confusão OOF;
    - a tabela "ON → atingido?" de `05_evaluation/avaliacao_resultados.md`;
    - galeria `st.image` das 19 PNG de `05_evaluation/figuras/`, com legenda.
- `app/lib/sql_seguro.py`: `validar_sql(sql: str) -> str | None` devolve uma mensagem de erro em PT, ou `None` se o SQL for aceite. Só aceita uma única instrução que comece por `SELECT`, `WITH`, `DESCRIBE`, `SHOW` ou `SUMMARIZE`, sem `;` intermédio e sem as palavras `INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|ATTACH|COPY|EXPORT|INSTALL|LOAD|PRAGMA|SET|CALL` (*case-insensitive*, como palavras inteiras).
- Arquitetura e DW:
  - diagrama da arquitetura (Graphviz com `st.graphviz_chart`);
  - esquema em estrela (`st.graphviz_chart`);
  - dicionário de dados (`DESCRIBE` de cada tabela);
  - consola SQL com 4 consultas de exemplo num `st.selectbox` (KPI de dessaturação por turno, previsões OOF vs. reais, episódios por perfil × grupo, histórico do ETL), usando `validar_sql` antes de `consulta`.
- README: como instalar, como correr o ETL (`python -m etl.run_etl`), a app (`streamlit run app/Inicio.py`) e os testes, o guião da demo em 6 passos (Início → Episódios → Ficha → Simulador → Novo episódio EPN01 → Monitorização/Model cards) e a regra "não versionar `dw/`".

- [ ] **Passo 1: escrever os testes que falham:**
  - `test_sql_aceita`: `validar_sql("SELECT * FROM dim_episodio") is None` e `validar_sql("with a as (select 1) select * from a") is None`.
  - `test_sql_recusa`: `"DROP TABLE dim_episodio"`, `"select 1; delete from dim_episodio"`, `"DELETE FROM fact_predicao"`, `"ATTACH 'x.db'"` e `"COPY dim_episodio TO 'x.csv'"` devolvem uma string não vazia.
  - Smoke: as 9 páginas abrem sem exceções.
- [ ] **Passo 2:** correr. Esperado: FAIL.
- [ ] **Passo 3: implementar.**
- [ ] **Passo 4:** correr a suite completa `cd 06_deployment && ../.venv/bin/python -m pytest -q tests` e a suite antiga `../.venv/bin/python -m pytest -q ../tests`. Esperado: tudo PASS.
- [ ] **Passo 5:** ensaio da demo do início ao fim no browser (o guião do README) e cronometrar: cada página deve carregar em menos de 3 s depois de o DW existir.
- [ ] **Checkpoint final (sem commit):** `git status --short`, mostrar ao utilizador a lista de ficheiros novos e a nota "commits ficam a teu cargo".
