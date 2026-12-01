# 📈 Dashboard de Preços de Combustíveis

![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?logo=plotly&logoColor=white)

Painel interativo para explorar os preços de combustíveis no Brasil por **estado, município, produto e bandeira**. É a camada de visualização do projeto [pipeline-combustiveis-anp](https://github.com/anneetwo/pipeline-combustiveis-anp).

🔗 **Acesse online:** [https://combustiveis-anne.streamlit.app](https://combustiveis-anne.streamlit.app)

![Dashboard de preços de combustíveis](docs/dashboard.png)

> Dados reais da ANP de jan/2025 a jun/2026 (1,2 milhão de coletas de preço).

## O que o painel responde

| Visão | Pergunta |
|---|---|
| **Indicadores** | Qual o preço médio hoje e quanto variou no período? Qual UF é a mais cara e a mais barata? |
| **Evolução** | Como o preço se comportou mês a mês em cada estado? |
| **Ranking de estados** | Onde o combustível é mais caro no último mês? |
| **Bandeiras** | Postos de bandeira cobram mais que postos de bandeira branca? Quanto? |
| **Municípios** | Dentro de um estado, quais cidades são as mais baratas e as mais caras? |

## Como os dados chegam aqui

```mermaid
flowchart LR
    A[ANP] --> B[pipeline-combustiveis-anp<br/>Python + dbt]
    B --> C[marts em CSV]
    C --> D[este dashboard<br/>Streamlit]
```

Os arquivos em `data/` são as tabelas finais (marts) geradas pelo pipeline. Para atualizar:

```bash
# no repositório do pipeline
make tudo
# depois copie os CSVs para cá
cp ../pipeline-combustiveis-anp/data/marts/*.csv data/
rm -f data/AMOSTRA_SINTETICA
```

> Os CSVs também ficam publicados em [`data/marts/`](https://github.com/anneetwo/pipeline-combustiveis-anp/tree/main/data/marts) no repositório do pipeline, atualizados todo mês por um GitHub Actions. Se o arquivo `data/AMOSTRA_SINTETICA` existir, o painel avisa que está mostrando dados de demonstração.

## Como executar

```bash
git clone https://github.com/anneetwo/dashboard-combustiveis.git
cd dashboard-combustiveis
pip install -r requirements.txt
streamlit run app.py
```

### Publicar de graça

1. Entre em [share.streamlit.io](https://share.streamlit.io) com sua conta do GitHub
2. **New app** → repositório `anneetwo/dashboard-combustiveis` → arquivo `app.py`
3. Copie o link gerado para o topo deste README

## Decisões de design

- **Filtros na barra lateral** e indicadores no topo: quem abre o painel vê a resposta principal em 5 segundos.
- **Média ponderada pelo número de coletas** nos indicadores nacionais, para estados com muitos postos não serem sub-representados.
- **Cores com significado** no gráfico de bandeiras: laranja = acima da média, azul = abaixo.

---

Feito por **Anne** · [GitHub](https://github.com/anneetwo)
