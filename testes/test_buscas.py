"""Testes das utilidades e da BFS."""

import unittest

from backend.buscas.bfs import bfs
from backend.buscas.utilidades import calcular_custo_caminho, reconstruir_caminho
import math
from copy import deepcopy

from backend.grafo import Grafo
from backend.buscas.dfs import dfs
from backend.buscas.dijkstra import dijkstra

class GrafoFalso:
    """Grafo mínimo de teste, com a mesma interface esperada do Grafo real."""

    def __init__(self, arestas, vertices_extras=()):
        self._adj = {}
        for v in vertices_extras:
            self._adj.setdefault(v, {})
        for u, v, peso in arestas:
            self._adj.setdefault(u, {})[v] = peso
            self._adj.setdefault(v, {})[u] = peso

    def vizinhos(self, v):
        return list(self._adj[v])

    def peso(self, u, v):
        return self._adj[u][v]


# --- utilidades ------------------------------------------------------------


# --- BFS -------------------------------------------------------------------


class TestBuscas(unittest.TestCase):
    def test_reconstruir_caminho_simples(self):
        pred = {"B": "S", "C": "B", "G": "C"}
        self.assertEqual(reconstruir_caminho(pred, 'S', 'G'), ['S', 'B', 'C', 'G'])

    def test_reconstruir_caminho_sem_caminho(self):
        self.assertEqual(reconstruir_caminho({'B': 'S'}, 'S', 'G'), [])

    def test_reconstruir_caminho_origem_igual_destino(self):
        self.assertEqual(reconstruir_caminho({}, 'S', 'S'), ['S'])

    def test_calcular_custo_caminho(self):
        g = GrafoFalso([("S", "A", 3.0), ("A", "G", 4.5)])
        self.assertEqual(calcular_custo_caminho(g, ['S', 'A', 'G']), 7.5)

    def test_calcular_custo_caminho_vazio_ou_unitario(self):
        g = GrafoFalso([("S", "A", 3.0)])
        self.assertIsNone(calcular_custo_caminho(g, []))
        self.assertEqual(calcular_custo_caminho(g, ['S']), 0.0)

    def test_bfs_caminho_simples(self):
        g = GrafoFalso([("S", "A", 1.0), ("A", "G", 2.0)])
        r = bfs(g, "S", "G")
        self.assertTrue(r['encontrou'])
        self.assertEqual(r['caminho'], ['S', 'A', 'G'])
        self.assertEqual(r['vertices_no_caminho'], 3)
        self.assertEqual(r['arestas_no_caminho'], 2)
        self.assertEqual(r['distancia_total'], 3.0)
        self.assertGreaterEqual(r['tempo'], 0)

    def test_bfs_aceita_argumentos_nomeados_do_contrato(self):
        g = GrafoFalso([("S", "G", 2.0)])
        r = bfs(g, inicio="S", objetivo="G")
        self.assertEqual(r['caminho'], ['S', 'G'])
        self.assertTrue(r['encontrou_caminho'])
        self.assertGreaterEqual(r['tempo_execucao'], 0)

    def test_bfs_menor_numero_de_arestas(self):
        # Caminho X: S-A-G (2 arestas, custo 85). Caminho Y: S-B-C-D-G (4 arestas, custo 47).
        g = GrafoFalso([
            ("S", "A", 40.0), ("A", "G", 45.0),
            ("S", "B", 10.0), ("B", "C", 12.0), ("C", "D", 11.0), ("D", "G", 14.0),
        ])
        r = bfs(g, "S", "G")
        self.assertEqual(r['caminho'], ['S', 'A', 'G'])
        self.assertEqual(r['arestas_no_caminho'], 2)
        self.assertEqual(r['distancia_total'], 85.0)  # maior que os 47 do caminho mais longo em arestas

    def test_bfs_ordem_de_visita_por_niveis(self):
        g = GrafoFalso([("S", "A", 1), ("S", "B", 1), ("A", "C", 1), ("B", "D", 1), ("D", "G", 1)])
        r = bfs(g, "S", "G")
        self.assertEqual(r['ordem_visita'][0], 'S')
        self.assertEqual(set(r['ordem_visita'][1:3]), {'A', 'B'})   # nível 1 antes do nível 2
        self.assertEqual(r['ordem_visita'][-1], 'G')
        self.assertEqual(r['vertices_visitados'], len(r['ordem_visita']))

    def test_bfs_grafo_com_ciclo(self):
        g = GrafoFalso([("S", "A", 1), ("A", "B", 1), ("B", "S", 1), ("B", "G", 1)])
        r = bfs(g, "S", "G")
        self.assertTrue(r['encontrou'])
        self.assertEqual(r['caminho'], ['S', 'B', 'G'])
        self.assertEqual(len(r['ordem_visita']), len(set(r['ordem_visita'])))  # ninguém visitado 2x

    def test_bfs_sem_caminho_vertices_desconectados(self):
        g = GrafoFalso([("S", "A", 1), ("X", "G", 1)])
        r = bfs(g, "S", "G")
        self.assertFalse(r['encontrou'])
        self.assertEqual(r['caminho'], [])
        self.assertEqual(r['vertices_no_caminho'], 0)
        self.assertIsNone(r['distancia_total'])
        self.assertEqual(set(r['ordem_visita']), {'S', 'A'})   # explorou toda a componente de S
        self.assertGreaterEqual(r['tempo'], 0)

    def test_bfs_origem_igual_destino(self):
        g = GrafoFalso([("S", "A", 1)])
        r = bfs(g, "S", "S")
        self.assertTrue(r['encontrou'])
        self.assertEqual(r['caminho'], ['S'])
        self.assertEqual(r['arestas_no_caminho'], 0)
        self.assertEqual(r['distancia_total'], 0.0)

    def test_bfs_nao_altera_o_grafo(self):
        g = GrafoFalso([("S", "A", 1), ("A", "G", 2)])
        antes = {v: dict(vs) for v, vs in g._adj.items()}
        bfs(g, "S", "G")
        self.assertEqual(g._adj, antes)

class TestDFS(unittest.TestCase):
    """Testes específicos da busca em profundidade."""

    def test_dfs_caminho_simples(self):
        g = GrafoFalso([
            ("S", "A", 3.0),
            ("A", "G", 4.0),
        ])

        resultado = dfs(g, "S", "G")

        self.assertTrue(resultado["encontrou_caminho"])
        self.assertEqual(resultado["caminho"], ["S", "A", "G"])
        self.assertEqual(resultado["vertices_no_caminho"], 3)
        self.assertEqual(resultado["arestas_no_caminho"], 2)
        self.assertAlmostEqual(resultado["distancia_total"], 7.0)

    def test_dfs_ordem_em_profundidade(self):
        g = GrafoFalso([
            ("S", "A", 1),
            ("S", "B", 1),
            ("A", "C", 1),
            ("C", "G", 1),
        ])

        resultado = dfs(g, "S", "G")

        self.assertEqual(
            resultado["ordem_visita"],
            ["S", "A", "C", "G"]
        )

    def test_dfs_grafo_com_ciclo(self):
        g = GrafoFalso([
            ("S", "A", 1),
            ("A", "B", 1),
            ("B", "S", 1),
            ("B", "G", 1),
        ])

        resultado = dfs(g, "S", "G")
        visitas = resultado["ordem_visita"]

        self.assertTrue(resultado["encontrou_caminho"])
        self.assertEqual(len(visitas), len(set(visitas)))

    def test_dfs_sem_caminho(self):
        g = GrafoFalso([
            ("S", "A", 1),
            ("B", "G", 1),
        ])

        resultado = dfs(g, "S", "G")

        self.assertFalse(resultado["encontrou_caminho"])
        self.assertEqual(resultado["caminho"], [])
        self.assertEqual(resultado["vertices_no_caminho"], 0)
        self.assertEqual(resultado["arestas_no_caminho"], 0)
        self.assertIsNone(resultado["distancia_total"])

    def test_dfs_origem_igual_destino(self):
        g = GrafoFalso([("S", "A", 1)])

        resultado = dfs(g, "S", "S")

        self.assertTrue(resultado["encontrou_caminho"])
        self.assertEqual(resultado["caminho"], ["S"])
        self.assertEqual(resultado["distancia_total"], 0.0)

    def test_dfs_vertice_isolado(self):
        g = GrafoFalso([], vertices_extras=("S", "G"))

        resultado = dfs(g, "S", "G")

        self.assertFalse(resultado["encontrou_caminho"])
        self.assertEqual(resultado["ordem_visita"], ["S"])
        self.assertEqual(resultado["vertices_visitados"], 1)

    def test_dfs_nao_altera_grafo(self):
        g = GrafoFalso([
            ("S", "A", 1),
            ("A", "G", 2),
        ])

        antes = deepcopy(g._adj)

        dfs(g, "S", "G")

        self.assertEqual(g._adj, antes)

class TestDijkstra(unittest.TestCase):
    """Testes específicos do algoritmo de Dijkstra."""

    def test_dijkstra_caminho_simples(self):
        g = GrafoFalso([
            ("S", "A", 3.0),
            ("A", "G", 4.0),
        ])

        resultado = dijkstra(g, "S", "G")

        self.assertTrue(resultado["encontrou_caminho"])
        self.assertEqual(resultado["caminho"], ["S", "A", "G"])
        self.assertAlmostEqual(resultado["distancia_total"], 7.0)

    def test_dijkstra_menor_distancia(self):
        g = GrafoFalso([
            ("S", "A", 40.0),
            ("A", "G", 45.0),
            ("S", "B", 10.0),
            ("B", "C", 12.0),
            ("C", "D", 11.0),
            ("D", "G", 14.0),
        ])

        resultado = dijkstra(g, "S", "G")

        self.assertEqual(
            resultado["caminho"],
            ["S", "B", "C", "D", "G"]
        )

        self.assertEqual(resultado["arestas_no_caminho"], 4)
        self.assertAlmostEqual(resultado["distancia_total"], 47.0)

    def test_dijkstra_relaxamento(self):
        g = GrafoFalso([
            ("S", "A", 10),
            ("S", "B", 1),
            ("B", "A", 2),
            ("A", "G", 3),
        ])

        resultado = dijkstra(g, "S", "G")

        self.assertEqual(
            resultado["caminho"],
            ["S", "B", "A", "G"]
        )

        self.assertAlmostEqual(resultado["distancia_total"], 6.0)

    def test_dijkstra_sem_caminho(self):
        g = GrafoFalso([
            ("S", "A", 1),
            ("B", "G", 1),
        ])

        resultado = dijkstra(g, "S", "G")

        self.assertFalse(resultado["encontrou_caminho"])
        self.assertEqual(resultado["caminho"], [])
        self.assertIsNone(resultado["distancia_total"])

    def test_dijkstra_origem_igual_destino(self):
        g = GrafoFalso([("S", "A", 1)])

        resultado = dijkstra(g, "S", "S")

        self.assertTrue(resultado["encontrou_caminho"])
        self.assertEqual(resultado["caminho"], ["S"])
        self.assertEqual(resultado["distancia_total"], 0.0)

    def test_dijkstra_grafo_com_ciclo(self):
        g = GrafoFalso([
            ("S", "A", 1),
            ("A", "B", 2),
            ("B", "S", 4),
            ("B", "G", 3),
        ])

        resultado = dijkstra(g, "S", "G")
        visitas = resultado["ordem_visita"]

        self.assertTrue(resultado["encontrou_caminho"])
        self.assertEqual(len(visitas), len(set(visitas)))
        self.assertAlmostEqual(resultado["distancia_total"], 6.0)

    def test_dijkstra_peso_negativo(self):
        g = GrafoFalso([
            ("S", "A", -2),
            ("A", "G", 3),
        ])

        with self.assertRaises(ValueError):
            dijkstra(g, "S", "G")

    def test_dijkstra_distancias_empatadas(self):
        g = GrafoFalso([
            ("S", "A", 2),
            ("S", "B", 2),
            ("A", "G", 3),
            ("B", "G", 3),
        ])

        resultado = dijkstra(g, "S", "G")

        self.assertTrue(resultado["encontrou_caminho"])
        self.assertAlmostEqual(resultado["distancia_total"], 5.0)

    def test_dijkstra_nao_altera_grafo(self):
        g = GrafoFalso([
            ("S", "A", 1),
            ("A", "G", 2),
        ])

        antes = deepcopy(g._adj)

        dijkstra(g, "S", "G")

        self.assertEqual(g._adj, antes)

class TestIntegracaoBuscas(unittest.TestCase):
    """Testes dos algoritmos utilizando a classe Grafo real."""

    def setUp(self):
        self.grafo = Grafo()

        pontos = {
            0: (0, 0),
            1: (10, 0),
            2: (5, 8),
            3: (3, 0),
            4: (7, 0),
        }

        for identificador, ponto in pontos.items():
            self.grafo.adicionar_vertice(identificador, ponto)

        arestas = [
            (0, 2),
            (2, 1),
            (0, 3),
            (3, 4),
            (4, 1),
        ]

        for u, v in arestas:
            peso = math.dist(pontos[u], pontos[v])
            self.grafo.adicionar_aresta(u, v, peso)

        self.algoritmos = (bfs, dfs, dijkstra)

    def test_todos_encontram_caminho(self):
        for algoritmo in self.algoritmos:
            with self.subTest(algoritmo=algoritmo.__name__):
                resultado = algoritmo(self.grafo, 0, 1)

                self.assertTrue(resultado["encontrou_caminho"])
                self.assertEqual(resultado["caminho"][0], 0)
                self.assertEqual(resultado["caminho"][-1], 1)

    def test_bfs_menor_numero_arestas(self):
        resultado = bfs(self.grafo, 0, 1)

        self.assertEqual(resultado["caminho"], [0, 2, 1])
        self.assertEqual(resultado["arestas_no_caminho"], 2)

    def test_dijkstra_menor_distancia_euclidiana(self):
        resultado = dijkstra(self.grafo, 0, 1)

        self.assertEqual(resultado["caminho"], [0, 3, 4, 1])
        self.assertAlmostEqual(resultado["distancia_total"], 10.0)

    def test_distancia_dijkstra_menor_ou_igual(self):
        resultado_bfs = bfs(self.grafo, 0, 1)
        resultado_dfs = dfs(self.grafo, 0, 1)
        resultado_dijkstra = dijkstra(self.grafo, 0, 1)

        self.assertLessEqual(
            resultado_dijkstra["distancia_total"],
            resultado_bfs["distancia_total"]
        )

        self.assertLessEqual(
            resultado_dijkstra["distancia_total"],
            resultado_dfs["distancia_total"]
        )

    def test_bfs_menor_ou_igual_numero_arestas(self):
        resultado_bfs = bfs(self.grafo, 0, 1)

        for algoritmo in (dfs, dijkstra):
            with self.subTest(algoritmo=algoritmo.__name__):
                resultado = algoritmo(self.grafo, 0, 1)

                self.assertLessEqual(
                    resultado_bfs["arestas_no_caminho"],
                    resultado["arestas_no_caminho"]
                )

    def test_caminhos_possuem_arestas_validas(self):
        for algoritmo in self.algoritmos:
            with self.subTest(algoritmo=algoritmo.__name__):
                resultado = algoritmo(self.grafo, 0, 1)
                caminho = resultado["caminho"]

                for u, v in zip(caminho, caminho[1:]):
                    vizinhos = [
                        vizinho
                        for vizinho, _ in self.grafo.obter_vizinhos(u)
                    ]

                    self.assertIn(v, vizinhos)

    def test_custos_correspondem_aos_pesos(self):
        for algoritmo in self.algoritmos:
            with self.subTest(algoritmo=algoritmo.__name__):
                resultado = algoritmo(self.grafo, 0, 1)
                caminho = resultado["caminho"]

                custo = sum(
                    self.grafo.obter_peso(u, v)
                    for u, v in zip(caminho, caminho[1:])
                )

                self.assertAlmostEqual(
                    resultado["distancia_total"],
                    custo
                )

    def test_nenhum_algoritmo_modifica_grafo(self):
        vertices_antes = deepcopy(self.grafo.vertices)
        adjacencias_antes = deepcopy(self.grafo.adjacencias)

        for algoritmo in self.algoritmos:
            with self.subTest(algoritmo=algoritmo.__name__):
                algoritmo(self.grafo, 0, 1)

                self.assertEqual(
                    self.grafo.vertices,
                    vertices_antes
                )

                self.assertEqual(
                    self.grafo.adjacencias,
                    adjacencias_antes
                )

    def test_ordem_visita_sem_duplicatas(self):
        for algoritmo in self.algoritmos:
            with self.subTest(algoritmo=algoritmo.__name__):
                resultado = algoritmo(self.grafo, 0, 1)
                visitas = resultado["ordem_visita"]

                self.assertEqual(len(visitas), len(set(visitas)))
                self.assertEqual(
                    resultado["vertices_visitados"],
                    len(visitas)
                )

                self.assertEqual(visitas[0], 0)
                self.assertEqual(visitas[-1], 1)

    def test_campos_obrigatorios_contrato(self):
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

        for algoritmo in self.algoritmos:
            with self.subTest(algoritmo=algoritmo.__name__):
                resultado = algoritmo(
                    self.grafo,
                    inicio=0,
                    objetivo=1
                )

                self.assertTrue(campos.issubset(resultado))
                self.assertGreaterEqual(resultado["tempo_execucao"], 0)

                self.assertEqual(
                    resultado["vertices_no_caminho"],
                    len(resultado["caminho"])
                )

                self.assertEqual(
                    resultado["arestas_no_caminho"],
                    len(resultado["caminho"]) - 1
                )

    def test_todos_concordam_quando_nao_existe_caminho(self):
        self.grafo.adicionar_vertice(5, (20, 20))

        for algoritmo in self.algoritmos:
            with self.subTest(algoritmo=algoritmo.__name__):
                resultado = algoritmo(self.grafo, 0, 5)

                self.assertFalse(resultado["encontrou_caminho"])
                self.assertEqual(resultado["caminho"], [])
                self.assertEqual(resultado["vertices_no_caminho"], 0)
                self.assertEqual(resultado["arestas_no_caminho"], 0)
                self.assertIsNone(resultado["distancia_total"])

if __name__ == "__main__":
    unittest.main()