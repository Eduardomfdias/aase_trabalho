-- Esquema em estrela do DW AASE (design_deployment.md §6)
DROP TABLE IF EXISTS fact_predicao;
DROP TABLE IF EXISTS fact_episodio;
DROP TABLE IF EXISTS fact_patologia_dia;
DROP TABLE IF EXISTS fact_sinais_hora;
DROP TABLE IF EXISTS dim_modelo;
DROP TABLE IF EXISTS dim_patologia;
DROP TABLE IF EXISTS dim_tempo;
DROP TABLE IF EXISTS dim_episodio;
DROP TABLE IF EXISTS etl_execucao;

CREATE TABLE etl_execucao (
    execucao_id  INTEGER PRIMARY KEY,
    inicio       TIMESTAMP,
    fim          TIMESTAMP,
    tipo         VARCHAR,          -- 'completo' | 'incremental'
    n_episodios  INTEGER,
    n_registos   INTEGER,
    descricao    VARCHAR
);

-- Dimensões ---------------------------------------------------------------------
CREATE TABLE dim_episodio (
    episodio_key          VARCHAR PRIMARY KEY,   -- código pseudonimizado (EP001…)
    mes_admissao          INTEGER,
    data_admissao         DATE,
    duracao_dias          INTEGER,
    origem                VARCHAR,               -- 'base' | 'demo'
    perfil                VARCHAR,               -- clu_kmeans_k2 (congelado)
    pat_predominante      VARCHAR,
    grupo_C               VARCHAR,
    grupo_D               VARCHAR,
    los_dias              DOUBLE,                -- NULL se não for elegível para as 24h
    motivo_inelegivel_24h VARCHAR,
    nota                  VARCHAR
);

CREATE TABLE dim_tempo (
    tempo_key   INTEGER PRIMARY KEY,   -- YYYYMMDDHH
    data        DATE,
    hora        INTEGER,
    dia_semana  VARCHAR,
    mes         INTEGER,
    turno       VARCHAR                -- manhã 8–15 · tarde 16–23 · noite 0–7
);

CREATE TABLE dim_patologia (
    patologia_key VARCHAR PRIMARY KEY, -- nome normalizado (MAPA_PAT)
    grupo_C       VARCHAR,
    grupo_D       VARCHAR
);

CREATE TABLE dim_modelo (
    modelo_key   VARCHAR PRIMARY KEY,
    nome         VARCHAR,
    tarefa       VARCHAR,
    objetivo     VARCHAR,
    algoritmo    VARCHAR,
    grao         VARCHAR,              -- 'episodio' | '24h'
    features     VARCHAR,              -- JSON
    n_treino     INTEGER,
    validacao    VARCHAR,
    metricas_cv  VARCHAR,              -- JSON (Fase 4, Stratified 5-Fold × 10 / LOO)
    aprovado     BOOLEAN,
    aviso        VARCHAR,
    sklearn      VARCHAR,
    data_treino  VARCHAR,
    meta_json    VARCHAR
);

-- Factos ------------------------------------------------------------------------
CREATE TABLE fact_sinais_hora (
    registo_id        INTEGER,
    episodio_key      VARCHAR,
    tempo_key         INTEGER,         -- NULL se data/hora inválidas
    hora_internamento INTEGER,         -- horas desde o 1.º timestamp válido do episódio
    sat_o2            DOUBLE,
    puls_rate         DOUBLE,
    perfusion         DOUBLE,
    valido            BOOLEAN,
    motivo_invalido   VARCHAR,
    dessaturacao      BOOLEAN,
    carga_desat       DOUBLE
);

CREATE TABLE fact_patologia_dia (
    episodio_key  VARCHAR,
    data          DATE,
    patologia_key VARCHAR,
    patologia_original VARCHAR
);

CREATE TABLE fact_episodio (
    episodio_key       VARCHAR PRIMARY KEY,
    n_registos         INTEGER,
    sat_o2_mean DOUBLE, sat_o2_std DOUBLE, sat_o2_min DOUBLE, sat_o2_max DOUBLE,
    puls_rate_mean DOUBLE, puls_rate_std DOUBLE, puls_rate_min DOUBLE, puls_rate_max DOUBLE,
    perfusion_mean DOUBLE, perfusion_std DOUBLE, perfusion_min DOUBLE, perfusion_max DOUBLE,
    desat_count INTEGER, desat_pct DOUBLE, carga_dessaturacao DOUBLE,
    -- primeiras 24h (NULL se não for elegível)
    j24_n_registos_janela INTEGER, j24_n_spo2_validos INTEGER, j24_n_all_validos INTEGER,
    j24_sat_o2_mean DOUBLE, j24_sat_o2_std DOUBLE, j24_sat_o2_min DOUBLE, j24_sat_o2_max DOUBLE,
    j24_puls_rate_mean DOUBLE, j24_puls_rate_std DOUBLE, j24_puls_rate_min DOUBLE, j24_puls_rate_max DOUBLE,
    j24_perfusion_mean DOUBLE, j24_perfusion_std DOUBLE, j24_perfusion_min DOUBLE, j24_perfusion_max DOUBLE,
    j24_desat_count INTEGER, j24_desat_pct DOUBLE, j24_carga_desat_janela DOUBLE,
    j24_carga_dessaturacao_futura DOUBLE
);

CREATE TABLE fact_predicao (
    execucao_id    INTEGER,
    episodio_key   VARCHAR,
    modelo_key     VARCHAR,
    tipo           VARCHAR,           -- 'congelado' | 'oof'
    valor_previsto VARCHAR,
    valor_num      DOUBLE,
    score          DOUBLE,
    in_sample      BOOLEAN,
    data_pontuacao TIMESTAMP
);
