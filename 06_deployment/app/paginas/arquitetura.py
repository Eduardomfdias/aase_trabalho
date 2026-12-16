"""Arquitetura e DW — diagrama do sistema, esquema em estrela, dicionário e consola SQL."""
import duckdb
import streamlit as st

from app.lib.db import consulta, cursor
from app.lib.sql_seguro import consulta_leitura, validar_sql
from app.lib.ui import cabecalho

cabecalho("Arquitetura e Data Warehouse", "Pipeline ETL → DuckDB (esquema em estrela) → Streamlit")

st.subheader("Arquitetura do sistema", anchor=False)
with st.container(border=True, horizontal_alignment="center"):
    st.graphviz_chart("""
digraph {
  rankdir=TB; nodesep=0.35; ranksep=0.35; bgcolor="transparent"; node [shape=box, style="rounded,filled", fontname="Inter,Helvetica",
  fontsize=12, color="#d5dce6", fillcolor="#ffffff", fontcolor="#1e293b"]; edge [color="#94a3b8", fontname="Inter,Helvetica", fontsize=10];
  subgraph cluster_fontes { label="Fontes"; style=dashed; color="#cbd5e1"; fontname="Inter,Helvetica"; fontcolor="#64748b";
    sv [label="Sinais vitais por hora\\n(CSV, 9 857 registos)"]; pat [label="Patologias por dia\\n(CSV, 696 registos)"];
    up [label="Episódio novo\\n(upload na app)"]; }
  subgraph cluster_etl { label="ETL (pacote etl/)"; style=dashed; color="#7ca3cc"; fontname="Inter,Helvetica"; fontcolor="#4e739c";
    ext [label="extract\\nleitura + IDs"]; tr [label="transform\\nlimpeza + features\\n(paridade com a DP)"];
    sc [label="score\\nmodelos congelados"]; oof [label="oof\\nvalidação cruzada"]; ld [label="load\\nesquema em estrela"]; }
  mod [label="Modelos .joblib + .json\\n(Fase 4)", fillcolor="#fdf2ec", color="#e8a182"];
  dw [label="DuckDB\\ndw/aase.duckdb", shape=cylinder, fillcolor="#eaf5f0", color="#9bcab6"];
  app [label="Streamlit + Plotly\\nKPIs · ficha · simulador\\nmodel cards · monitorização", fillcolor="#edf3fa", color="#a9c4e0"];
  sv -> ext; pat -> ext; up -> ext [label="incremental"]; ext -> tr -> sc -> ld; tr -> oof -> ld;
  mod -> sc; mod -> oof [label="clone"]; ld -> dw; dw -> app [label="SQL"]; mod -> app [label="simulador\\n(ao vivo)"];
}""", width="content", alt="Arquitetura: CSV e uploads passam pelo ETL, que grava no DuckDB lido pela app")

st.subheader("Modelo multidimensional (esquema em estrela)", anchor=False)
with st.container(border=True, horizontal_alignment="center"):
    st.graphviz_chart("""
digraph {
  rankdir=LR; nodesep=0.3; ranksep=0.6; bgcolor="transparent";
  node [shape=record, fontname="Inter,Helvetica", fontsize=12, color="#d5dce6", style=filled, fillcolor="#ffffff", fontcolor="#1e293b"];
  edge [arrowhead=none, color="#94a3b8"];
  ep [label="{dim_episodio|episodio_key (PK)\\lorigem\\lperfil\\lpat_predominante\\lgrupo_C / grupo_D\\llos_dias\\l}"];
  tp [label="{dim_tempo|tempo_key (PK)\\ldata, hora\\ldia_semana, mes\\lturno\\l}"];
  pa [label="{dim_patologia|patologia_key (PK)\\lgrupo_C\\lgrupo_D\\l}"];
  mo [label="{dim_modelo|modelo_key (PK)\\ltarefa, objetivo\\lmetricas_cv\\laprovado, aviso\\l}"];
  fs [label="{fact_sinais_hora|sat_o2, puls_rate, perfusion\\lvalido, motivo_invalido\\ldessaturacao, carga_desat\\l}", style=filled, fillcolor="#eaf5f0", color="#9bcab6"];
  fp [label="{fact_patologia_dia|data\\l}", style=filled, fillcolor="#eaf5f0", color="#9bcab6"];
  fe [label="{fact_episodio|features do episódio\\lfeatures das 24h (j24_*)\\l}", style=filled, fillcolor="#eaf5f0", color="#9bcab6"];
  pr [label="{fact_predicao|tipo (congelado/oof)\\lvalor_previsto, score\\lin_sample\\l}", style=filled, fillcolor="#eaf5f0", color="#9bcab6"];
  ep -> fs; tp -> fs; ep -> fp; pa -> fp; ep -> fe; ep -> pr; mo -> pr;
}""", width="content", alt="Esquema em estrela: 4 tabelas de factos ligadas às dimensões episódio, tempo, patologia e modelo")
st.caption("Nota de granularidade: `dim_tempo` está ao grão horário (`YYYYMMDDHH`) para `fact_sinais_hora`; "
           "`fact_patologia_dia` regista patologias ao grão diário (`data`).")

st.subheader("Dicionário de dados", anchor=False)
tabelas = consulta("SELECT table_name, estimated_size FROM duckdb_tables() ORDER BY table_name")
for t in tabelas.itertuples(index=False):
    rotulo_n = "1 linha" if t.estimated_size == 1 else f"{t.estimated_size} linhas"
    with st.expander(f"{t.table_name} · {rotulo_n}"):
        st.dataframe(consulta(f'DESCRIBE "{t.table_name}"')[["column_name", "column_type", "null"]],
                     alt=f"Colunas e tipos da tabela {t.table_name}",
                     hide_index=True, width="stretch")

st.subheader("Consola SQL (só leitura)", anchor=False)
EXEMPLOS = {
    "Dessaturação por turno": """SELECT t.turno, count(*) AS registos_validos,
       round(100 * avg(f.dessaturacao::INT), 2) AS pct_dessaturacao
FROM fact_sinais_hora f JOIN dim_tempo t USING (tempo_key)
WHERE f.valido GROUP BY t.turno ORDER BY pct_dessaturacao DESC""",
    "Previsões OOF vs. valores reais (grupo C)": """SELECT d.episodio_key, d.grupo_C AS real, p.valor_previsto AS previsto_oof,
       round(p.score, 2) AS confianca, d.grupo_C = p.valor_previsto AS acerto
FROM fact_predicao p JOIN dim_episodio d USING (episodio_key)
WHERE p.modelo_key = 'cls_C_knn5' AND p.tipo = 'oof' ORDER BY acerto, d.episodio_key""",
    "Episódios por perfil × grupo de patologia": """SELECT perfil, coalesce(grupo_C, 'sem patologia') AS grupo, count(*) AS episodios
FROM dim_episodio GROUP BY ALL ORDER BY perfil, episodios DESC""",
    "Histórico do ETL": "SELECT * FROM etl_execucao ORDER BY execucao_id DESC",
}
c_ex, c_btn = st.columns([3, 1], vertical_alignment="bottom")
with c_ex:
    escolha = st.selectbox("Consulta de exemplo", list(EXEMPLOS))
if st.session_state.get("_exemplo") != escolha:
    st.session_state["_exemplo"] = escolha
    st.session_state["sql"] = EXEMPLOS[escolha]
with c_btn:
    executar_btn = st.button("Executar", type="primary", key="executar_sql", width="stretch",
                             icon=":material/play_arrow:")
sql = st.text_area("SQL", key="sql", height=130)
if executar_btn:
    erro = validar_sql(sql)
    if erro:
        st.error(erro)
    else:
        try:
            df = consulta_leitura(cursor(), sql)
            st.caption(f"{len(df)} linha(s) (máximo 1000)")
            st.dataframe(df, hide_index=True, width="stretch", alt="Resultado da consulta SQL")
        except duckdb.Error as e:
            st.error(f"Erro na consulta: {str(e).splitlines()[0]}")
