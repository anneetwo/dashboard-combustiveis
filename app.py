"""Dashboard de preços de combustíveis no Brasil (dados da ANP).

Os dados vêm das tabelas finais do projeto pipeline-combustiveis-anp.
Para atualizar: rode o pipeline e copie os CSVs de data/marts/ para data/.
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

DATA = Path(__file__).parent / "data"

st.set_page_config(page_title="Preços de Combustíveis | ANP", page_icon="⛽", layout="wide")


@st.cache_data
def carregar():
    mensal = pd.read_csv(DATA / "mart_preco_medio_mensal_uf.csv", parse_dates=["mes"])
    municipios = pd.read_csv(DATA / "mart_ranking_municipios.csv", parse_dates=["mes"])
    bandeiras = pd.read_csv(DATA / "mart_bandeiras.csv", parse_dates=["mes"])
    return mensal, municipios, bandeiras


mensal, municipios, bandeiras = carregar()

st.title("⛽ Preços de Combustíveis no Brasil")
st.caption("Fonte: Levantamento de Preços da ANP · processado pelo "
           "[pipeline-combustiveis-anp](https://github.com/anneetwo/pipeline-combustiveis-anp)")

if (DATA / "AMOSTRA_SINTETICA").exists():
    st.warning("Exibindo **dados sintéticos de demonstração**. Os valores não representam preços reais.", icon="⚠️")

# ---------------- Filtros ----------------
with st.sidebar:
    st.header("Filtros")
    produtos = sorted(mensal["produto"].unique())
    produto = st.selectbox("Produto", produtos, index=produtos.index("GASOLINA") if "GASOLINA" in produtos else 0)
    ufs_disponiveis = sorted(mensal["uf"].unique())
    ufs = st.multiselect("Estados", ufs_disponiveis, default=ufs_disponiveis[:5])
    meses = sorted(mensal["mes"].dt.date.unique())
    inicio, fim = st.select_slider("Período", options=meses, value=(meses[0], meses[-1]),
                                   format_func=lambda d: d.strftime("%m/%Y"))

filtro = (mensal["produto"] == produto) & mensal["mes"].dt.date.between(inicio, fim)
dados = mensal[filtro]
ultimo_mes = dados["mes"].max()
atual = dados[dados["mes"] == ultimo_mes]

# ---------------- KPIs ----------------
media_brasil = (atual["preco_medio"] * atual["qtd_coletas"]).sum() / atual["qtd_coletas"].sum()
inicio_periodo = dados[dados["mes"] == dados["mes"].min()]
media_inicio = (inicio_periodo["preco_medio"] * inicio_periodo["qtd_coletas"]).sum() / inicio_periodo["qtd_coletas"].sum()
mais_cara = atual.loc[atual["preco_medio"].idxmax()]
mais_barata = atual.loc[atual["preco_medio"].idxmin()]

c1, c2, c3, c4 = st.columns(4)
c1.metric(f"Preço médio ({ultimo_mes:%m/%Y})", f"R$ {media_brasil:.2f}".replace(".", ","),
          f"{100 * (media_brasil / media_inicio - 1):+.1f}% no período")
c2.metric("UF mais cara", mais_cara["uf"], f"R$ {mais_cara['preco_medio']:.2f}".replace(".", ","), delta_color="off")
c3.metric("UF mais barata", mais_barata["uf"], f"R$ {mais_barata['preco_medio']:.2f}".replace(".", ","), delta_color="off")
c4.metric("Postos pesquisados", f"{int(atual['qtd_revendas'].sum()):,}".replace(",", "."))

# ---------------- Evolução ----------------
st.subheader("Evolução do preço médio")
evolucao = dados[dados["uf"].isin(ufs)] if ufs else dados
fig = px.line(evolucao, x="mes", y="preco_medio", color="uf", markers=True,
              labels={"mes": "", "preco_medio": "R$ por litro", "uf": "UF"})
fig.update_layout(hovermode="x unified", legend_title_text="")
st.plotly_chart(fig, width="stretch")

col_a, col_b = st.columns(2)

# ---------------- Ranking de UFs ----------------
with col_a:
    st.subheader(f"Ranking de estados · {ultimo_mes:%m/%Y}")
    ranking = atual.sort_values("preco_medio")
    fig = px.bar(ranking, x="preco_medio", y="uf", orientation="h",
                 labels={"preco_medio": "R$ por litro", "uf": ""}, text_auto=".2f")
    fig.update_traces(marker_color="#E4572E")
    fig.update_layout(yaxis={"categoryorder": "total descending"}, height=420)
    st.plotly_chart(fig, width="stretch")

# ---------------- Bandeiras ----------------
with col_b:
    st.subheader("Bandeira vs média do estado")
    band = bandeiras[(bandeiras["produto"] == produto) & bandeiras["mes"].dt.date.between(inicio, fim)]
    band = (band.assign(peso=band["qtd_coletas"] * band["diferenca_pct_vs_uf"])
                .groupby("bandeira", as_index=False)[["peso", "qtd_coletas"]].sum())
    band["diferenca_pct"] = band["peso"] / band["qtd_coletas"]
    fig = px.bar(band.sort_values("diferenca_pct"), x="diferenca_pct", y="bandeira", orientation="h",
                 labels={"diferenca_pct": "% acima (+) ou abaixo (−) da média da UF", "bandeira": ""},
                 text_auto=".1f")
    fig.update_traces(marker_color=["#2E86AB" if v < 0 else "#E4572E" for v in band.sort_values("diferenca_pct")["diferenca_pct"]])
    fig.update_layout(height=420)
    st.plotly_chart(fig, width="stretch")

# ---------------- Municípios ----------------
st.subheader("Municípios mais baratos e mais caros")
uf_mun = st.selectbox("Estado", ufs_disponiveis, key="uf_mun")
mun = municipios[(municipios["produto"] == produto) & (municipios["uf"] == uf_mun)
                 & (municipios["mes"] == municipios["mes"].max())].sort_values("preco_medio")
if mun.empty:
    st.info("Sem municípios com coletas suficientes neste filtro.")
else:
    m1, m2 = st.columns(2)
    cols = {"municipio": "Município", "preco_medio": "Preço médio (R$)", "qtd_coletas": "Coletas"}
    m1.markdown("**Mais baratos**")
    m1.dataframe(mun.head(5)[list(cols)].rename(columns=cols), hide_index=True, width="stretch")
    m2.markdown("**Mais caros**")
    m2.dataframe(mun.tail(5).iloc[::-1][list(cols)].rename(columns=cols), hide_index=True, width="stretch")

st.divider()
st.caption("Desenvolvido por Anne · [GitHub](https://github.com/anneetwo)")
