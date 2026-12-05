"""Testes das utilidades e da BFS."""

import unittest

from backend.buscas.bfs import bfs
from backend.buscas.utilidades import calcular_custo_caminho, reconstruir_caminho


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
