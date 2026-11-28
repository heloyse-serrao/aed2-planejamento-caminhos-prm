"""Testes dos gráficos dos experimentos."""

import tempfile
import unittest
from pathlib import Path
from unittest import mock

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

import experimentos.graficos as graficos
from experimentos.graficos import (
    grafico_amostras_arestas,
    grafico_amostras_grau_medio,
    grafico_amostras_visitados,
    gerar_graficos_n,
)


class TestGraficosExperimentais(unittest.TestCase):

    def setUp(self):
        self.linhas = [
            {
                "experimento": "A",
                "n": 50,
                "k": 5,
                "algoritmo": "BFS",
                "arestas": 10.0,
                "grau_medio": 1.2,
                "vertices_visitados": 12.0,
            },
            {
                "experimento": "A",
                "n": 50,
                "k": 5,
                "algoritmo": "DFS",
                "arestas": 10.0,
                "grau_medio": 1.2,
                "vertices_visitados": 8.0,
            },
            {
                "experimento": "A",
                "n": 50,
                "k": 5,
                "algoritmo": "Dijkstra",
                "arestas": 10.0,
                "grau_medio": 1.2,
                "vertices_visitados": 6.0,
            },
            {
                "experimento": "A",
                "n": 100,
                "k": 5,
                "algoritmo": "BFS",
                "arestas": 20.0,
                "grau_medio": 1.4,
                "vertices_visitados": 20.0,
            },
            {
                "experimento": "A",
                "n": 100,
                "k": 5,
                "algoritmo": "DFS",
                "arestas": 20.0,
                "grau_medio": 1.4,
                "vertices_visitados": 15.0,
            },
            {
                "experimento": "A",
                "n": 100,
                "k": 5,
                "algoritmo": "Dijkstra",
                "arestas": 20.0,
                "grau_medio": 1.4,
                "vertices_visitados": 12.0,
            },
            {
                "experimento": "B",
                "n": 200,
                "k": 2,
                "algoritmo": "BFS",
                "arestas": 999.0,
                "grau_medio": 99.0,
                "vertices_visitados": 999.0,
            },
        ]

    def tearDown(self):
        plt.close("all")

    def _inspecionar_grafico(self, funcao, nome, linhas=None):
        if linhas is None:
            linhas = self.linhas
        with tempfile.TemporaryDirectory() as diretorio:
            with mock.patch(
                "experimentos.graficos._salvar_grafico",
                wraps=graficos._salvar_grafico,
            ) as salvar:
                caminho = funcao(linhas, diretorio)
                figura = salvar.call_args.args[0]

            self.assertEqual(caminho.name, nome)
            self.assertTrue(caminho.is_file())
            return figura

    def test_grafico_amostras_arestas_cria_png_e_tem_uma_linha(self):
        figura = self._inspecionar_grafico(
            grafico_amostras_arestas,
            "amostras_arestas.png",
        )
        ax = figura.axes[0]

        self.assertEqual(len(ax.lines), 1)
        self.assertEqual(ax.get_xticks().tolist(), [50, 100])
        self.assertEqual(ax.lines[0].get_xdata().tolist(), [50, 100])
        self.assertIsNone(ax.get_legend())

    def test_grafico_amostras_grau_medio_cria_png_e_ticks(self):
        figura = self._inspecionar_grafico(
            grafico_amostras_grau_medio,
            "amostras_grau_medio.png",
        )

        self.assertEqual(figura.axes[0].get_xticks().tolist(), [50, 100])
        self.assertEqual(len(figura.axes[0].lines), 1)

    def test_grafico_amostras_visitados_cria_png_com_tres_linhas(self):
        figura = self._inspecionar_grafico(
            grafico_amostras_visitados,
            "amostras_visitados.png",
        )
        ax = figura.axes[0]

        self.assertEqual(len(ax.lines), 3)
        self.assertEqual(ax.get_xticks().tolist(), [50, 100])
        self.assertEqual(
            [linha.get_label() for linha in ax.lines],
            ["BFS", "DFS", "Dijkstra"],
        )
        self.assertIsNotNone(ax.get_legend())

    def test_linhas_de_b_sao_ignoradas(self):
        apenas_b = [
            linha for linha in self.linhas
            if linha["experimento"] == "B"
        ]

        with tempfile.TemporaryDirectory() as diretorio:
            self.assertEqual(gerar_graficos_n(apenas_b, diretorio), [])
            self.assertEqual(list(Path(diretorio).iterdir()), [])

    def test_gerar_graficos_n_devolve_tres_caminhos(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminhos = gerar_graficos_n(self.linhas, diretorio)

            self.assertEqual(
                [caminho.name for caminho in caminhos],
                [
                    "amostras_arestas.png",
                    "amostras_grau_medio.png",
                    "amostras_visitados.png",
                ],
            )
            self.assertTrue(all(caminho.is_file() for caminho in caminhos))


if __name__ == "__main__":
    unittest.main()
