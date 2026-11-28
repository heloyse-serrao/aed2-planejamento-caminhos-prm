"""Gráficos do experimento A a partir de linhas agregadas.

Se houver vários grupos para o mesmo N, usa-se o menor k e, em empate,
a primeira linha na ordem BFS, DFS e Dijkstra
"""

from pathlib import Path
import matplotlib.pyplot as plt
from statistics import mean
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
    return _linhas_experimento(linhas, "A")


def _linhas_experimento(linhas, experimento):
    """Filtra um experimento e ordena por N, k e algoritmo."""
    ordem = {
        algoritmo: indice
        for indice, algoritmo in enumerate(CORES_ALGORITMOS)
    }
    return sorted(
        (
            linha
            for linha in linhas
            if linha["experimento"] == experimento
        ),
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


def _primeira_linha_por_k(linhas):
    """Seleciona o primeiro grupo agregado de cada k no experimento B."""
    por_k = {}
    for linha in _linhas_experimento(linhas, "B"):
        por_k.setdefault(linha["k"], linha)
    return [por_k[k] for k in sorted(por_k)]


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


def grafico_amostras_distancia(linhas, pasta="resultados/graficos"):
    """Plota distâncias médias válidas de cada algoritmo no experimento A."""
    ordenadas = _linhas_experimento_a(linhas)
    valores_n = sorted({linha["n"] for linha in ordenadas})
    por_algoritmo = {
        algoritmo: {}
        for algoritmo in CORES_ALGORITMOS
    }

    for linha in ordenadas:
        distancia = linha["distancia_total"]
        algoritmo = linha["algoritmo"]
        if distancia is not None and algoritmo in por_algoritmo:
            por_algoritmo[algoritmo].setdefault(linha["n"], distancia)

    fig, ax = plt.subplots()
    linhas_desenhadas = 0
    for algoritmo, dados in por_algoritmo.items():
        if not dados:
            continue
        linhas_desenhadas += 1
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
        "Distância dos caminhos por amostras",
        "Distância média",
        valores_n,
    )
    if linhas_desenhadas > 1:
        ax.legend()
    if linhas_desenhadas == 0:
        ax.text(
            0.5,
            0.5,
            "Nenhum caminho encontrado",
            transform=ax.transAxes,
            ha="center",
            va="center",
        )

    return _salvar_grafico(fig, pasta, "amostras_distancia.png")


def grafico_amostras_tempo_construcao(
    linhas,
    pasta="resultados/graficos",
):
    """Plota tempo médio de construção em milissegundos por N."""
    dados = _primeira_linha_por_n(linhas)
    valores_n = [linha["n"] for linha in dados]
    fig, ax = plt.subplots()
    ax.plot(
        valores_n,
        [linha["tempo_construcao"] * 1000 for linha in dados],
        marker="o",
    )
    _configurar_eixo(
        ax,
        "Tempo de construção por amostras",
        "Tempo de construção (ms)",
        valores_n,
    )
    return _salvar_grafico(fig, pasta, "amostras_tempo_construcao.png")


def grafico_amostras_tempo_busca(linhas, pasta="resultados/graficos"):
    """Plota tempos médios de busca em milissegundos por algoritmo e N."""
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
                linha["tempo_busca"] * 1000,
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
        "Tempo de busca por algoritmo e amostras",
        "Tempo de busca (ms)",
        valores_n,
    )
    if algoritmos_desenhados > 1:
        ax.legend()

    return _salvar_grafico(fig, pasta, "amostras_tempo_busca.png")


def grafico_k_conectividade(linhas, pasta="resultados/graficos"):
    """Compara taxa de sucesso e métricas do grafo em função de k."""
    ordenadas = _linhas_experimento(linhas, "B")
    dados_grafo = _primeira_linha_por_k(linhas)
    taxas_por_k = {}
    for linha in ordenadas:
        taxas_por_k.setdefault(linha["k"], []).append(
            linha["taxa_sucesso"]
        )

    valores_k = [linha["k"] for linha in dados_grafo]
    taxas = [
        mean(taxas_por_k[k])
        for k in valores_k
    ]

    fig, eixos = plt.subplots(1, 3, figsize=(15, 5))
    eixos[0].plot(valores_k, taxas, marker="o")
    eixos[0].set_title("Taxa de sucesso")
    eixos[0].set_ylabel("Taxa de sucesso")
    eixos[0].set_ylim(0, 1.05)

    eixos[1].plot(
        valores_k,
        [linha["grau_medio"] for linha in dados_grafo],
        marker="o",
    )
    eixos[1].set_title("Grau médio")
    eixos[1].set_ylabel("Grau médio")

    eixos[2].plot(
        valores_k,
        [linha["arestas"] for linha in dados_grafo],
        marker="o",
    )
    eixos[2].set_title("Arestas")
    eixos[2].set_ylabel("Média de arestas")

    for ax in eixos:
        ax.set_xlabel("Número de vizinhos (k)")
        ax.set_xticks(valores_k)
        ax.grid(True, linestyle="--", linewidth=0.5, alpha=0.4)

    fig.suptitle("Influência de k na conectividade")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    return _salvar_grafico(fig, pasta, "k_conectividade.png")


def gerar_graficos_n(linhas, pasta="resultados/graficos"):
    """Gera os três gráficos do experimento A, se houver dados."""
    linhas = list(linhas)
    if not any(linha["experimento"] == "A" for linha in linhas):
        return []

    return [
        grafico_amostras_arestas(linhas, pasta),
        grafico_amostras_grau_medio(linhas, pasta),
        grafico_amostras_visitados(linhas, pasta),
    ]


def gerar_graficos_restantes(linhas, pasta="resultados/graficos"):
    """Gera os gráficos restantes para experimentos A e B disponíveis."""
    linhas = list(linhas)
    caminhos = []

    if any(linha["experimento"] == "A" for linha in linhas):
        caminhos.extend(
            [
                grafico_amostras_distancia(linhas, pasta),
                grafico_amostras_tempo_construcao(linhas, pasta),
                grafico_amostras_tempo_busca(linhas, pasta),
            ]
        )

    if any(linha["experimento"] == "B" for linha in linhas):
        caminhos.append(grafico_k_conectividade(linhas, pasta))

    return caminhos


def gerar_todos_graficos(linhas, pasta="resultados/graficos"):
    """Gera todos os gráficos N e os gráficos restantes disponíveis."""
    linhas = list(linhas)
    return (
        gerar_graficos_n(linhas, pasta)
        + gerar_graficos_restantes(linhas, pasta)
    )
