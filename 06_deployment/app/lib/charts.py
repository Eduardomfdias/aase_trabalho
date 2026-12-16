"""Gráficos Plotly com a paleta do projeto (dict C do EDA).

Regras (skill dataviz): cor segue a entidade (nunca a posição), uma série = uma cor,
um só eixo Y, marcas finas, grelha discreta, tooltip em todas as marcas.
"""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

C = {
    "blue": "#7ca3cc", "orange": "#e8a182", "teal": "#7bbfa2", "yellow": "#e8ca7d",
    "red": "#e08989", "grey": "#a8b3c4", "bg": "#f7f8fa", "surf": "#ffffff",
    "text": "#1e293b", "text2": "#64748b", "grid": "#e8ecf2",
}

# cor fixa por entidade (não muda com filtros)
COR_PERFIL = {"Perfil estável": C["blue"], "Perfil com dessaturações": C["orange"]}
COR_GRUPO = {"Respiratória": C["blue"], "Icterícia": C["orange"], "Outras": C["teal"],
             "Não respiratória": C["teal"], "Sem patologia registada": C["grey"]}
COR_SINAL = {"sat_o2": C["blue"], "puls_rate": C["orange"], "perfusion": C["teal"]}
NOME_SINAL = {"sat_o2": "SpO₂ (%)", "puls_rate": "FC (bpm)", "perfusion": "Perfusão (IP)"}


ALTURA = 320  # altura comum dos gráficos em cartões lado a lado
_TRANSP = "rgba(0,0,0,0)"
ABREV = {"Doença das Membranas Hialinas": "DMH", "Displasia Broncopulmonar": "DBP",
         "Persistência do Canal Arterial": "PCA", "Citomegalovírus": "CMV",
         "Icterícia Neonatal": "Icterícia", "Anemia": "Anemia"}


def tema(fig: go.Figure, altura: int = ALTURA) -> go.Figure:
    """Estilo único de todos os gráficos: fundo transparente (o cartão dá a moldura), legenda em cima
    à esquerda, margens iguais, grelha discreta. O título fica no cabeçalho do cartão, nunca no gráfico."""
    fig.update_layout(
        height=altura, margin=dict(l=4, r=12, t=28, b=4), title=None,
        paper_bgcolor=_TRANSP, plot_bgcolor=_TRANSP,
        font=dict(family="Inter, -apple-system, BlinkMacSystemFont, sans-serif", color=C["text2"], size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0, title=None,
                    font=dict(size=12), bgcolor=_TRANSP),
        hoverlabel=dict(bgcolor=C["surf"], font_color=C["text"], bordercolor=C["grid"]),
        bargap=0.3, bargroupgap=0.08,
    )
    fig.update_xaxes(showgrid=False, linecolor=C["grid"], ticks="", automargin=True,
                     title_font=dict(size=12, color=C["text2"]))
    fig.update_yaxes(gridcolor=C["grid"], zeroline=False, linecolor=C["grid"], automargin=True,
                     title_font=dict(size=12, color=C["text2"]))
    fig.update_traces(cliponaxis=False, selector=dict(type="bar"))
    return fig


def figura_vazia(msg: str = "Sem dados para os filtros escolhidos") -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=msg, showarrow=False, font=dict(color=C["text2"], size=13),
                       xref="paper", yref="paper", x=0.5, y=0.5)
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return tema(fig)


def barras_perfil_grupo(df: pd.DataFrame) -> go.Figure:
    """df: grupo, perfil, n — episódios por grupo de patologia (real) e perfil."""
    if df.empty:
        return figura_vazia()
    fig = go.Figure()
    for perfil, cor in COR_PERFIL.items():
        sub = df[df["perfil"] == perfil]
        if sub.empty:
            continue
        fig.add_bar(x=sub["grupo"].str.replace("Sem patologia registada", "Sem patologia<br>registada"),
                    y=sub["n"], name=perfil, marker_color=cor,
                    marker_line=dict(color=C["surf"], width=2), text=sub["n"], textposition="outside",
                    hovertemplate="%{x}<br>" + perfil + ": %{y} episódios<extra></extra>")
    fig.update_layout(barmode="group", yaxis_title="Episódios")
    return tema(fig)


def dessat_por_hora(df: pd.DataFrame) -> go.Figure:
    """df: hora, pct (horas em dessaturação, %), n (registos válidos)."""
    if df.empty:
        return figura_vazia()
    fig = go.Figure(go.Bar(
        x=df["hora"], y=df["pct"], marker_color=C["blue"],
        customdata=df[["n"]],
        hovertemplate="%{x}h · %{y:.2f}% das horas em dessaturação<br>%{customdata[0]} registos válidos<extra></extra>"))
    fig.update_layout(xaxis=dict(title="Hora do dia", dtick=2), yaxis_title="% horas com SpO₂ < 90%")
    return tema(fig)


def serie_sinais(df: pd.DataFrame, episodio: str) -> go.Figure:
    """df: hora_internamento, sat_o2, puls_rate, perfusion, valido (registos de um episódio)."""
    if df.empty:
        return figura_vazia("Sem registos com data/hora válidas")
    fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.06,
                        subplot_titles=[NOME_SINAL[s] for s in COR_SINAL])
    val = df[df["valido"]]
    inv = df[~df["valido"]]
    for i, s in enumerate(COR_SINAL, start=1):
        fig.add_scatter(x=val["hora_internamento"], y=val[s], mode="lines", name=NOME_SINAL[s],
                        line=dict(color=COR_SINAL[s], width=2), showlegend=False,
                        hovertemplate="hora %{x}<br>" + NOME_SINAL[s] + ": %{y:.1f}<extra></extra>", row=i, col=1)
        if not inv.empty:
            fig.add_scatter(x=inv["hora_internamento"], y=inv[s].clip(lower=0), mode="markers",
                            name="Registo inválido", marker=dict(color=C["grey"], size=8, symbol="x"),
                            showlegend=(i == 1), hovertemplate="registo inválido<br>%{y}<extra></extra>",
                            row=i, col=1)
    # dessaturação: faixa SpO₂ < 90% (estado crítico, com rótulo)
    fig.add_hrect(y0=50, y1=90, row=1, col=1, fillcolor=C["red"], opacity=0.14, line_width=0,
                  annotation_text="dessaturação (< 90%)", annotation_position="bottom left",
                  annotation_font_color="#b85c5c")
    desat = val[val["sat_o2"] < 90]
    if not desat.empty:
        fig.add_scatter(x=desat["hora_internamento"], y=desat["sat_o2"], mode="markers",
                        name="SpO₂ < 90%", marker=dict(color=C["red"], size=8,
                                                       line=dict(color=C["surf"], width=2)),
                        hovertemplate="hora %{x}<br>SpO₂ %{y:.1f}%<extra>dessaturação</extra>", row=1, col=1)
    lo = max(50, min(85, float(val["sat_o2"].min()) - 2)) if not val.empty else 80
    fig.update_yaxes(range=[lo, 100.5], row=1, col=1)
    fig.update_xaxes(title_text="Horas desde o início do internamento", row=3, col=1)
    return tema(fig, 560)


def heatmap_confusao(mc: pd.DataFrame) -> go.Figure:
    """Matriz de confusão (sequencial: um só tom, claro → escuro)."""
    longas = max(len(str(c)) for c in mc.columns) > 14
    x = [ABREV.get(c, c) for c in mc.columns] if longas else list(mc.columns)
    y = [ABREV.get(r, r) for r in mc.index] if longas else list(mc.index)
    cheio = [[f"real: {r}<br>previsto: {c}" for c in mc.columns] for r in mc.index]
    fig = go.Figure(go.Heatmap(
        z=mc.values, x=x, y=y, text=mc.values, texttemplate="%{text}", customdata=cheio,
        colorscale=[[0, "#f2f6fb"], [1, "#6f97c2"]], showscale=False, xgap=3, ygap=3,
        hovertemplate="%{customdata}<br>%{z} episódios<extra></extra>"))
    fig.update_layout(xaxis_title="Previsto (OOF)", yaxis_title="Real", yaxis_autorange="reversed",
                      xaxis_side="bottom")
    return tema(fig, max(ALTURA, 90 + 44 * len(mc)))


def histograma_referencia(valores: pd.Series, valor: float) -> go.Figure:
    """Distribuição do treino com o valor de um episódio novo marcado."""
    fig = go.Figure(go.Histogram(x=valores, marker_color=C["grey"], nbinsx=15, name="Episódios do projeto",
                                 marker_line=dict(color=C["surf"], width=2),
                                 hovertemplate="%{x}<br>%{y} episódios<extra></extra>"))
    fig.add_vline(x=valor, line=dict(color=C["orange"], width=2),
                  annotation_text="episódio novo", annotation_font_color=C["text"])
    fig.update_layout(yaxis_title="Episódios", showlegend=False)
    return tema(fig)
