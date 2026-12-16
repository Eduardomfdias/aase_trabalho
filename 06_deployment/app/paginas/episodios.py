"""Episódios — lista filtrável com previsões OOF ao lado dos valores reais."""
import streamlit as st

from app.lib import charts
from app.lib.db import consulta
from app.lib.ui import cabecalho

cabecalho("Episódios",
          "Valores reais lado a lado com as previsões de validação cruzada (OOF): o modelo não viu o episódio")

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

f1, f2, f3 = st.columns([1, 1, 2])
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
    ev = st.dataframe(
        vis, hide_index=True, width="stretch", height=560, alt="Lista de episódios com valores reais e previsões OOF",
        on_select="rerun", selection_mode="single-row", key="lista_episodios",
        column_config={
            "Admissão": st.column_config.DateColumn(format="DD/MM/YYYY"),
            "Dias": st.column_config.NumberColumn(help="Dias de calendário com registos", width="small"),
            "Origem": st.column_config.TextColumn(width="small"),
            "LOS real": st.column_config.NumberColumn(format="%.1f d", help="Duração real do internamento"),
            "LOS OOF": st.column_config.NumberColumn(format="%.1f d", help="Previsão de validação cruzada (experimental)"),
        })
    if ev.selection.rows:
        st.session_state["episodio"] = vis.iloc[ev.selection.rows[0]]["Episódio"]
        st.switch_page("paginas/ficha.py")
st.caption("Grupo previsto: kNN (formulação C). LOS previsto: Random Forest + log1p (experimental, não supera "
           "a mediana). Episódios de demonstração não têm OOF: não têm valor real.")
