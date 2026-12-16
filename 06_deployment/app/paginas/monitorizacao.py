"""Monitorização — execuções do ETL, previsões e drift dos episódios novos."""
import streamlit as st

from app.lib import charts
from app.lib.db import consulta, cursor
from app.lib.monitor import drift_episodio
from app.lib.ui import cabecalho, cartao_grafico, grafico, pt, rotulo_feature

cabecalho("Monitorização", "Execuções do ETL, previsões guardadas e drift de novos episódios")

st.subheader("Execuções do ETL", anchor=False)
ex = consulta("""SELECT execucao_id AS "Execução", tipo AS "Tipo", descricao AS "Descrição",
                        strftime(inicio, '%d/%m/%Y %H:%M:%S') AS "Início",
                        round(epoch(fim) - epoch(inicio), 2) AS "Duração (s)",
                        n_episodios AS "Episódios", n_registos AS "Registos"
                 FROM etl_execucao ORDER BY execucao_id DESC""")
st.dataframe(ex, hide_index=True, width="stretch", alt="Histórico das execuções do ETL")

st.subheader("Previsões guardadas no DW", anchor=False)
pv = consulta("""SELECT m.nome AS "Modelo", p.modelo_key AS "Id",
                        count(*) FILTER (WHERE p.tipo = 'congelado') AS "Modelo guardado",
                        count(*) FILTER (WHERE p.tipo = 'oof') AS "Validação cruzada (OOF)",
                        strftime(max(p.data_pontuacao), '%d/%m/%Y %H:%M') AS "Última pontuação"
                 FROM fact_predicao p JOIN dim_modelo m USING (modelo_key)
                 GROUP BY ALL ORDER BY "Id" """)
st.dataframe(pv, hide_index=True, width="stretch", alt="Número de previsões guardadas por modelo")

st.subheader("Drift dos episódios novos", anchor=False)
novos = consulta("SELECT episodio_key, nota FROM dim_episodio WHERE origem <> 'base' ORDER BY episodio_key")
if novos.empty:
    st.info("Sem episódios novos. Carregue o `EPN01` ou um CSV em **Novo episódio**.", icon=":material/info:")
    st.stop()
c_ep, c_var = st.columns(2, vertical_alignment="bottom")
with c_ep:
    ep = st.selectbox("Episódio novo", novos["episodio_key"].tolist())
df = drift_episodio(cursor(), ep)
if df.empty:
    st.warning("Este episódio não tem features calculadas.", icon=":material/warning:")
    st.stop()
with c_var:
    var = st.selectbox("Ver distribuição de", df["feature"].tolist(), format_func=rotulo_feature)
n_fora = int(df["fora_intervalo"].sum())
if n_fora:
    st.warning(f"{n_fora} variável(is) fora do intervalo de treino — previsões em extrapolação.",
               icon=":material/warning:")
else:
    st.success("Todas as variáveis estão dentro do intervalo de treino.", icon=":material/check_circle:")
vis = df.assign(
    feature=df["feature"].map(rotulo_feature),
    **{"Fora do intervalo": df["fora_intervalo"].map({True: "Fora", False: "OK"})},
).rename(columns={
    "feature": "Variável", "valor": "Valor", "min_treino": "Mín. treino", "max_treino": "Máx. treino",
    "percentil": "Percentil no treino"}).drop(columns="fora_intervalo")
st.dataframe(vis.round(2), hide_index=True, width="stretch",
             alt=f"Variáveis do episódio {ep} face ao intervalo dos episódios de treino")

base = consulta(f"SELECT f.{var} v FROM fact_episodio f JOIN dim_episodio d USING (episodio_key) "
                f"WHERE d.origem = 'base' AND f.{var} IS NOT NULL")
valor = float(df.set_index("feature").loc[var, "valor"])
rot_var = rotulo_feature(var)
with cartao_grafico(f"{rot_var} · {ep} vs. treino",
                    pt(f"{ep}: {valor:.2f} (linha laranja) · barras cinzentas: 47 episódios de treino")):
    grafico(charts.histograma_referencia(base["v"], valor),
            alt=f"Distribuição de {rot_var} nos episódios do projeto, com o valor do episódio {ep} marcado")
