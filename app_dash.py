import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.pyplot import grid
import seaborn as sns
import numpy as np
import io
import base64
from dash import Dash, html

# Carregar os dados
data = pd.read_csv('ecommerce_estatistica.csv')

# Visualizar os dados
#print(data.head())

# Visualizar as colunas
#print(data.columns)

# Visualizar as informações do DataFrame
#print(data.info())

# Funçao para normalizar a coluna Qtd_Vendidos
def converter(valor):
    # transforma em string, remove "+" e padroniza
    v = str(valor).lower().replace("+", "").strip()

    # caso tenha "mil"
    if "mil" in v:
        numero = v.replace("mil", "").strip()
        return int(numero) * 1000

    # caso seja número normal
    return int(v)


# Funçao para normalizar a coluna Qtd_Vendidos
def padronizar_temporada(valor):
    valor = str(valor).lower()
    if 'não definido' in valor:
        return 'Não definido'
    elif 'primavera' in valor and 'outono' in valor:
        return 'Primavera/Verão & Outono/Inverno'
    elif 'primavera' in valor:
        return 'Primavera/Verão'
    elif 'outono' in valor:
        return 'Outono/Inverno'
    else:
        return 'Não definido'


# Normalizando a coluna Qtd_Vendidos
data['Temporada_Padronizada'] = data['Temporada'].apply(padronizar_temporada)

# Normalizando a coluna Qtd_Vendidos
data['Qtd_Vendidos'] = data['Qtd_Vendidos'].apply(converter)

# Criando a coluna gênero com base nos gêneros que mais venderam e alterando os outros para 'Outros'
data['Categoria_Gênero'] = np.where(
    data['Gênero'].isin(['Masculino', 'Feminino', 'Sem gênero']),
    data['Gênero'],
    'Outros'
)

# Selecionando as top 5 categorias pelo total de vendas
top5 = (
    data.groupby("Marca")["Qtd_Vendidos"]
      .sum()
      .sort_values(ascending=False)
      .head(10)
)

df_pivot = data.pivot_table(
    index="Marca",
    columns="Temporada_Padronizada",
    values="Qtd_Vendidos",
    aggfunc="sum",
    fill_value=0
)   
top_5_marcas = (
    df_pivot
        .sum(axis=1)              # soma por linha (marca)
        .sort_values(ascending=False)
        .head(5)
        .index
)

df_top5 = df_pivot.loc[top_5_marcas]

# Convertendo em DataFrame para facilitar a ordenação no gráfico
df_top6= top5.reset_index()

# Funções para gerar os gráficos

def histograma(data):
    plt.figure(figsize=(10, 5))

    sns.histplot(
        data=data,
        x='Desconto',
        bins=20,
        kde=True,
        stat='count',
        common_norm=False,
        color='purple'
    )

    plt.xticks(np.arange(5, data['Desconto'].max() + 1, 5))
    plt.xlabel("Desconto")
    plt.ylabel("Frequência")
    plt.title("Distribuição dos descontos efetuados")
    plt.grid(True)
    plt.tight_layout()

    buffer = io.BytesIO()
    plt.savefig(buffer, format="png")
    plt.close()
    buffer.seek(0)

    img_base64 = base64.b64encode(buffer.read()).decode("utf-8")
    return f"data:image/png;base64,{img_base64}"

def grafico_barras(data):
    # Selecionando as top 10 marcas pelo total de vendas
    top10 = (
        data.groupby("Marca")["Qtd_Vendidos"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
    )

    # Convertendo para DataFrame
    df_top10 = top10.reset_index()

    plt.figure(figsize=(10, 5))

    sns.barplot(
        data=df_top10,
        x="Marca",
        y="Qtd_Vendidos",
        errorbar=None,
        order=df_top10.sort_values("Qtd_Vendidos", ascending=False)["Marca"],
        color="purple"
    )

    plt.title("Marcas que mais venderam")
    plt.xlabel("Marca")
    plt.ylabel("Quantidade de itens vendidos")
    plt.xticks(rotation=45)
    plt.tight_layout()

    buffer = io.BytesIO()
    plt.savefig(buffer, format="png")
    plt.close()
    buffer.seek(0)

    img_base64 = base64.b64encode(buffer.read()).decode("utf-8")
    return f"data:image/png;base64,{img_base64}"

def grafico_dispersao_preco_vendas(data):
    plt.figure(figsize=(8, 5))

    sns.scatterplot(
        data=data,
        x="Preço",
        y="Qtd_Vendidos",
        hue="Categoria_Gênero",
        style="Temporada_Padronizada",
        s=100
    )

    plt.title("Preço x Quantidade Vendidos")
    plt.xlabel("Preço")
    plt.ylabel("Quantidade Vendidos")

    plt.legend(
        title="Gênero / Temporada",
        bbox_to_anchor=(1.05, 1),
        loc="upper left"
    )

    plt.tight_layout()

    buffer = io.BytesIO()
    plt.savefig(buffer, format="png")
    plt.close()
    buffer.seek(0)

    img_base64 = base64.b64encode(buffer.read()).decode("utf-8")
    return f"data:image/png;base64,{img_base64}"

def mapa_calor_vendas(df_top5):
    plt.figure(figsize=(8, 5))

    sns.heatmap(
        df_top5.T,
        annot=True,
        fmt=".0f",
        cmap="YlOrRd",
        linewidths=0.5,
        linecolor="gray",
        cbar_kws={"label": "Quantidade Vendidos"}
    )

    plt.title("Mapa de Calor — Vendas por Marca e Temporada")
    plt.xlabel("Marca")
    plt.ylabel("Temporada")
    plt.xticks(rotation=0)
    plt.tight_layout()

    buffer = io.BytesIO()
    plt.savefig(buffer, format="png")
    plt.close()
    buffer.seek(0)

    img_base64 = base64.b64encode(buffer.read()).decode("utf-8")
    return f"data:image/png;base64,{img_base64}"
    
def grafico_pizza_participacao(data):
    # Total vendido por marca
    totais = (
        data.groupby("Marca")["Qtd_Vendidos"]
            .sum()
            .sort_values(ascending=False)
    )

    top5 = totais.head(5)
    outros = totais.iloc[5:].sum()

    valores = pd.concat([top5, pd.Series({"Outros": outros})])

    plt.figure(figsize=(6, 6))
    plt.pie(
        valores,
        labels=valores.index,
        autopct="%1.1f%%",
        startangle=90
    )

    plt.title("Participação Percentual de Vendas por Marca")
    plt.tight_layout()

    buffer = io.BytesIO()
    plt.savefig(buffer, format="png")
    plt.close()
    buffer.seek(0)

    img_base64 = base64.b64encode(buffer.read()).decode("utf-8")
    return f"data:image/png;base64,{img_base64}"

def grafico_densidade_preco(data):
    plt.figure(figsize=(8, 5))

    sns.kdeplot(
        data=data,
        x="Preço",
        fill=True
    )

    plt.title("Densidade de Preço dos Produtos")
    plt.xlabel("Preço")
    plt.ylabel("Densidade")
    plt.tight_layout()

    buffer = io.BytesIO()
    plt.savefig(buffer, format="png")
    plt.close()
    buffer.seek(0)

    img_base64 = base64.b64encode(buffer.read()).decode("utf-8")
    return f"data:image/png;base64,{img_base64}"

def grafico_regressao_preco_vendas(data):
    plt.figure(figsize=(8, 5))

    sns.regplot(
        data=data,
        x="Preço",
        y="Qtd_Vendidos",
        scatter_kws={"alpha": 0.4},
        line_kws={"color": "red"}
    )

    plt.title("Relação entre Preço e Quantidade Vendida")
    plt.xlabel("Preço")
    plt.ylabel("Quantidade Vendida")
    plt.tight_layout()

    buffer = io.BytesIO()
    plt.savefig(buffer, format="png")
    plt.close()
    buffer.seek(0)

    img_base64 = base64.b64encode(buffer.read()).decode("utf-8")
    return f"data:image/png;base64,{img_base64}"


app = Dash(__name__)

app.layout = html.Div([
    html.H2(
        "Análise de dados e-commerce",
        style={"textAlign": "center"}
    ),

    html.Div([
        html.Img(src=histograma(data)),
        html.Img(src=grafico_barras(data)),
        html.Img(src=grafico_dispersao_preco_vendas(data)),
        html.Img(src=mapa_calor_vendas(df_top5)),
        html.Img(src=grafico_pizza_participacao(data)),
        html.Img(src=grafico_densidade_preco(data)),
        html.Img(src=grafico_regressao_preco_vendas(data))
    ], style={
        "display": "flex",
        "flexDirection": "column",
        "alignItems": "center",
        "gap": "40px"
    })
])

app.run(debug=True)