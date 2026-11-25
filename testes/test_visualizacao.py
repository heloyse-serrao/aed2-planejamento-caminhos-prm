"""Testes das funções de visualização."""

import tempfile
import unittest
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from visualizacao.visualizacao import desenhar_ambiente, salvar_figura


class TestVisualizacao(unittest.TestCase):

    def setUp(self):
        self.mapa = {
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
        self.figuras = []

    def tearDown(self):
        for figura in self.figuras:
            plt.close(figura)

    def _desenhar_ambiente(self, ax=None):
        ax = desenhar_ambiente(self.mapa, ax=ax)
        self.figuras.append(ax.figure)
        return ax

    def test_desenhar_ambiente_cria_e_retorna_ax(self):
        ax = self._desenhar_ambiente()

        self.assertIsNotNone(ax)

    def test_desenhar_ambiente_usa_ax_existente(self):
        figura, ax = plt.subplots()
        self.figuras.append(figura)

        self.assertIs(self._desenhar_ambiente(ax=ax), ax)

    def test_desenhar_ambiente_define_limites_e_obstaculos(self):
        ax = self._desenhar_ambiente()

        self.assertEqual(ax.get_xlim(), (0, 100))
        self.assertEqual(ax.get_ylim(), (0, 100))
        self.assertEqual(
            len(ax.patches),
            len(self.mapa["obstaculos"])
        )

    def test_salvar_figura_cria_pasta_e_arquivo_png(self):
        ax = self._desenhar_ambiente()

        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "subpasta" / "ambiente.png"
            salvar_figura(ax.figure, caminho)

            self.assertTrue(caminho.is_file())
            self.assertTrue(
                caminho.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
            )


if __name__ == "__main__":
    unittest.main()
