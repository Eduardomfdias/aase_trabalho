"""Ficha do episódio — sinais vitais, patologias, previsões e explicação."""
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app.lib import charts
from app.lib.cartoes import cartao, grelha
from app.lib.db import consulta
from app.lib.inferencia import modelos, regra_aplicavel
from app.lib.ui import cartao_grafico, grafico, metrica, pt, ver_dados

SHAP_CSV = Path(__file__).resolve().parents[3] / "05_evaluation" / "shap_por_episodio.csv"
ORDEM = ["clu_kmeans_k2", "cls_C_knn5", "cls_D_rf", "cls_D_arvore",
         "cls_A_knn5", "reg_los_rf", "reg_hurdle_parte1_logreg"]

eps = consulta("SELECT episodio_key FROM dim_episodio ORDER BY origem, episodio_key")["episodio_key"].tolist()
atual = st.session_state.get("episodio", eps[0])
ep = st.selectbox("Episódio", eps, index=eps.index(atual) if atual in eps else 0)
st.session_state["episodio"] = ep

d = consulta("SELECT * FROM dim_episodio WHERE episodio_key = ?", [ep]).iloc[0]
fe = consulta("SELECT * FROM fact_episodio WHERE episodio_key = ?", [ep])

st.title(f"Episódio {ep}", anchor=False)
partes = [f"Admissão {pd.Timestamp(d['data_admissao']).strftime('%d/%m/%Y')}" if pd.notna(d["data_admissao"]) else None,
          f"{int(d['duracao_dias'])} dias com registos" if pd.notna(d["duracao_dias"]) else None,
          f"Patologia registada: {d['pat_predominante'] or 'sem registo'}", f"Origem: {d['origem']}"]
st.caption(" · ".join(p for p in partes if p))
if d["origem"] == "demo":
    st.info(f"**Episódio de demonstração** ({d['nota'] or 'carregado na app'}). "
            "Não é um doente real: serve para mostrar o ETL incremental e a pontuação ao vivo.", icon="🧪")
elif d["origem"] == "novo":
    st.info(f"**Episódio carregado na app** ({d['nota'] or 'upload'}). Previsões do modelo guardado, sem valor "
            "real para comparar.", icon="📥")

if fe.empty:
    st.warning("Este episódio não tem registos de sinais vitais válidos: não há features nem previsões.")
    st.stop()
fe = fe.iloc[0]

c = st.columns(5)
metrica(c[0], "Registos válidos", f"{int(fe['n_registos'])}")
metrica(c[1], "Tempo SpO₂ < 90%", pt(f"{fe['desat_pct']:.2f}%"), "% de registos horários válidos com SpO₂ < 90%")
metrica(c[2], "SpO₂ mínima", pt(f"{fe['sat_o2_min']:.1f}%"))
metrica(c[3], "FC média", pt(f"{fe['puls_rate_mean']:.0f} bpm"))
metrica(c[4], "Duração real (LOS)", "—" if pd.isna(d["los_dias"]) else pt(f"{d['los_dias']:.1f} dias"))

tab_sv, tab_pat = st.tabs(["Sinais vitais", "Patologias registadas"])
with tab_sv:
    sv = consulta("""SELECT hora_internamento, sat_o2, puls_rate, perfusion, valido
                     FROM fact_sinais_hora WHERE episodio_key = ? AND hora_internamento IS NOT NULL
                     ORDER BY hora_internamento""", [ep])
    with cartao_grafico("Sinais vitais ao longo do internamento",
                        "Registos horários; a faixa vermelha marca SpO₂ < 90% e as cruzes cinzentas os registos inválidos"):
        grafico(charts.serie_sinais(sv, ep), alt=f"SpO₂, frequência cardíaca e perfusão do episódio {ep} por hora")
        ver_dados(sv.rename(columns={"hora_internamento": "Hora", "sat_o2": "SpO₂", "puls_rate": "FC",
                                     "perfusion": "Perfusão", "valido": "Válido"}))
with tab_pat:
    pat = consulta("""SELECT data, patologia_key FROM fact_patologia_dia
                      WHERE episodio_key = ? AND patologia_key IS NOT NULL ORDER BY data""", [ep])
    if pat.empty:
        st.info("Sem patologias registadas para este episódio.")
    else:
        fig = go.Figure(go.Scatter(
            x=pat["data"], y=pat["patologia_key"], mode="markers",
            marker=dict(symbol="square", size=12, color=charts.C["blue"], line=dict(color="#fff", width=2)),
            hovertemplate="%{x|%d/%m/%Y}<br>%{y}<extra></extra>"))
        fig.update_layout(xaxis_title="Data", yaxis_title=None)
        with cartao_grafico("Patologias registadas por dia"):
            grafico(charts.tema(fig, 120 + 40 * pat["patologia_key"].nunique()),
                    alt=f"Patologias registadas em cada dia do episódio {ep}")

# --- previsões ---------------------------------------------------------------------
st.subheader("Leitura dos modelos", anchor=False)
st.caption("Cada cartão mostra a previsão do modelo guardado e, para os episódios do projeto, a previsão de "
           "validação cruzada (OOF), feita sem o modelo ter visto este episódio. Compare-as com o valor real.")
pr = consulta("SELECT modelo_key, tipo, valor_previsto, valor_num, score, in_sample "
              "FROM fact_predicao WHERE episodio_key = ?", [ep])
por = {(r.modelo_key, r.tipo): r._asdict() for r in pr.itertuples(index=False)}
carga = fe.get("j24_carga_dessaturacao_futura")
reais = {"cls_C_knn5": d["grupo_C"], "cls_D_rf": d["grupo_D"], "cls_D_arvore": d["grupo_D"],
         "cls_A_knn5": d["pat_predominante"],
         "reg_los_rf": None if pd.isna(d["los_dias"]) else float(d["los_dias"]),
         "reg_hurdle_parte1_logreg": None if pd.isna(carga) else ("Sim" if carga > 0 else "Não")}


def _cartao(mid: str):
    cong = por.get((mid, "congelado"))
    cartao(mid, cong, oof=por.get((mid, "oof")), real=reais.get(mid),
           in_sample=bool(cong and cong["in_sample"]), motivo=d["motivo_inelegivel_24h"])


grelha(ORDEM, _cartao)

arv = modelos()["cls_D_arvore"]
r = regra_aplicavel(arv.meta["regras"], fe.to_dict())
if r:
    st.info(f"`{r['regra']}` → **{r['prevista']}** ({r['n']} episódios de treino, precisão "
            f"{pt(f'{r['precisao']:.0%}')}). Limiares arredondados; não é protocolo clínico.",
            title="Regra da árvore que se aplica", icon=":material/account_tree:")

# --- SHAP ---------------------------------------------------------------------------
if SHAP_CSV.exists():
    shap = pd.read_csv(SHAP_CSV)
    shap = shap[shap["episodio"] == ep]
    if not shap.empty:
        st.subheader("Porque é que o modelo decidiu assim? (SHAP)", anchor=False)
        st.caption("Contribuição de cada variável para a probabilidade da classe explicada "
                   "(azul aumenta, laranja diminui). Calculado na Fase 5 (`06_explicabilidade.ipynb`).")
        feats = [c for c in shap.columns if c.startswith("shap_")]
        for col, (_, linha) in zip(st.columns(2), shap.iterrows()):
            v = linha[feats].astype(float).sort_values()
            nomes = [c.removeprefix("shap_") for c in v.index]
            fig = go.Figure(go.Bar(
                x=v.values, y=nomes, orientation="h",
                marker_color=[charts.C["blue"] if x > 0 else charts.C["orange"] for x in v.values],
                hovertemplate="%{y}: %{x:+.3f}<extra></extra>"))
            fig.update_layout(xaxis_title="contribuição SHAP")
            with col, cartao_grafico(f"{linha['modelo']} → {linha['classe_explicada']}",
                                     pt(f"probabilidade da classe: {linha['probabilidade']:.2f}")):
                grafico(charts.tema(fig), alt=f"Contribuições SHAP do modelo {linha['modelo']} para o episódio {ep}")
