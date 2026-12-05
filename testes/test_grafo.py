"""Testes automatizados da estrutura do grafo."""

import unittest

from backend.grafo import Grafo


class TestGrafo(unittest.TestCase):

    def setUp(self):
        self.grafo = Grafo()

    def test_grafo_vazio(self):
        self.assertEqual(self.grafo.vertices, {})
        self.assertEqual(self.grafo.adjacencias, {})

    def test_adicionar_vertice(self):
        self.grafo.adicionar_vertice(0, (5, 5))

        self.assertEqual(
            self.grafo.vertices[0],
            (5, 5)
        )

        self.assertEqual(
            self.grafo.adjacencias[0],
            []
        )

    def test_adicionar_multiplos_vertices(self):
        self.grafo.adicionar_vertice(0, (5, 5))
        self.grafo.adicionar_vertice(1, (95, 95))
        self.grafo.adicionar_vertice(2, (30, 40))

        self.assertEqual(len(self.grafo.vertices), 3)
        self.assertEqual(len(self.grafo.adjacencias), 3)

    def test_vertice_duplicado(self):
        self.grafo.adicionar_vertice(0, (5, 5))

        with self.assertRaises(ValueError):
            self.grafo.adicionar_vertice(0, (10, 10))

        self.assertEqual(
            self.grafo.vertices[0],
            (5, 5)
        )

    def test_adicionar_aresta(self):
        self.grafo.adicionar_vertice(0, (0, 0))
        self.grafo.adicionar_vertice(1, (3, 4))

        self.grafo.adicionar_aresta(0, 1, 5.0)

        self.assertIn(
            (1, 5.0),
            self.grafo.adjacencias[0]
        )

        self.assertIn(
            (0, 5.0),
            self.grafo.adjacencias[1]
        )

    def test_aresta_duplicada(self):
        self.grafo.adicionar_vertice(0, (0, 0))
        self.grafo.adicionar_vertice(1, (3, 4))

        self.grafo.adicionar_aresta(0, 1, 5.0)
        self.grafo.adicionar_aresta(0, 1, 5.0)
        self.grafo.adicionar_aresta(1, 0, 5.0)

        self.assertEqual(
            len(self.grafo.adjacencias[0]), 1
        )

        self.assertEqual(
            len(self.grafo.adjacencias[1]), 1
        )

    def test_laco(self):
        self.grafo.adicionar_vertice(0, (0, 0))

        with self.assertRaises(ValueError):
            self.grafo.adicionar_aresta(0, 0, 5.0)

        self.assertEqual(
            self.grafo.adjacencias[0], []
        )

    def test_origem_inexistente(self):
        self.grafo.adicionar_vertice(1, (3, 4))

        with self.assertRaises(ValueError):
            self.grafo.adicionar_aresta(0, 1, 5.0)

    def test_destino_inexistente(self):
        self.grafo.adicionar_vertice(0, (0, 0))

        with self.assertRaises(ValueError):
            self.grafo.adicionar_aresta(0, 1, 5.0)

    def test_peso_invalido(self):
        self.grafo.adicionar_vertice(0, (0, 0))
        self.grafo.adicionar_vertice(1, (3, 4))

        for peso in (-5, 0, float("inf"), float("nan")):
            with self.subTest(peso=peso):
                with self.assertRaises(ValueError):
                    self.grafo.adicionar_aresta(0, 1, peso)

        self.assertEqual(
            self.grafo.adjacencias[0], []
        )

        self.assertEqual(
            self.grafo.adjacencias[1], []
        )

    def test_obter_vizinhos(self):
        self.grafo.adicionar_vertice(0, (0, 0))
        self.grafo.adicionar_vertice(1, (3, 4))

        self.grafo.adicionar_aresta(0, 1, 5.0)

        self.assertEqual(
            self.grafo.obter_vizinhos(0),
            [(1, 5.0)]
        )

    def test_obter_vizinhos_isolado(self):
        self.grafo.adicionar_vertice(0, (0, 0))

        self.assertEqual(
            self.grafo.obter_vizinhos(0),
            []
        )

    def test_obter_vizinhos_inexistente(self):
        with self.assertRaises(ValueError):
            self.grafo.obter_vizinhos(99)

    def test_protecao_lista_adjacencia(self):
        self.grafo.adicionar_vertice(0, (0, 0))
        self.grafo.adicionar_vertice(1, (3, 4))

        self.grafo.adicionar_aresta(0, 1, 5.0)

        vizinhos = self.grafo.obter_vizinhos(0)
        vizinhos.clear()

        self.assertEqual(
            self.grafo.obter_vizinhos(0),
            [(1, 5.0)]
        )

    def test_obter_peso(self):
        self.grafo.adicionar_vertice(0, (0, 0))
        self.grafo.adicionar_vertice(1, (3, 4))

        self.grafo.adicionar_aresta(0, 1, 5.0)

        self.assertEqual(
            self.grafo.obter_peso(0, 1),
            5.0
        )

        self.assertEqual(
            self.grafo.obter_peso(1, 0),
            5.0
        )

    def test_obter_peso_aresta_inexistente(self):
        self.grafo.adicionar_vertice(0, (0, 0))
        self.grafo.adicionar_vertice(1, (3, 4))

        with self.assertRaises(ValueError):
            self.grafo.obter_peso(0, 1)

    def test_obter_peso_vertice_inexistente(self):
        self.grafo.adicionar_vertice(0, (0, 0))

        with self.assertRaises(ValueError):
            self.grafo.obter_peso(0, 99)

    def test_quantidade_vertices(self):
        self.grafo.adicionar_vertice(0, (0, 0))
        self.grafo.adicionar_vertice(1, (3, 4))
        self.grafo.adicionar_vertice(2, (6, 8))

        self.assertEqual(
            self.grafo.quantidade_vertices(),
            3
        )

    def test_quantidade_arestas(self):
        self.grafo.adicionar_vertice(0, (0, 0))
        self.grafo.adicionar_vertice(1, (3, 4))
        self.grafo.adicionar_vertice(2, (6, 8))

        self.grafo.adicionar_aresta(0, 1, 5.0)
        self.grafo.adicionar_aresta(1, 2, 5.0)

        self.assertEqual(
            self.grafo.quantidade_arestas(),
            2
        )

    def test_contagem_sem_duplicatas(self):
        self.grafo.adicionar_vertice(0, (0, 0))
        self.grafo.adicionar_vertice(1, (3, 4))

        self.grafo.adicionar_aresta(0, 1, 5.0)
        self.grafo.adicionar_aresta(1, 0, 5.0)

        self.assertEqual(
            self.grafo.quantidade_arestas(),
            1
        )

    def test_grau_medio(self):
        self.grafo.adicionar_vertice(0, (0, 0))
        self.grafo.adicionar_vertice(1, (3, 4))
        self.grafo.adicionar_vertice(2, (6, 8))

        self.grafo.adicionar_aresta(0, 1, 5.0)
        self.grafo.adicionar_aresta(1, 2, 5.0)

        self.assertAlmostEqual(
            self.grafo.grau_medio(),
            4 / 3
        )

    def test_metricas_grafo_vazio(self):
        self.assertEqual(
            self.grafo.quantidade_vertices(), 0
        )

        self.assertEqual(
            self.grafo.quantidade_arestas(), 0
        )

        self.assertEqual(
            self.grafo.grau_medio(), 0.0
        )

    def test_aresta_duplicada_preserva_peso_original(self):
        self.grafo.adicionar_vertice(0, (0, 0))
        self.grafo.adicionar_vertice(1, (3, 4))

        self.grafo.adicionar_aresta(0, 1, 5.0)
        self.grafo.adicionar_aresta(0, 1, 10.0)
        self.grafo.adicionar_aresta(1, 0, 15.0)

        self.assertEqual(
            self.grafo.obter_peso(0, 1), 5.0
        )

        self.assertEqual(
            self.grafo.obter_peso(1, 0), 5.0
        )

        self.assertEqual(
            self.grafo.quantidade_arestas(), 1
        )

    def test_metricas_vertices_sem_arestas(self):
        self.grafo.adicionar_vertice(0, (0, 0))
        self.grafo.adicionar_vertice(1, (3, 4))
        self.grafo.adicionar_vertice(2, (6, 8))

        self.assertEqual(
            self.grafo.quantidade_vertices(), 3
        )

        self.assertEqual(
            self.grafo.quantidade_arestas(), 0
        )

        self.assertEqual(
            self.grafo.grau_medio(), 0.0
        )

    def test_grau_medio_com_vertice_isolado(self):
        self.grafo.adicionar_vertice(0, (0, 0))
        self.grafo.adicionar_vertice(1, (3, 4))
        self.grafo.adicionar_vertice(2, (6, 8))

        self.grafo.adicionar_aresta(0, 1, 5.0)

        self.assertAlmostEqual(
            self.grafo.grau_medio(), 2 / 3
        )

    def test_consistencia_grafo_nao_direcionado(self):
        self.grafo.adicionar_vertice(0, (0, 0))
        self.grafo.adicionar_vertice(1, (3, 4))
        self.grafo.adicionar_vertice(2, (6, 8))

        self.grafo.adicionar_aresta(0, 1, 5.0)
        self.grafo.adicionar_aresta(1, 2, 5.0)
        self.grafo.adicionar_aresta(0, 2, 10.0)

        for origem in self.grafo.vertices:
            for destino, peso in self.grafo.obter_vizinhos(origem):
                with self.subTest(
                    origem=origem,
                    destino=destino
                ):
                    self.assertIn(
                        (origem, peso),
                        self.grafo.obter_vizinhos(destino)
                    )
        
if __name__ == "__main__":
    unittest.main()