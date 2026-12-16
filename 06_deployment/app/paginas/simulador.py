"""Simulador «e se…» — altere as variáveis e veja as previsões recalculadas ao vivo."""
import pandas as pd
import streamlit as st

from app.lib.cartoes import cartao, grelha
from app.lib.db import consulta
from app.lib.inferencia import modelos, prever_tudo, regra_aplicavel
from app.lib.ui import cabecalho, pt
from etl.transform import FEATS_EPISODIO_6

ROTULO = {"sat_o2_mean": "SpO₂ média (%)", "sat_o2_min": "SpO₂ mínima (%)", "sat_o2_std": "SpO₂ desvio-padrão",
          "desat_pct": "% horas em dessaturação", "puls_rate_mean": "FC média (bpm)",
          "perfusion_mean": "Perfusão média (IP)"}
FEATS_24H = modelos()["reg_los_rf"].features
EXTRA_24H = [f for f in modelos()["reg_hurdle_parte1_logreg"].features if f not in FEATS_24H]

cabecalho("Simulador «e se…»",
          "Parta de um episódio real ou de um perfil típico, mexa nas variáveis e veja como cada modelo reage. "
          "Serve para perceber os modelos, não para decidir sobre um doente.")

mods = modelos()
base = consulta("SELECT f.* FROM fact_episodio f JOIN dim_episodio d USING (episodio_key) WHERE d.origem = 'base'")
cent = mods["clu_kmeans_k2"].meta["centroides"]
opcoes = [f"Perfil típico · {p}" for p in cent] + base["episodio_key"].tolist()
partida = st.selectbox("Partir de", opcoes, help="Os valores iniciais dos sliders vêm daqui.")

if partida.startswith("Perfil típico"):
    ini_ep = cent[partida.split(" · ", 1)[1]]
    ini_24 = None
else:
    linha = base[base["episodio_key"] == partida].iloc[0]
    ini_ep = {f: linha[f] for f in FEATS_EPISODIO_6}
    ini_24 = None if pd.isna(linha["j24_sat_o2_mean"]) else {f: linha[f"j24_{f}"] for f in FEATS_24H + EXTRA_24H}
if ini_24 is None:
    ini_24 = {f: float(base[f"j24_{f}"].median()) for f in FEATS_24H + EXTRA_24H}


def slider(f: str, valor: float, coluna: str, rotulo: str, chave: str) -> float:
    lo, hi = float(base[coluna].min()), float(base[coluna].max())
    passo = 1.0 if f.startswith("n_") else 0.01 if hi - lo < 10 else 0.1
    v = min(max(float(valor), lo), hi)
    return st.slider(rotulo, lo, hi, v, passo, key=f"{chave}_{f}_{partida}",
                     help=f"Intervalo dos episódios do projeto: {pt(f'{lo:.2f}')} a {pt(f'{hi:.2f}')}")


x_ep = {}
with st.container(border=True):
    st.markdown("**Episódio completo** · usadas pelo perfil fisiológico e pelos modelos de patologia")
    cols = st.columns(3)
    for i, f in enumerate(FEATS_EPISODIO_6):
        with cols[i % 3]:
            x_ep[f] = slider(f, ini_ep[f], f, ROTULO[f], "ep")

with st.expander("Primeiras 24h · usadas pela duração do internamento e pela dessaturação futura",
                 icon=":material/schedule:"):
    st.caption("Iniciadas com o episódio escolhido se for elegível; senão, com a mediana dos episódios do projeto.")
    cols24 = st.columns(4)
    x_24 = {}
    for i, f in enumerate(FEATS_24H + EXTRA_24H):
        with cols24[i % 4]:
            x_24[f] = slider(f, ini_24[f], f"j24_{f}", f, "j24")

res = prever_tudo(mods, x_ep, x_24)
st.subheader("Previsões ao vivo", anchor=False)
ordem = ["clu_kmeans_k2", "cls_C_knn5", "cls_D_rf", "cls_D_arvore", "cls_A_knn5", "reg_los_rf",
         "reg_hurdle_parte1_logreg"]
grelha(ordem, lambda mid: cartao(mid, res.get(mid), rotulo_atual="Modelo guardado · valores do simulador"))

r = regra_aplicavel(mods["cls_D_arvore"].meta["regras"], x_ep)
if r:
    destaque = " A SpO₂ mínima está abaixo de 94%, o primeiro corte da árvore." if x_ep["sat_o2_min"] <= 93.98 else ""
    st.info(f"`{r['regra']}` → **{r['prevista']}**.{destaque} Limiares arredondados; não é protocolo clínico.",
            title="Explicação pela regra da árvore", icon=":material/account_tree:")
