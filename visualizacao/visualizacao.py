"""Funções para desenhar o ambiente do mapa."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle


def desenhar_ambiente(mapa, ax=None):
    """Desenha o mapa, os obstáculos e as posições inicial e objetivo."""
    if ax is None:
        _, ax = plt.subplots()

    for obstaculo in mapa["obstaculos"]:
        ax.add_patch(
            Rectangle(
                (obstaculo["x"], obstaculo["y"]),
                obstaculo["largura"],
                obstaculo["altura"],
                facecolor="gray",
                edgecolor="gray",
                alpha=0.8,
            )
        )

    inicio_x, inicio_y = mapa["inicio"]
    objetivo_x, objetivo_y = mapa["objetivo"]

    ax.scatter(inicio_x, inicio_y, color="green", zorder=2)
    ax.annotate(
        "S",
        (inicio_x, inicio_y),
        xytext=(5, 5),
        textcoords="offset points",
        color="green",
        fontweight="bold",
    )
    ax.scatter(objetivo_x, objetivo_y, color="red", zorder=2)
    ax.annotate(
        "G",
        (objetivo_x, objetivo_y),
        xytext=(5, 5),
        textcoords="offset points",
        color="red",
        fontweight="bold",
    )

    ax.set_xlim(0, mapa["largura"])
    ax.set_ylim(0, mapa["altura"])
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_title("Ambiente e obstáculos")
    ax.set_axisbelow(True)
    ax.grid(True, color="gray", linestyle="--", linewidth=0.5, alpha=0.4)
    ax.legend(
        handles=[
            Patch(facecolor="gray", edgecolor="gray", label="Obstáculos"),
            Line2D(
                [0],
                [0],
                marker="o",
                color="w",
                markerfacecolor="green",
                label="Início (S)",
            ),
            Line2D(
                [0],
                [0],
                marker="o",
                color="w",
                markerfacecolor="red",
                label="Objetivo (G)",
            ),
        ]
    )

    return ax


def salvar_figura(fig, caminho="resultados/imagens/ambiente.png"):
    """Cria a pasta de destino e salva a figura em PNG."""
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho, format="png", bbox_inches="tight")
