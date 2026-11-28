"""Gráficos do experimento A a partir de linhas agregadas.

Se houver vários grupos para o mesmo N, usa-se o menor k e, em empate,
a primeira linha na ordem BFS, DFS e Dijkstra.
"""

from pathlib import Path

import matplotlib.pyplot as plt

from visualizacao.visualizacao import CORES_ALGORITMOS


def _salvar_grafico(fig, pasta, nome):
    """Cria a pasta, salva a figura em PNG e a fecha."""
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    caminho = pasta / nome
    try:
        fig.savefig(caminho, format="png", bbox_inches="tight")
    finally:
        plt.close(fig)
    return caminho


def _linhas_experimento_a(linhas):
    """Filtra A e ordena por N, k e ordem dos algoritmos."""
    ordem = {
        algoritmo: indice
        for indice, algoritmo in enumerate(CORES_ALGORITMOS)
    }
    return sorted(
        (linha for linha in linhas if linha["experimento"] == "A"),
        key=lambda linha: (
            linha["n"],
            linha["k"],
            ordem.get(linha["algoritmo"], len(ordem)),
            linha["algoritmo"],
        ),
    )


def _primeira_linha_por_n(linhas):
    """Seleciona o primeiro grupo agregado de cada N."""
    por_n = {}
    for linha in _linhas_experimento_a(linhas):
        por_n.setdefault(linha["n"], linha)
    return [por_n[n] for n in sorted(por_n)]


def _configurar_eixo(ax, titulo, rotulo_y, valores_n):
    """Aplica título, rótulos, ticks e grade ao eixo."""
    ax.set_title(titulo)
    ax.set_xlabel("Número de amostras (N)")
    ax.set_ylabel(rotulo_y)
    ax.set_xticks(valores_n)
    ax.grid(True, linestyle="--", linewidth=0.5, alpha=0.4)


def grafico_amostras_arestas(linhas, pasta="resultados/graficos"):
    """Plota arestas médias, usando o primeiro grupo agregado de cada N."""
    dados = _primeira_linha_por_n(linhas)
    valores_n = [linha["n"] for linha in dados]
    fig, ax = plt.subplots()
    ax.plot(
        valores_n,
        [linha["arestas"] for linha in dados],
        marker="o",
    )
    _configurar_eixo(
        ax,
        "Número de arestas por amostras",
        "Média de arestas",
        valores_n,
    )
    return _salvar_grafico(fig, pasta, "amostras_arestas.png")


def grafico_amostras_grau_medio(linhas, pasta="resultados/graficos"):
    """Plota o grau médio, usando o primeiro grupo agregado de cada N."""
    dados = _primeira_linha_por_n(linhas)
    valores_n = [linha["n"] for linha in dados]
    fig, ax = plt.subplots()
    ax.plot(
        valores_n,
        [linha["grau_medio"] for linha in dados],
        marker="o",
    )
    _configurar_eixo(
        ax,
        "Grau médio por amostras",
        "Grau médio",
        valores_n,
    )
    return _salvar_grafico(fig, pasta, "amostras_grau_medio.png")


def grafico_amostras_visitados(linhas, pasta="resultados/graficos"):
    """Plota vértices visitados por N, com uma linha para cada algoritmo."""
    ordenadas = _linhas_experimento_a(linhas)
    por_algoritmo = {
        algoritmo: {}
        for algoritmo in CORES_ALGORITMOS
    }

    for linha in ordenadas:
        algoritmo = linha["algoritmo"]
        if algoritmo in por_algoritmo:
            por_algoritmo[algoritmo].setdefault(
                linha["n"],
                linha["vertices_visitados"],
            )

    fig, ax = plt.subplots()
    algoritmos_desenhados = 0
    valores_n = sorted(
        {
            n
            for dados in por_algoritmo.values()
            for n in dados
        }
    )
    for algoritmo, dados in por_algoritmo.items():
        if not dados:
            continue
        algoritmos_desenhados += 1
        amostras = sorted(dados)
        ax.plot(
            amostras,
            [dados[n] for n in amostras],
            marker="o",
            color=CORES_ALGORITMOS[algoritmo],
            label=algoritmo,
        )

    _configurar_eixo(
        ax,
        "Vértices visitados por algoritmo e amostras",
        "Média de vértices visitados",
        valores_n,
    )
    if algoritmos_desenhados > 1:
        ax.legend()

    return _salvar_grafico(fig, pasta, "amostras_visitados.png")


def gerar_graficos_n(linhas, pasta="resultados/graficos"):
    """Gera os três gráficos do experimento A, se houver dados."""
    if not any(linha["experimento"] == "A" for linha in linhas):
        return []

    return [
        grafico_amostras_arestas(linhas, pasta),
        grafico_amostras_grau_medio(linhas, pasta),
        grafico_amostras_visitados(linhas, pasta),
    ]
