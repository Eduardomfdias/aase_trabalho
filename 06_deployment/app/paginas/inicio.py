"""Início — KPIs do serviço (só dados reais e modelos aprovados)."""
import streamlit as st

from app.lib import charts
from app.lib.db import consulta, cursor
from app.lib.kpis import SEM_PATOLOGIA, Filtros, filtro_sql, kpis_servico
from app.lib.ui import cabecalho, cartao_grafico, grafico, kpi, rodape, selo, ver_dados

MESES = {1: "janeiro", 2: "fevereiro", 3: "março", 4: "abril", 5: "maio", 6: "junho",
         7: "julho", 8: "agosto", 9: "setembro", 10: "outubro", 11: "novembro", 12: "dezembro"}

cabecalho("Painel do serviço",
          "Internamento neonatal · indicadores dos 47 episódios do projeto, calculados no Data Warehouse "
          "(episódios de demonstração e carregados na app não entram)")

# --- filtros (uma linha, acima dos gráficos) -----------------------------------
opc = consulta("SELECT DISTINCT mes_admissao m FROM dim_episodio WHERE mes_admissao IS NOT NULL ORDER BY 1")
f1, f2, f3 = st.columns(3, vertical_alignment="bottom")
meses = f1.multiselect("Mês de admissão", opc["m"].tolist(), format_func=lambda m: MESES[m].capitalize(),
                       placeholder="Todos")
perfis = f2.multiselect("Perfil fisiológico", list(charts.COR_PERFIL), placeholder="Todos")
grupos = f3.multiselect("Grupo de patologia (registado)",
                        ["Respiratória", "Icterícia", "Outras", SEM_PATOLOGIA], placeholder="Todos")
filtros = Filtros(meses or None, perfis or None, grupos or None)
where, params = filtro_sql(filtros)

# --- KPIs ------------------------------------------------------------------------
k = kpis_servico(cursor(), filtros)
c = st.columns(6)
kpi(c[0], "Episódios", k["n_episodios"], "{:d}")
kpi(c[1], "LOS mediano", k["los_mediana_dias"], "{:.1f} dias",
    "Duração mediana real do internamento (length of stay, do 1.º ao último registo), episódios elegíveis")
kpi(c[2], "SpO₂ < 90%", k["pct_horas_dessaturacao"], "{:.2f}%",
    "Tempo em dessaturação: % de registos horários válidos com SpO₂ < 90%")
kpi(c[3], "Perfil dessat.", k["pct_perfil_dessaturacoes"], "{:.0f}%",
    "% de episódios atribuídos ao perfil com dessaturações (k-Means, k = 2)")
kpi(c[4], "Resp. (modelo)", k["pct_previsto_respiratorio"], "{:.0f}%",
    "% de episódios que o modelo cls_D_rf associa a patologia respiratória, em validação cruzada "
    "(OOF: o modelo não viu o episódio). Só episódios com patologia registada.")
kpi(c[5], "Dados válidos", k["pct_registos_validos"], "{:.1f}%",
    "Qualidade dos dados: % de registos horários dentro dos limiares clínicos")

if k["n_episodios"] == 0:
    st.info("Nenhum episódio corresponde aos filtros escolhidos. Remova um filtro para ver os indicadores.")
    st.stop()

# --- gráficos --------------------------------------------------------------------
df_pg = consulta(f"""SELECT coalesce(d.grupo_C, '{SEM_PATOLOGIA}') grupo, d.perfil, count(*) n
                     FROM dim_episodio d WHERE {where} AND d.perfil IS NOT NULL
                     GROUP BY ALL ORDER BY grupo""", params)
df_h = consulta(f"""SELECT t.hora, 100 * avg(f.dessaturacao::INT) pct, count(*) n
                    FROM fact_sinais_hora f JOIN dim_tempo t USING (tempo_key)
                    JOIN dim_episodio d USING (episodio_key)
                    WHERE f.valido AND {where} GROUP BY t.hora ORDER BY t.hora""", params)
g1, g2 = st.columns(2)
with g1, cartao_grafico("Perfil fisiológico por grupo de patologia",
                        "Episódios por grupo de patologia registado e perfil do k-Means"):
    grafico(charts.barras_perfil_grupo(df_pg),
            alt="Episódios por grupo de patologia e perfil; o perfil com dessaturações concentra-se na respiratória")
    rodape()
    selo("clu_kmeans_k2")
    ver_dados(df_pg.rename(columns={"grupo": "Grupo", "perfil": "Perfil", "n": "Episódios"}))
with g2, cartao_grafico("Dessaturações por hora do dia",
                        "% de registos horários válidos com SpO₂ < 90%, por hora do relógio"):
    grafico(charts.dessat_por_hora(df_h), alt="Percentagem de horas em dessaturação por hora do dia")
    rodape()
    ver_dados(df_h.rename(columns={"hora": "Hora", "pct": "% em dessaturação", "n": "Registos válidos"}))

# --- episódios a vigiar ----------------------------------------------------------
st.subheader("Episódios no perfil com dessaturações", anchor=False)
df_alerta = consulta(f"""
    SELECT d.episodio_key AS "Episódio", d.origem AS "Origem", d.duracao_dias AS "Duração (dias)",
           coalesce(d.pat_predominante, '—') AS "Patologia registada",
           round(fe.desat_pct, 2) AS "% horas SpO₂ < 90", fe.sat_o2_min AS "SpO₂ mín.",
           coalesce(pc.valor_previsto, '—') AS "Grupo compatível (OOF)"
    FROM dim_episodio d JOIN fact_episodio fe USING (episodio_key)
    LEFT JOIN fact_predicao pc ON pc.episodio_key = d.episodio_key
         AND pc.modelo_key = 'cls_C_knn5' AND pc.tipo = 'oof'
    WHERE d.perfil = 'Perfil com dessaturações' AND {where}
    ORDER BY fe.desat_pct DESC""", params)
if df_alerta.empty:
    st.info("Nenhum episódio no perfil com dessaturações para estes filtros.")
else:
    st.caption("Selecione uma linha para abrir a ficha do episódio. A coluna «Grupo compatível» é a previsão "
               "de validação cruzada do modelo cls_C_knn5 (associação retrospetiva; erra em ~1/3 dos episódios).")
    ev = st.dataframe(df_alerta, hide_index=True, width="stretch", alt="Episódios no perfil com dessaturações",
                      on_select="rerun", selection_mode="single-row", key="alerta")
    if ev.selection.rows:
        st.session_state["episodio"] = df_alerta.iloc[ev.selection.rows[0]]["Episódio"]
        st.switch_page("paginas/ficha.py")
