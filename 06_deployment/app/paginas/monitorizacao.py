"""Monitorização — execuções do ETL, previsões e drift dos episódios novos."""
import streamlit as st

from app.lib import charts
from app.lib.db import consulta, cursor
from app.lib.monitor import drift_episodio
from app.lib.ui import cabecalho, cartao_grafico, grafico, pt

cabecalho("Monitorização",
          "Histórico do ETL, volume de previsões por modelo e verificação de drift: os episódios novos estão dentro "
          "do intervalo dos dados com que os modelos foram treinados?")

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
    st.info("Ainda não há episódios novos. Carregue um em **Novo episódio** (por exemplo, o EPN01 de demonstração).")
    st.stop()
ep = st.selectbox("Episódio novo", novos["episodio_key"].tolist())
df = drift_episodio(cursor(), ep)
if df.empty:
    st.warning("Este episódio não tem features calculadas.")
    st.stop()
n_fora = int(df["fora_intervalo"].sum())
if n_fora:
    st.warning(f"{n_fora} variável(is) fora do intervalo do treino: as previsões para este episódio são "
               "extrapolações e merecem ainda mais cautela.", icon="⚠️")
else:
    st.success("Todas as variáveis estão dentro do intervalo dos episódios de treino.")
vis = df.assign(**{"Fora do intervalo": df["fora_intervalo"].map({True: "⚠️ sim", False: "não"})}).rename(columns={
    "feature": "Variável", "valor": "Valor", "min_treino": "Mín. treino", "max_treino": "Máx. treino",
    "percentil": "Percentil no treino"}).drop(columns="fora_intervalo")
st.dataframe(vis.round(2), hide_index=True, width="stretch",
             alt=f"Variáveis do episódio {ep} face ao intervalo dos episódios de treino")

var = st.selectbox("Ver distribuição de", df["feature"].tolist())
base = consulta(f"SELECT f.{var} v FROM fact_episodio f JOIN dim_episodio d USING (episodio_key) "
                f"WHERE d.origem = 'base' AND f.{var} IS NOT NULL")
valor = float(df.set_index("feature").loc[var, "valor"])
with cartao_grafico(f"{var}: episódio novo vs. episódios do projeto",
                    pt(f"Valor do episódio {ep}: {valor:.2f} (linha laranja); barras cinzentas: episódios de treino")):
    grafico(charts.histograma_referencia(base["v"], valor),
            alt=f"Distribuição de {var} nos episódios do projeto, com o valor do episódio {ep} marcado")
