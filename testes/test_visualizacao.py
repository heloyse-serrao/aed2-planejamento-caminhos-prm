"""Testes das funções de visualização."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pytest

from visualizacao.visualizacao import desenhar_ambiente, salvar_figura


@pytest.fixture
def mapa_ficticio():
    """Retorna um mapa fictício no formato definido pelo contrato."""
    return {
        "largura": 100,
        "altura": 100,
        "inicio": (5, 5),
        "objetivo": (95, 95),
        "seed": 1,
        "obstaculos": [
            {"x": 20, "y": 30, "largura": 10, "altura": 15},
            {"x": 60, "y": 50, "largura": 20, "altura": 8},
        ],
    }


def test_desenhar_ambiente_cria_e_retorna_ax(mapa_ficticio):
    """Desenha em um eixo criado pela função e retorna esse eixo."""
    ax = desenhar_ambiente(mapa_ficticio)

    assert ax is not None
    plt.close(ax.figure)


def test_desenhar_ambiente_usa_ax_existente(mapa_ficticio):
    """Desenha no eixo fornecido e o retorna sem substituí-lo."""
    _, ax = plt.subplots()

    assert desenhar_ambiente(mapa_ficticio, ax=ax) is ax
    plt.close(ax.figure)


def test_desenhar_ambiente_define_limites_e_obstaculos(mapa_ficticio):
    """Define os limites do mapa e desenha todos os obstáculos."""
    ax = desenhar_ambiente(mapa_ficticio)

    assert ax.get_xlim() == (0, 100)
    assert ax.get_ylim() == (0, 100)
    assert len(ax.patches) == len(mapa_ficticio["obstaculos"])
    plt.close(ax.figure)


def test_salvar_figura_cria_pasta_e_arquivo_png(mapa_ficticio, tmp_path):
    """Cria a pasta de destino e salva um arquivo PNG."""
    ax = desenhar_ambiente(mapa_ficticio)
    caminho = tmp_path / "subpasta" / "ambiente.png"

    salvar_figura(ax.figure, caminho)

    assert caminho.is_file()
    assert caminho.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    plt.close(ax.figure)
