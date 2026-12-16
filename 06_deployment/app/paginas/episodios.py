"""Episódios — lista filtrável com previsões OOF ao lado dos valores reais."""
import pandas as pd
import streamlit as st

from app.lib import charts
from app.lib.db import consulta
from app.lib.ui import cabecalho, pt

cabecalho("Episódios", "Valores reais e previsões de validação cruzada (OOF)")

df = consulta("""
    SELECT d.episodio_key AS "Episódio", d.origem AS "Origem", d.data_admissao AS "Admissão",
           d.duracao_dias AS "Dias", d.perfil AS "Perfil",
           coalesce(d.pat_predominante, '—') AS "Patologia registada",
           coalesce(d.grupo_C, '—') AS "Grupo real",
           coalesce(oc.valor_previsto, '—') AS "Grupo previsto (OOF)",
           round(d.los_dias, 1) AS "LOS real",
           round(ol.valor_num, 1) AS "LOS OOF"
    FROM dim_episodio d
    LEFT JOIN fact_predicao oc ON oc.episodio_key = d.episodio_key AND oc.modelo_key = 'cls_C_knn5' AND oc.tipo = 'oof'
    LEFT JOIN fact_predicao ol ON ol.episodio_key = d.episodio_key AND ol.modelo_key = 'reg_los_rf' AND ol.tipo = 'oof'
    ORDER BY d.origem, d.episodio_key""")

f1, f2, f3 = st.columns([1, 1, 2], vertical_alignment="bottom")
perfis = f1.multiselect("Perfil", list(charts.COR_PERFIL), placeholder="Todos")
origens = f2.multiselect("Origem", sorted(df["Origem"].dropna().unique()), placeholder="Todas")
texto = f3.text_input("Procurar episódio ou patologia", placeholder="ex.: EP026 ou Icterícia")
vis = df
if perfis:
    vis = vis[vis["Perfil"].isin(perfis)]
if origens:
    vis = vis[vis["Origem"].isin(origens)]
if texto:
    t = texto.strip().lower()
    vis = vis[vis["Episódio"].str.lower().str.contains(t, regex=False)
              | vis["Patologia registada"].str.lower().str.contains(t, regex=False)]

st.caption(f"{len(vis)} de {len(df)} episódios · selecione uma linha para abrir a ficha")
if vis.empty:
    st.info("Nenhum episódio corresponde à pesquisa. Limpe os filtros para ver a lista completa.")
else:
    vis_mostrar = vis.copy()
    for col_los in ("LOS real", "LOS OOF"):
        vis_mostrar[col_los] = vis_mostrar[col_los].map(lambda v: "—" if pd.isna(v) else pt(f"{v:.1f} d"))
    ev = st.dataframe(
        vis_mostrar, hide_index=True, width="stretch", height=560, alt="Lista de episódios com valores reais e previsões OOF",
        on_select="rerun", selection_mode="single-row", key="lista_episodios",
        column_config={
            "Admissão": st.column_config.DateColumn(format="DD/MM/YYYY"),
            "Dias": st.column_config.NumberColumn(help="Dias de calendário com registos", width="small"),
            "Origem": st.column_config.TextColumn(width="small"),
            "LOS real": st.column_config.TextColumn(help="Duração real do internamento"),
            "LOS OOF": st.column_config.TextColumn(help="Previsão de validação cruzada (experimental)"),
        })
    if ev.selection.rows:
        st.session_state["episodio"] = vis.iloc[ev.selection.rows[0]]["Episódio"]
        st.switch_page("paginas/ficha.py")
st.caption("Grupo previsto: `cls_C_knn5` · LOS OOF: `reg_los_rf` (experimental) · episódios novos não têm OOF.")
