"""Model cards — ficha de cada modelo: uso, dados, métricas, limites e estado."""
import json

import pandas as pd
import streamlit as st

from app.lib import charts
from app.lib.avaliacao import matriz_confusao, metricas_dw
from app.lib.db import consulta, cursor
from app.lib.ui import cabecalho, cartao_grafico, grafico, pt, selo, tabela

USO = {
    "clu_kmeans_k2": ("Etiquetar o perfil fisiológico do episódio (estável vs. com dessaturações recorrentes) "
                      "para vigilância e leitura do serviço.",
                      "Não usar como escala de risco: não há outcomes (eventos adversos) para validar o risco."),
    "cls_C_knn5": ("Indicar o grupo de patologia compatível com o perfil global (respiratória, icterícia, outras).",
                   "Não é diagnóstico. Usa o episódio completo: é uma associação retrospetiva."),
    "cls_D_rf": ("Indicar se o perfil é compatível com patologia respiratória.",
                 "Não é diagnóstico; erra em cerca de 1 em cada 3 episódios."),
    "cls_D_arvore": ("Explicar, com regras legíveis, a separação respiratória vs. não respiratória.",
                     "As regras não são protocolo clínico."),
    "cls_A_knn5": ("Responder ao enunciado: prever a patologia predominante entre 6 classes.",
                   "Só reconhece bem a DMH; recall 0% em CMV, anemia, DBP e PCA."),
    "reg_los_rf": ("Responder ao enunciado: estimar a duração do internamento com as primeiras 24h.",
                   "Não supera a mediana; os sinais das 24h não contêm a informação que determina a duração."),
    "reg_hurdle_parte1_logreg": ("Indicar se é provável voltar a dessaturar depois das primeiras 24h.",
                                 "Sinal modesto (AUC ≈ 0,64); hipótese a validar prospetivamente."),
    "reg_ridge_log1p": ("Estimar a magnitude da carga de dessaturação futura (objetivo do BU).",
                        "Não bate a baseline «prever zero»; não aprovado para deployment."),
}
BASELINE = {"cls_A_knn5": "BAC 0,17 (prevalência)", "cls_C_knn5": "BAC 0,33", "cls_D_rf": "BAC 0,50",
            "cls_D_arvore": "BAC 0,50", "reg_los_rf": "MAE 6,35 dias (mediana)",
            "reg_ridge_log1p": "MAE 3,45 («prever zero»)", "reg_hurdle_parte1_logreg": "AUC 0,50"}

cabecalho("Model cards",
          "Uma ficha por modelo congelado da Fase 4: para que serve, com que dados, com que desempenho e com que "
          "limites. As métricas oficiais são as da validação da Fase 4 (Stratified 5-Fold × 10, ou LOO).")

dm = consulta("SELECT * FROM dim_modelo ORDER BY aprovado DESC, modelo_key")
oof = metricas_dw(cursor())
tabs = st.tabs([f"{'✅' if a else '⚠️'} {n}" for n, a in zip(dm["nome"], dm["aprovado"])])

for tab, m in zip(tabs, dm.itertuples(index=False)):
    with tab:
        meta = json.loads(m.meta_json)
        st.subheader(m.nome, anchor=False)
        st.caption(f"`{m.modelo_key}` · {m.objetivo}")
        selo(m.modelo_key)
        uso, nao = USO[m.modelo_key]
        a, b = st.columns(2)
        with a, st.container(border=True, height="stretch"):
            st.markdown(f"**:material/task_alt: Uso previsto**  \n{uso}")
        with b, st.container(border=True, height="stretch"):
            st.markdown(f"**:material/do_not_disturb_on: Não usar para**  \n{nao}")

        st.markdown("**Dados e treino**")
        feats = json.loads(m.features)
        info = pd.DataFrame({
            "Campo": ["Algoritmo", "Grão das features", "N.º de episódios de treino", "Validação",
                      "Features", "scikit-learn", "Data de treino"],
            "Valor": [m.algoritmo, "primeiras 24h" if m.grao == "24h" else "episódio completo",
                      str(m.n_treino), m.validacao, ", ".join(feats), m.sklearn, m.data_treino]})
        tabela(info, alt=f"Dados e treino do modelo {m.modelo_key}")

        st.markdown("**Desempenho**")
        cv = json.loads(m.metricas_cv)
        if cv:
            linhas = [{"Métrica": k, "Oficial (Fase 4)": pt(f"{v:.3f}"),
                       "OOF no DW (uma repetição, seed 42)": pt(f"{oof[m.modelo_key][k]:.3f}")
                       if k in oof.get(m.modelo_key, {}) else "—"} for k, v in cv.items()]
            tabela(pd.DataFrame(linhas), alt=f"Métricas oficiais e OOF do modelo {m.modelo_key}")
            if m.modelo_key in BASELINE:
                st.caption(f"Referência sem modelo: {BASELINE[m.modelo_key]}. "
                           "A coluna OOF varia com a partição; a coluna oficial é a média de 10 repetições.")
        else:
            st.markdown(pt(f"Silhueta **{meta['silhueta']:.3f}** · Davies-Bouldin **{meta['davies_bouldin']:.3f}** · "
                           f"Fisher (perfil × respiratória) p = **{meta['fisher_p_perfil_x_respiratoria']:.2f}**"))
            cent = pd.DataFrame(meta["centroides"]).T.round(2)
            cent["episódios"] = [meta["tamanhos"].get(p) for p in cent.index]
            tabela(cent.rename_axis("Perfil").reset_index(), alt="Centroides dos dois perfis fisiológicos")

        if m.modelo_key.startswith("cls_"):
            mc = matriz_confusao(cursor(), m.modelo_key)
            esq, _ = st.columns([3, 2]) if len(mc) <= 3 else (st.container(), None)
            with esq, cartao_grafico("Matriz de confusão (OOF)", "Linhas: classe real · colunas: classe prevista "
                                     "em validação cruzada"):
                grafico(charts.heatmap_confusao(mc), alt=f"Matriz de confusão do modelo {m.modelo_key}",
                        key=f"mc_{m.modelo_key}")
                if len(mc) > 3:
                    st.caption("DMH: Doença das Membranas Hialinas · DBP: Displasia Broncopulmonar · "
                               "PCA: Persistência do Canal Arterial · CMV: Citomegalovírus")
        if meta.get("regras"):
            st.markdown("**Regras da árvore**")
            st.dataframe(pd.DataFrame(meta["regras"]), hide_index=True, width="stretch",
                         alt="Regras da árvore de decisão com previsão, suporte e precisão")
        if meta.get("nota"):
            st.caption(f"Nota da Fase 4: {meta['nota']}")
