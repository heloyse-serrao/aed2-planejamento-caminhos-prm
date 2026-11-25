"""Testes das funções de visualização."""

import tempfile
import unittest
from pathlib import Path
from unittest import mock

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PathCollection

from backend.grafo import Grafo
from visualizacao.visualizacao import (
    desenhar_ambiente,
    desenhar_caminho,
    desenhar_prm,
    figura_comparativa,
    figura_individual,
    salvar_figura,
)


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
        self.grafo = Grafo()
        self.grafo.adicionar_vertice(0, (5, 5))
        self.grafo.adicionar_vertice(1, (30, 50))
        self.grafo.adicionar_vertice(2, (65, 55))
        self.grafo.adicionar_vertice(3, (95, 95))
        self.grafo.adicionar_aresta(0, 1, 51.478)
        self.grafo.adicionar_aresta(1, 2, 35.355)
        self.grafo.adicionar_aresta(2, 3, 50.0)
        self.grafo.adicionar_aresta(0, 2, 78.102)
        self.figuras = []

    def tearDown(self):
        for figura in self.figuras:
            plt.close(figura)

    def _desenhar_ambiente(self, ax=None):
        ax = desenhar_ambiente(self.mapa, ax=ax)
        self.figuras.append(ax.figure)
        return ax

    def _resultado(self, algoritmo, caminho_encontrado=True, caminho=None):
        if caminho is None:
            caminho = [0, 1, 2, 3] if caminho_encontrado else []

        if caminho_encontrado:
            distancia = sum(
                self.grafo.obter_peso(origem, destino)
                for origem, destino in zip(caminho, caminho[1:])
            )
            vertices_no_caminho = len(caminho)
            arestas_no_caminho = max(len(caminho) - 1, 0)
        else:
            distancia = None
            vertices_no_caminho = 0
            arestas_no_caminho = 0
        ordem_visita = caminho.copy() if caminho_encontrado else [0, 1]

        return {
            "algoritmo": algoritmo,
            "encontrou_caminho": caminho_encontrado,
            "ordem_visita": ordem_visita,
            "vertices_visitados": len(ordem_visita),
            "caminho": caminho,
            "vertices_no_caminho": vertices_no_caminho,
            "arestas_no_caminho": arestas_no_caminho,
            "distancia_total": distancia,
            "tempo_execucao": 0.01,
        }

    def _resultados(self, algoritmo_sem_caminho=None):
        resultados = [
            self._resultado("BFS", caminho=[0, 1, 2, 3]),
            self._resultado("DFS", caminho=[0, 2, 3]),
            self._resultado("Dijkstra", caminho=[0, 2, 3]),
        ]

        if algoritmo_sem_caminho is not None:
            resultados = [
                self._resultado(
                    resultado["algoritmo"],
                    caminho_encontrado=(
                        resultado["algoritmo"] != algoritmo_sem_caminho
                    ),
                    caminho=(
                        resultado["caminho"]
                        if resultado["algoritmo"] != algoritmo_sem_caminho
                        else []
                    ),
                )
                for resultado in resultados
            ]

        return resultados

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

    def test_desenhar_prm_adiciona_arestas_e_vertices(self):
        figura, ax = plt.subplots()
        self.figuras.append(figura)

        desenhar_prm(self.grafo, ax)

        colecao_arestas = next(
            colecao
            for colecao in ax.collections
            if isinstance(colecao, LineCollection)
        )
        colecao_vertices = next(
            colecao
            for colecao in ax.collections
            if isinstance(colecao, PathCollection)
        )

        self.assertEqual(
            len(colecao_arestas.get_segments()),
            self.grafo.quantidade_arestas()
        )
        self.assertEqual(
            len(colecao_vertices.get_offsets()),
            self.grafo.quantidade_vertices()
        )

    def test_desenhar_caminho_vazio_ou_none_nao_adiciona_artistas(self):
        figura, ax = plt.subplots()
        self.figuras.append(figura)
        artistas_iniciais = (len(ax.lines), len(ax.collections))

        desenhar_caminho(self.grafo, None, "blue", "Caminho", ax)
        desenhar_caminho(self.grafo, [], "blue", "Caminho", ax)

        self.assertEqual(
            (len(ax.lines), len(ax.collections)),
            artistas_iniciais
        )

    def test_figura_individual_salva_png_com_caminho(self):
        resultado = self._resultado("BFS", caminho=[0, 1, 2, 3])

        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "bfs.png"
            caminho_salvo = figura_individual(
                self.mapa,
                self.grafo,
                resultado,
                "BFS",
                caminho,
            )

            self.assertEqual(caminho_salvo, caminho)
            self.assertTrue(caminho.is_file())

    def test_figura_individual_salva_png_sem_caminho(self):
        resultado = self._resultado("DFS", caminho_encontrado=False)

        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "dfs.png"
            caminho_salvo = figura_individual(
                self.mapa,
                self.grafo,
                resultado,
                "DFS",
                caminho,
            )

            self.assertEqual(caminho_salvo, caminho)
            self.assertTrue(caminho.is_file())

    def test_figura_comparativa_salva_png_com_tres_paineis(self):
        resultados = self._resultados()

        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "comparativa.png"
            with mock.patch(
                "visualizacao.visualizacao.salvar_figura",
                wraps=salvar_figura,
            ) as salvar:
                caminho_salvo = figura_comparativa(
                    self.mapa,
                    self.grafo,
                    resultados,
                    caminho,
                )
                figura = salvar.call_args.args[0]

            self.assertEqual(caminho_salvo, caminho)
            self.assertTrue(caminho.is_file())
            self.assertEqual(len(figura.axes), 3)

    def test_figura_comparativa_marca_apenas_um_algoritmo_sem_caminho(self):
        resultados = self._resultados(algoritmo_sem_caminho="DFS")

        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "comparativa-sem-dfs.png"
            with mock.patch(
                "visualizacao.visualizacao.salvar_figura",
                wraps=salvar_figura,
            ) as salvar:
                figura_comparativa(
                    self.mapa,
                    self.grafo,
                    resultados,
                    caminho,
                )
                figura = salvar.call_args.args[0]

            paineis_sem_caminho = [
                ax
                for ax in figura.axes
                if "Nenhum caminho encontrado" in ax.get_title()
            ]

            self.assertTrue(caminho.is_file())
            self.assertEqual(len(paineis_sem_caminho), 1)
            self.assertTrue(
                any(
                    texto.get_text() == "Nenhum caminho encontrado"
                    for texto in paineis_sem_caminho[0].texts
                )
            )


if __name__ == "__main__":
    unittest.main()
