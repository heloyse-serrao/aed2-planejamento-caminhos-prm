"""Testes das funções de execução dos experimentos."""

import unittest

import config
from backend.grafo import Grafo
from experimentos.experimentos import executar_configuracao


class TestExecutarConfiguracao(unittest.TestCase):

    def setUp(self):
        self.mapa = {
            "largura": 100,
            "altura": 100,
            "inicio": (5, 5),
            "objetivo": (95, 95),
            "seed": 10,
            "obstaculos": [],
        }
        self.grafo = Grafo()
        self.grafo.adicionar_vertice(0, (5, 5))
        self.grafo.adicionar_vertice(1, (95, 95))
        self.grafo.adicionar_vertice(2, (50, 50))
        self.grafo.adicionar_aresta(0, 2, 63.64)
        self.grafo.adicionar_aresta(2, 1, 63.64)
        self.chamadas_construcao = []
        self.grafos_recebidos = []

    def construir_prm_falso(self, mapa, n, k, seed):
        self.chamadas_construcao.append((mapa, n, k, seed))
        return self.grafo

    def _resultado(self, encontrou_caminho=True):
        return {
            "algoritmo": "teste",
            "encontrou_caminho": encontrou_caminho,
            "ordem_visita": [0, 2, 1],
            "vertices_visitados": 3,
            "caminho": [0, 2, 1] if encontrou_caminho else [],
            "vertices_no_caminho": 3 if encontrou_caminho else 0,
            "arestas_no_caminho": 2 if encontrou_caminho else 0,
            "distancia_total": 127.28 if encontrou_caminho else None,
            "tempo_execucao": 0.125,
        }

    def _busca_falsa(self, encontrou_caminho=True):
        def busca(grafo):
            self.grafos_recebidos.append(grafo)
            return self._resultado(encontrou_caminho)

        return busca

    def _executar(self, buscas):
        return executar_configuracao(
            "amostras",
            50,
            5,
            2,
            self.mapa,
            self.construir_prm_falso,
            buscas,
        )

    def test_cria_um_registro_por_algoritmo_e_configuracao(self):
        buscas = {
            "BFS": self._busca_falsa(),
            "DFS": self._busca_falsa(),
            "Dijkstra": self._busca_falsa(),
        }

        registros = self._executar(buscas)

        self.assertEqual(len(registros), 3)
        self.assertEqual(
            [registro["algoritmo"] for registro in registros],
            ["BFS", "DFS", "Dijkstra"],
        )
        self.assertEqual(len(self.chamadas_construcao), 1)
        self.assertEqual(
            self.chamadas_construcao[0],
            (self.mapa, 50, 5, config.SEED + 2),
        )
        self.assertEqual(
            {registro["seed"] for registro in registros},
            {config.SEED + 2},
        )
        self.assertEqual(
            {registro["vertices"] for registro in registros},
            {3},
        )
        self.assertEqual(
            {registro["arestas"] for registro in registros},
            {2},
        )

    def test_todas_as_buscas_recebem_o_mesmo_grafo(self):
        buscas = {
            "BFS": self._busca_falsa(),
            "DFS": self._busca_falsa(),
            "Dijkstra": self._busca_falsa(),
        }

        self._executar(buscas)

        self.assertEqual(len(self.grafos_recebidos), 3)
        self.assertTrue(
            all(grafo is self.grafo for grafo in self.grafos_recebidos)
        )

    def test_registra_busca_sem_caminho(self):
        buscas = {
            "BFS": self._busca_falsa(),
            "DFS": self._busca_falsa(encontrou_caminho=False),
            "Dijkstra": self._busca_falsa(),
        }

        registros = self._executar(buscas)
        registro_dfs = registros[1]

        self.assertFalse(registro_dfs["encontrou_caminho"])
        self.assertEqual(registro_dfs["vertices_visitados"], 3)
        self.assertEqual(registro_dfs["vertices_no_caminho"], 0)
        self.assertEqual(registro_dfs["arestas_no_caminho"], 0)
        self.assertIsNone(registro_dfs["distancia_total"])

    def test_mesma_configuracao_produz_registros_reprodutiveis(self):
        buscas = {
            "BFS": self._busca_falsa(),
            "DFS": self._busca_falsa(),
            "Dijkstra": self._busca_falsa(),
        }

        primeira_execucao = self._executar(buscas)
        self.chamadas_construcao.clear()
        self.grafos_recebidos.clear()
        segunda_execucao = self._executar(buscas)

        campos_de_tempo = {"tempo_construcao", "tempo_busca"}
        primeira_sem_tempos = [
            {
                campo: valor
                for campo, valor in registro.items()
                if campo not in campos_de_tempo
            }
            for registro in primeira_execucao
        ]
        segunda_sem_tempos = [
            {
                campo: valor
                for campo, valor in registro.items()
                if campo not in campos_de_tempo
            }
            for registro in segunda_execucao
        ]

        self.assertEqual(primeira_sem_tempos, segunda_sem_tempos)


if __name__ == "__main__":
    unittest.main()
