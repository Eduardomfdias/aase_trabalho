"""CRISP-DM e resultados — o percurso do Projeto 1, em versão interativa."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from app.lib import charts
from app.lib.avaliacao import matriz_confusao, pares_los
from app.lib.db import consulta, cursor
from app.lib.ui import (
    cabecalho, cartao_grafico, grafico, metrica, pt, rodape, rotulo_feature, tabela, ver_dados,
)
from etl.transform import FEATS_EPISODIO_6

C = charts.C
FIGURAS = Path(__file__).resolve().parents[3] / "05_evaluation" / "figuras"
TITULOS_FIGURAS = {
    "fig01_holdout_instavel": "Holdout instável",
    "fig02_silhueta_por_k": "Silhueta por k",
    "fig03_perfis_dispersao": "Perfis em dispersão",
    "fig04_regressao_loo": "Regressão (LOO)",
    "fig05_regras_arvore": "Regras da árvore",
    "fig06_comparacao_metodos": "Comparação de métodos",
    "fig07_matrizes_confusao": "Matrizes de confusão",
    "fig08_roc_pr_ganho": "Curvas ROC, PR e ganho",
    "fig09_nested_cv": "Validação cruzada aninhada (Nested CV)",
    "fig10_criterios_sucesso": "Critérios de sucesso",
    "fig11_perfis_centroides": "Perfis e centroides",
    "fig12_alvo_regressao": "Alvo de regressão",
    "fig13_triagem_24h": "Triagem às 24h",
    "fig14_modelos_aprovados": "Modelos aprovados",
    "fig15_protocolos_validacao": "Protocolos de validação",
    "fig16_length_of_stay": "Duração do internamento (LOS)",
    "fig17_explicabilidade": "Explicabilidade",
    "fig18_multirrotulo": "Classificação multirrótulo",
    "fig19_shap": "Explicabilidade SHAP",
}

cabecalho("CRISP-DM e resultados", "Resumo interativo das cinco fases do Projeto 1")

t_bu, t_du, t_dp, t_mo, t_ev, t_gal = st.tabs(["1 · Business Understanding", "2 · Data Understanding",
                                               "3 · Data Preparation", "4 · Modeling", "5 · Evaluation",
                                               "Galeria de figuras"], on_change="rerun")

# --- 1. BU ------------------------------------------------------------------------
with t_bu:
    if t_bu.open:
        st.markdown("**Organização:** NeoData Clinics — análise de sinais vitais neonatais (SpO₂, FC, perfusão).")
        tabela(pd.DataFrame({
            "Objetivo de negócio": ["ON1 · Estratificar o risco dos doentes internados",
                                    "ON2 · Antecipar a severidade / duração do internamento",
                                    "ON3 · Apoiar o diagnóstico diferencial"],
            "Objetivo de data mining": ["ODM1 · Clustering de perfis fisiológicos",
                                        "ODM2 · Regressão: length of stay (enunciado) e carga de dessaturação (BU)",
                                        "ODM3 · Classificação da patologia predominante"],
            "Critério de sucesso": ["CS-N1 · subgrupos interpretáveis e distinguíveis",
                                    "CS-N2 · mais informativo do que nenhuma estimativa",
                                    "CS-N3 · discriminação acima da prevalência histórica"]}),
               alt="Objetivos de negócio, de data mining e critérios de sucesso do projeto")
        st.caption("CS-N4: resultados em linguagem acessível a profissionais de saúde — é o critério que esta app serve.")

# --- 2. DU ------------------------------------------------------------------------
with t_du:
    if t_du.open:
        q = consulta("SELECT count(*) n, count(*) FILTER (WHERE valido) v, "
                     "count(*) FILTER (WHERE dessaturacao) d FROM fact_sinais_hora WHERE episodio_key IN "
                     "(SELECT episodio_key FROM dim_episodio WHERE origem = 'base')").iloc[0]
        c = st.columns(4)
        metrica(c[0], "Registos horários", f"{int(q.n):,}".replace(",", " "), delta="brutos")
        metrica(c[1], "Válidos", f"{int(q.v):,}".replace(",", " "), delta=pt(f"{100 * q.v / q.n:.1f}% do total"))
        metrica(c[2], "Inválidos", f"{int(q.n - q.v)}", delta=pt(f"{100 * (q.n - q.v) / q.n:.1f}% do total"))
        metrica(c[3], "Dessaturações (SpO₂ < 90%)", f"{int(q.d)}", delta=pt(f"{100 * q.d / q.v:.1f}% dos válidos"))

        mot = consulta("""SELECT trim(m) AS motivo, count(*) AS n FROM (
                            SELECT unnest(string_split(f.motivo_invalido, ';')) AS m
                            FROM fact_sinais_hora f JOIN dim_episodio d USING (episodio_key)
                            WHERE NOT f.valido AND d.origem = 'base') GROUP BY 1 ORDER BY n""")
        a, b = st.columns(2)
        with a, cartao_grafico("Motivos de invalidade", "Um registo pode ter mais do que um motivo"):
            fig = go.Figure(go.Bar(x=mot["n"], y=mot["motivo"], orientation="h", marker_color=C["blue"],
                                   text=mot["n"], textposition="outside",
                                   hovertemplate="%{y}: %{x} registos<extra></extra>"))
            fig.update_layout(xaxis_title="Registos")
            grafico(charts.tema(fig), alt="Registos inválidos por motivo; a FC fora do intervalo é o mais comum")
            rodape()
            ver_dados(mot.rename(columns={"motivo": "Motivo", "n": "Registos"}))
        with b, cartao_grafico("Distribuição dos sinais vitais", "Registos válidos dos 47 episódios do projeto"):
            sinal = st.segmented_control("Sinal", list(charts.NOME_SINAL), format_func=charts.NOME_SINAL.get,
                                         default="sat_o2", required=True, label_visibility="collapsed")
            vals = consulta(f"SELECT f.{sinal} v FROM fact_sinais_hora f JOIN dim_episodio d USING (episodio_key) "
                            f"WHERE f.valido AND d.origem = 'base'")
            fig = go.Figure(go.Histogram(x=vals["v"], nbinsx=40, marker_color=charts.COR_SINAL[sinal],
                                         marker_line=dict(color=C["surf"], width=1),
                                         hovertemplate="%{x}<br>%{y} registos<extra></extra>"))
            if sinal == "sat_o2":
                fig.add_vline(x=90, line=dict(color=C["red"], width=2, dash="dash"),
                              annotation_text="limiar de dessaturação (90%)", annotation_position="top left")
            fig.update_layout(xaxis_title=charts.NOME_SINAL[sinal], yaxis_title="Registos")
            grafico(charts.tema(fig, charts.ALTURA - 40), alt=f"Distribuição de {charts.NOME_SINAL[sinal]} nos registos válidos")

        tur = consulta("""SELECT t.turno, round(100 * avg(f.dessaturacao::INT), 2) pct, count(*) n
                          FROM fact_sinais_hora f JOIN dim_tempo t USING (tempo_key)
                          JOIN dim_episodio d USING (episodio_key)
                          WHERE f.valido AND d.origem = 'base'
                          GROUP BY 1 ORDER BY CASE t.turno WHEN 'manhã' THEN 1 WHEN 'tarde' THEN 2 ELSE 3 END""")
        with cartao_grafico("Dessaturações por turno", "Turnos: manhã 8h–15h, tarde 16h–23h, noite 0h–7h"):
            fig = go.Figure(go.Bar(x=tur["turno"], y=tur["pct"], marker_color=C["blue"],
                                   text=tur["pct"].map(lambda v: pt(f"{v:.2f}%")), textposition="outside",
                                   hovertemplate="%{x}: %{y:.2f}%<extra></extra>"))
            fig.update_layout(yaxis_title="% horas com SpO₂ < 90%", bargap=0.5)
            grafico(charts.tema(fig, 280), alt="Percentagem de horas em dessaturação por turno; mais alta de manhã")

# --- 3. DP ------------------------------------------------------------------------
with t_dp:
    if t_dp.open:
        q_dp = consulta("SELECT count(*) n, count(*) FILTER (WHERE valido) v FROM fact_sinais_hora "
                        "WHERE episodio_key IN (SELECT episodio_key FROM dim_episodio WHERE origem = 'base')").iloc[0]
        n = consulta("""SELECT count(*) eps, count(pat_predominante) com_pat, count(los_dias) eleg
                        FROM dim_episodio WHERE origem = 'base'""").iloc[0]
        st.subheader("Do dado bruto aos datasets de modelação", anchor=False)
        a, b = st.columns(2)
        with a, st.container(border=True, height="stretch"):
            st.markdown("**Registos horários**")
            tabela(pd.DataFrame({"Etapa": ["Brutos", "Dentro dos limiares clínicos"],
                                 "Registos": [int(q_dp.n), int(q_dp.v)]}),
                   alt="Registos horários brutos e válidos")
        with b, st.container(border=True, height="stretch"):
            st.markdown("**Episódios**")
            tabela(pd.DataFrame({
                "Etapa": ["Após normalizar os IDs (' EP011', 'ep016'…)", "Com patologia registada (classificação)",
                          "Elegíveis para as 24h (≥ 5 SpO₂ na janela, ≥ 3 depois)"],
                "Episódios": [int(n.eps), int(n.com_pat), int(n.eleg)]}),
                   alt="Episódios em cada etapa da preparação dos dados")
        st.markdown("""
- **Limpeza:** SpO₂ ∈ [50, 100], FC ∈ [50, 350], perfusão ∈ [0, 20], hora ∈ [0, 23]; timestamps duplicados consolidados pela mediana.
- **Features do episódio completo** (clustering, classificação): média, desvio-padrão, mínimo e máximo de cada sinal; % de horas em dessaturação.
- **Features das primeiras 24h** (duração do internamento, dessaturação futura): as mesmas estatísticas só na janela inicial, sem fuga de informação.
- **Paridade:** o ETL deste sistema recalcula todas as features e os testes garantem que coincidem com os datasets da Fase 3 (tolerância 0,001).""")

# --- 4. Modeling ------------------------------------------------------------------
with t_mo:
    if t_mo.open:
        fe = consulta("SELECT f.* FROM fact_episodio f JOIN dim_episodio d USING (episodio_key) WHERE d.origem='base'")

        @st.cache_data
        def silhuetas(x: np.ndarray) -> pd.DataFrame:
            xs = StandardScaler().fit_transform(x)
            return pd.DataFrame([{"k": k, "silhueta": silhouette_score(
                xs, KMeans(k, n_init=20, random_state=12345).fit_predict(xs))} for k in range(2, 7)])

        a, b = st.columns(2)
        with a, cartao_grafico("Clustering · silhueta por número de grupos",
                               "k = 2 maximiza a silhueta (6 features normalizadas, k-Means com 20 inicializações)"):
            sil = silhuetas(fe[FEATS_EPISODIO_6].to_numpy(dtype=float))
            fig = go.Figure(go.Scatter(x=sil["k"], y=sil["silhueta"], mode="lines+markers",
                                       line=dict(color=C["blue"], width=2), marker=dict(size=9),
                                       hovertemplate="k = %{x}<br>silhueta %{y:.3f}<extra></extra>"))
            fig.add_hline(y=0.20, line=dict(color=C["grey"], dash="dot"), annotation_text="critério conservador (0,20)",
                          annotation_position="bottom right")
            fig.update_layout(xaxis=dict(title="Número de grupos (k)", dtick=1), yaxis_title="Silhueta")
            grafico(charts.tema(fig), alt="Silhueta por número de grupos; máxima com k = 2")
        with b, cartao_grafico("Perfis · centroides em desvios-padrão da média",
                               "Positivo: acima da média dos 47 episódios; negativo: abaixo"):
            z = (fe[FEATS_EPISODIO_6] - fe[FEATS_EPISODIO_6].mean()) / fe[FEATS_EPISODIO_6].std()
            z["perfil"] = consulta("SELECT d.perfil FROM fact_episodio f JOIN dim_episodio d USING (episodio_key) "
                                   "WHERE d.origem='base'")["perfil"].values
            cz = z.groupby("perfil")[FEATS_EPISODIO_6].mean()
            rotulos_y = [rotulo_feature(c) for c in FEATS_EPISODIO_6]
            fig = go.Figure()
            for perfil, cor in charts.COR_PERFIL.items():
                fig.add_bar(y=rotulos_y, x=cz.loc[perfil], name=perfil, orientation="h", marker_color=cor,
                            marker_line=dict(color=C["surf"], width=2),
                            hovertemplate="%{y}: %{x:+.2f} dp<extra>" + perfil + "</extra>")
            fig.update_layout(barmode="group", xaxis_title="Desvios-padrão face à média")
            grafico(charts.tema(fig), alt="Centroides dos dois perfis; o perfil com dessaturações tem SpO₂ mais baixa")

        st.subheader("Comparação dos modelos guardados (métricas oficiais da Fase 4)", anchor=False)
        dm = consulta("SELECT modelo_key, nome, objetivo, validacao, metricas_cv, aprovado FROM dim_modelo")
        linhas = []
        for m in dm.itertuples(index=False):
            cv = json.loads(m.metricas_cv)
            linhas.append({"Modelo": m.nome, "Id": m.modelo_key, "Objetivo": m.objetivo,
                           "Principal": ", ".join(pt(f"{k} {v:.3f}") for k, v in cv.items() if k in ("bac", "kappa", "mae", "r2", "auc")) or "silhueta 0,355",
                           "Validação": m.validacao or "—", "Aprovado": "sim" if m.aprovado else "não"})
        tabela(pd.DataFrame(linhas), alt="Métricas oficiais da Fase 4 de cada modelo guardado")
        st.caption("Comparações só entre métodos no mesmo problema; não há ranking entre objetivos diferentes.")

# --- 5. Evaluation ----------------------------------------------------------------
with t_ev:
    if t_ev.open:
        st.subheader("Os objetivos de negócio foram atingidos?", anchor=False)
        tabela(pd.DataFrame({
            "Objetivo": ["ON1 · perfis fisiológicos", "ON2 · duração do internamento (enunciado)",
                         "ON2 · carga de dessaturação (BU)", "ON3 · diagnóstico diferencial"],
            "Resultado": ["k-Means k = 2, silhueta 0,355: perfil estável (36) vs. com dessaturações (11)",
                          "RF + log1p empata com a mediana: MAE 6,30 vs. 6,35 dias, R² −0,12",
                          "Nenhum modelo bate «prever zero»; a ocorrência tem sinal modesto (AUC 0,64)",
                          "6 patologias: BAC 0,21; grupos C: BAC 0,49 (p = 0,04); D: Kappa 0,30"],
            "Avaliação": ["Atingido em grande parte (falta validação clínica)", "Não atingido",
                          "Não atingido (finding complementar)", "Parcialmente (só com grupos)"]}),
               alt="Avaliação dos objetivos de negócio: ON1 atingido em grande parte, ON2 não atingido, ON3 parcialmente")

        los = pares_los(cursor())
        a, b = st.columns(2)
        with a, cartao_grafico("Duração do internamento: real vs. previsto (OOF)",
                               "As previsões concentram-se perto da mediana: os sinais das primeiras 24h não "
                               "explicam a duração"):
            med = float(los["real"].median())
            lim = [0, float(max(los["real"].max(), los["previsto"].max())) + 2]
            fig = go.Figure()
            fig.add_scatter(x=lim, y=lim, mode="lines", line=dict(color=C["grey"], dash="dot", width=2),
                            name="previsão perfeita", hoverinfo="skip")
            fig.add_scatter(x=lim, y=[med, med], mode="lines", line=dict(color=C["orange"], width=2),
                            name=pt(f"prever sempre a mediana ({med:.1f} d)"), hoverinfo="skip")
            fig.add_scatter(x=los["real"], y=los["previsto"], mode="markers", name="episódios",
                            marker=dict(color=C["blue"], size=9, line=dict(color=C["surf"], width=2)),
                            customdata=los[["episodio"]],
                            hovertemplate="%{customdata[0]}<br>real %{x:.1f} d · previsto %{y:.1f} d<extra></extra>")
            fig.update_layout(xaxis_title="LOS real (dias)", yaxis_title="LOS previsto (dias)")
            grafico(charts.tema(fig, 380), alt="LOS previsto vs. real; as previsões ficam perto da mediana")
            rodape()
            ver_dados(los.round(2))
        with b, cartao_grafico("6 patologias: matriz de confusão (OOF, LOO)",
                               "Quase tudo é previsto como DMH, a classe maioritária: é por isso que o modelo "
                               "está marcado como experimental"):
            mc = matriz_confusao(cursor(), "cls_A_knn5")
            grafico(charts.heatmap_confusao(mc), alt="Matriz de confusão das 6 patologias; quase tudo previsto como DMH")
            rodape()
            st.caption("DMH: Doença das Membranas Hialinas · DBP: Displasia Broncopulmonar · "
                       "PCA: Persistência do Canal Arterial · CMV: Citomegalovírus")
            ver_dados(mc.rename_axis(index="Real", columns=None).reset_index())

# --- Galeria ----------------------------------------------------------------------
with t_gal:
    if t_gal.open:
        st.caption("Figuras estáticas da Fase 5 (`05_evaluation/figuras/`), tal como estão no relatório.")
        figs = sorted(FIGURAS.glob("*.png"))
        for i in range(0, len(figs), 2):
            for col, f in zip(st.columns(2), figs[i:i + 2]):
                titulo = TITULOS_FIGURAS.get(f.stem, f.stem.split("_", 1)[1].replace("_", " ").capitalize())
                with col, st.container(border=True, height="stretch"):
                    st.markdown(f"**{f.stem[:5].upper()} · {titulo}**")
                    st.image(str(f), width="stretch", alt=f"Figura da Fase 5: {titulo}")
