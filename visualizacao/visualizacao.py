"""Funções para desenhar o ambiente do mapa."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle


CORES_ALGORITMOS = {
    "BFS": "#0072B2",
    "DFS": "#E69F00",
    "Dijkstra": "#CC79A7",
}


def _coletar_handles_legenda(eixos):
    """Reúne uma única entrada de legenda para cada elemento."""
    handles_por_rotulo = {}

    for ax in eixos:
        handles, rotulos = ax.get_legend_handles_labels()
        for handle, rotulo in zip(handles, rotulos):
            if rotulo and not rotulo.startswith("_"):
                handles_por_rotulo.setdefault(rotulo, handle)

    if "Obstáculos" not in handles_por_rotulo:
        handles_por_rotulo["Obstáculos"] = Patch(
            facecolor="gray",
            edgecolor="gray",
        )

    return list(handles_por_rotulo.values()), list(handles_por_rotulo.keys())


def _atualizar_legenda(ax):
    """Atualiza a legenda do eixo sem repetir seus elementos."""
    handles, rotulos = _coletar_handles_legenda([ax])
    ax.legend(handles, rotulos, fontsize=8, loc="upper left",
              bbox_to_anchor=(1.02, 1))


def _normalizar_algoritmo(nome_algoritmo):
    """Retorna o nome padronizado do algoritmo."""
    for nome in CORES_ALGORITMOS:
        if nome_algoritmo.casefold() == nome.casefold():
            return nome

    raise ValueError(f"Algoritmo não suportado: {nome_algoritmo}")


def _desenhar_resultado(mapa, grafo, resultado, nome_algoritmo, ax):
    """Desenha o resultado de um algoritmo em um eixo."""
    algoritmo = _normalizar_algoritmo(nome_algoritmo)
    algoritmo_resultado = _normalizar_algoritmo(resultado["algoritmo"])

    if algoritmo != algoritmo_resultado:
        raise ValueError(
            "O nome do algoritmo não corresponde ao resultado informado."
        )

    desenhar_ambiente(mapa, ax=ax)
    desenhar_prm(grafo, ax)

    if resultado["encontrou_caminho"]:
        desenhar_caminho(
            grafo,
            resultado["caminho"],
            CORES_ALGORITMOS[algoritmo],
            f"Caminho {algoritmo}",
            ax,
        )
        ax.set_title(
            f"{algoritmo} — {resultado['arestas_no_caminho']} arestas, "
            f"distância {resultado['distancia_total']:.2f}"
        )
    else:
        ax.text(
            0.5,
            0.5,
            "Nenhum caminho encontrado",
            transform=ax.transAxes,
            ha="center",
            va="center",
            color="black",
            fontweight="bold",
            bbox={"facecolor": "white", "alpha": 0.8},
            zorder=5,
        )
        ax.set_title(f"{algoritmo} — Nenhum caminho encontrado")

    _atualizar_legenda(ax)


def _salvar_e_fechar(fig, caminho):
    """Salva a figura e a fecha, devolvendo o caminho utilizado."""
    try:
        salvar_figura(fig, caminho)
        return caminho
    finally:
        plt.close(fig)


def desenhar_ambiente(mapa, ax=None):
    """Desenha o mapa, os obstáculos e as posições inicial e objetivo."""
    if ax is None:
        _, ax = plt.subplots()

    for indice, obstaculo in enumerate(mapa["obstaculos"]):
        ax.add_patch(
            Rectangle(
                (obstaculo["x"], obstaculo["y"]),
                obstaculo["largura"],
                obstaculo["altura"],
                facecolor="gray",
                edgecolor="gray",
                alpha=0.8,
                label="Obstáculos" if indice == 0 else "_nolegend_",
            )
        )

    inicio_x, inicio_y = mapa["inicio"]
    objetivo_x, objetivo_y = mapa["objetivo"]

    ax.scatter(
        inicio_x,
        inicio_y,
        color="green",
        label="Início (S)",
        zorder=4,
    )
    ax.annotate(
        "S",
        (inicio_x, inicio_y),
        xytext=(5, 5),
        textcoords="offset points",
        color="green",
        fontweight="bold",
        zorder=5,
    )
    ax.scatter(
        objetivo_x,
        objetivo_y,
        color="red",
        label="Objetivo (G)",
        zorder=4,
    )
    ax.annotate(
        "G",
        (objetivo_x, objetivo_y),
        xytext=(5, 5),
        textcoords="offset points",
        color="red",
        fontweight="bold",
        zorder=5,
    )

    ax.set_xlim(0, mapa["largura"])
    ax.set_ylim(0, mapa["altura"])
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_title("Ambiente e obstáculos")
    ax.set_axisbelow(True)
    ax.grid(True, color="gray", linestyle="--", linewidth=0.5, alpha=0.4)
    _atualizar_legenda(ax)

    return ax


def desenhar_prm(grafo, ax):
    """Desenha as arestas e os vértices do grafo PRM."""
    segmentos = []
    for origem, vizinhos in grafo.adjacencias.items():
        for destino, _ in vizinhos:
            if origem < destino:
                segmentos.append(
                    (grafo.vertices[origem], grafo.vertices[destino])
                )

    ax.add_collection(
        LineCollection(
            segmentos,
            colors="#B8B8B8",
            linewidths=0.7,
            label="Arestas do PRM",
            zorder=1,
        )
    )

    coordenadas = list(grafo.vertices.values())
    ax.scatter(
        [ponto[0] for ponto in coordenadas],
        [ponto[1] for ponto in coordenadas],
        color="#555555",
        s=12,
        label="Vértices do PRM",
        zorder=2,
    )
    _atualizar_legenda(ax)

    return ax


def desenhar_caminho(grafo, caminho, cor, rotulo, ax):
    """Destaca em um eixo o caminho indicado por identificadores."""
    if caminho is None or not caminho:
        return ax

    coordenadas = [grafo.vertices[id_vertice] for id_vertice in caminho]
    ax.plot(
        [ponto[0] for ponto in coordenadas],
        [ponto[1] for ponto in coordenadas],
        color=cor,
        linewidth=2.8,
        marker="o",
        markersize=4,
        label=rotulo,
        zorder=3,
    )
    _atualizar_legenda(ax)

    return ax


def figura_individual(
    mapa,
    grafo,
    resultado,
    nome_algoritmo,
    caminho_arquivo=None,
):
    """Salva a visualização de um algoritmo e devolve seu caminho."""
    algoritmo = _normalizar_algoritmo(nome_algoritmo)
    if caminho_arquivo is None:
        caminho_arquivo = Path("resultados/imagens") / (
            f"{algoritmo.casefold()}.png"
        )
    else:
        caminho_arquivo = Path(caminho_arquivo)

    fig, ax = plt.subplots(figsize=(8, 6))
    _desenhar_resultado(
        mapa,
        grafo,
        resultado,
        algoritmo,
        ax,
    )

    return _salvar_e_fechar(fig, caminho_arquivo)


def figura_comparativa(mapa, grafo, resultados, caminho_arquivo=None):
    """Salva a comparação de BFS, DFS e Dijkstra no mesmo grafo."""
    resultados_por_algoritmo = {}
    for resultado in resultados:
        algoritmo = _normalizar_algoritmo(resultado["algoritmo"])
        if algoritmo in resultados_por_algoritmo:
            raise ValueError(f"Resultado duplicado para {algoritmo}.")
        resultados_por_algoritmo[algoritmo] = resultado

    if set(resultados_por_algoritmo) != set(CORES_ALGORITMOS):
        raise ValueError(
            "São necessários resultados de BFS, DFS e Dijkstra."
        )

    if caminho_arquivo is None:
        caminho_arquivo = Path("resultados/imagens/comparativa.png")
    else:
        caminho_arquivo = Path(caminho_arquivo)

    fig, eixos = plt.subplots(1, 3, figsize=(18, 6))
    for ax, algoritmo in zip(eixos, CORES_ALGORITMOS):
        _desenhar_resultado(
            mapa,
            grafo,
            resultados_por_algoritmo[algoritmo],
            algoritmo,
            ax,
        )
        legenda = ax.get_legend()
        if legenda is not None:
            legenda.remove()

    handles, rotulos = _coletar_handles_legenda(eixos)
    fig.legend(
        handles,
        rotulos,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.01),
        ncol=4,
        fontsize=8,
    )
    fig.tight_layout(rect=(0, 0.12, 1, 1))

    return _salvar_e_fechar(fig, caminho_arquivo)


def salvar_figura(fig, caminho="resultados/imagens/ambiente.png"):
    """Cria a pasta de destino e salva a figura em PNG."""
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho, format="png", bbox_inches="tight")
