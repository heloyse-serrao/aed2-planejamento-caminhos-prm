"""Testes das buscas de demonstração."""

import unittest

from backend.grafo import Grafo
from interface.buscas_demo import busca_bfs, busca_dfs, busca_dijkstra


BUSCAS = (
    ("BFS", busca_bfs),
    ("DFS", busca_dfs),
    ("Dijkstra", busca_dijkstra),
)


def grafo_com_caminho():
    grafo = Grafo()
    for vertice in range(3):
        grafo.adicionar_vertice(vertice, (float(vertice), 0.0))
    grafo.adicionar_aresta(0, 1, 10.0)
    grafo.adicionar_aresta(0, 2, 1.0)
    grafo.adicionar_aresta(2, 1, 1.0)
    return grafo


def grafo_sem_caminho():
    grafo = Grafo()
    for vertice in range(3):
        grafo.adicionar_vertice(vertice, (float(vertice), 0.0))
    grafo.adicionar_aresta(0, 2, 1.0)
    return grafo


class TestBuscasDemo(unittest.TestCase):

    def test_cada_busca_encontra_caminho_e_retorna_contrato(self):
        grafo = grafo_com_caminho()
        campos = {
            "algoritmo",
            "encontrou_caminho",
            "ordem_visita",
            "vertices_visitados",
            "caminho",
            "vertices_no_caminho",
            "arestas_no_caminho",
            "distancia_total",
            "tempo_execucao",
        }
        for nome, busca in BUSCAS:
            with self.subTest(algoritmo=nome):
                resultado = busca(grafo, 0, 1)
                self.assertEqual(set(resultado), campos)
                self.assertEqual(resultado["algoritmo"], nome)
                self.assertTrue(resultado["encontrou_caminho"])
                self.assertEqual(resultado["caminho"][0], 0)
                self.assertEqual(resultado["caminho"][-1], 1)
                self.assertEqual(
                    resultado["vertices_visitados"],
                    len(resultado["ordem_visita"]),
                )

    def test_cada_busca_sem_caminho_retorna_distancia_none(self):
        grafo = grafo_sem_caminho()
        for nome, busca in BUSCAS:
            with self.subTest(algoritmo=nome):
                resultado = busca(grafo, 0, 1)
                self.assertFalse(resultado["encontrou_caminho"])
                self.assertEqual(resultado["caminho"], [])
                self.assertEqual(resultado["vertices_no_caminho"], 0)
                self.assertEqual(resultado["arestas_no_caminho"], 0)
                self.assertIsNone(resultado["distancia_total"])

    def test_bfs_minimiza_arestas_e_dijkstra_minimiza_distancia(self):
        grafo = grafo_com_caminho()
        resultado_bfs = busca_bfs(grafo, 0, 1)
        resultado_dijkstra = busca_dijkstra(grafo, 0, 1)

        self.assertEqual(resultado_bfs["arestas_no_caminho"], 1)
        self.assertEqual(resultado_dijkstra["arestas_no_caminho"], 2)
        self.assertEqual(resultado_bfs["distancia_total"], 10.0)
        self.assertEqual(resultado_dijkstra["distancia_total"], 2.0)


if __name__ == "__main__":
    unittest.main()
