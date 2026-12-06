"""Testes das funções de execução dos experimentos."""

import unittest

import config
from backend.grafo import Grafo
from experimentos.experimentos import (
    executar_configuracao,
    executar_experimento_a,
    executar_experimento_b,
    gerar_ambientes,
    parametros_perfil,
)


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
        def busca(grafo, inicio=0, objetivo=1):
            self.grafos_recebidos.append(grafo)
            return self._resultado(encontrou_caminho)

        return busca

    def _executar(self, buscas):
        return executar_configuracao(
            "amostras",
            "original",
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
            {registro["seed_prm"] for registro in registros},
            {config.SEED + 2},
        )
        self.assertEqual(
            {registro["seed_mapa"] for registro in registros},
            {self.mapa["seed"]},
        )
        self.assertEqual(
            {registro["perfil"] for registro in registros},
            {"original"},
        )
        self.assertEqual(
            {registro["quantidade_obstaculos"] for registro in registros},
            {0},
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


class TestExecutarExperimentos(unittest.TestCase):

    def setUp(self):
        self.mapa = {
            "largura": 100,
            "altura": 100,
            "inicio": (5, 5),
            "objetivo": (95, 95),
            "seed": 101,
            "obstaculos": [],
        }
        self.ambientes = [
            {
                "perfil": "original",
                "seed_mapa": self.mapa["seed"],
                "mapa": self.mapa,
            },
            {
                "perfil": "experimental",
                "seed_mapa": 1101,
                "mapa": {
                    **self.mapa,
                    "seed": 1101,
                    "obstaculos": [{}, {}, {}],
                },
            },
        ]
        self.grafo = Grafo()
        self.grafo.adicionar_vertice(0, (5, 5))
        self.grafo.adicionar_vertice(1, (95, 95))
        self.grafo.adicionar_aresta(0, 1, 127.28)
        self.chamadas_construcao = []
        self.buscas = {
            "BFS": self._criar_busca(),
            "DFS": self._criar_busca(),
        }

    def _construir_prm(self, mapa, n, k, seed):
        self.chamadas_construcao.append((mapa, n, k, seed))
        return self.grafo

    def _criar_busca(self):
        def busca(grafo, inicio=0, objetivo=1):
            return {
                "algoritmo": "teste",
                "encontrou_caminho": True,
                "ordem_visita": [0, 1],
                "vertices_visitados": 2,
                "caminho": [0, 1],
                "vertices_no_caminho": 2,
                "arestas_no_caminho": 1,
                "distancia_total": 127.28,
                "tempo_execucao": 0.01,
            }

        return busca

    def test_experimento_a_gera_todas_as_configuracoes(self):
        registros = executar_experimento_a(
            self.ambientes,
            self._construir_prm,
            self.buscas,
        )

        quantidade_configuracoes = len(config.AMOSTRAS_EXPERIMENTOS)
        quantidade_registros = (
            len(self.ambientes)
            * quantidade_configuracoes
            * config.REPETICOES_EXPERIMENTOS
            * len(self.buscas)
        )
        self.assertEqual(len(registros), quantidade_registros)
        self.assertEqual(
            {registro["n"] for registro in registros},
            set(config.AMOSTRAS_EXPERIMENTOS),
        )
        self.assertEqual(
            {registro["k"] for registro in registros},
            {config.K_VIZINHOS},
        )
        self.assertEqual(
            {registro["experimento"] for registro in registros},
            {"A"},
        )
        self.assertEqual(
            {registro["perfil"] for registro in registros},
            {"original", "experimental"},
        )
        self.assertEqual(
            len(self.chamadas_construcao),
            len(self.ambientes)
            * quantidade_configuracoes
            * config.REPETICOES_EXPERIMENTOS,
        )
        self._verificar_mapa_reutilizado_por_ambiente()

    def test_experimento_b_gera_todas_as_configuracoes(self):
        registros = executar_experimento_b(
            self.ambientes,
            self._construir_prm,
            self.buscas,
        )

        quantidade_configuracoes = len(config.K_EXPERIMENTOS)
        quantidade_registros = (
            len(self.ambientes)
            * quantidade_configuracoes
            * config.REPETICOES_EXPERIMENTOS
            * len(self.buscas)
        )
        self.assertEqual(len(registros), quantidade_registros)
        self.assertEqual(
            {registro["n"] for registro in registros},
            {config.NUMERO_AMOSTRAS},
        )
        self.assertEqual(
            {registro["k"] for registro in registros},
            set(config.K_EXPERIMENTOS),
        )
        self.assertEqual(
            {registro["experimento"] for registro in registros},
            {"B"},
        )
        self.assertEqual(
            {registro["perfil"] for registro in registros},
            {"original", "experimental"},
        )
        self.assertEqual(
            len(self.chamadas_construcao),
            len(self.ambientes)
            * quantidade_configuracoes
            * config.REPETICOES_EXPERIMENTOS,
        )
        self._verificar_mapa_reutilizado_por_ambiente()

    def test_experimento_aceita_um_ambiente(self):
        registros = executar_experimento_a(
            self.ambientes[:1],
            self._construir_prm,
            self.buscas,
        )

        self.assertEqual(
            len(registros),
            len(config.AMOSTRAS_EXPERIMENTOS)
            * config.REPETICOES_EXPERIMENTOS
            * len(self.buscas),
        )
        self.assertEqual(
            {registro["perfil"] for registro in registros},
            {"original"},
        )

    def _verificar_mapa_reutilizado_por_ambiente(self):
        mapas_por_seed = {
            ambiente["seed_mapa"]: ambiente["mapa"]
            for ambiente in self.ambientes
        }
        for mapa, _, _, _ in self.chamadas_construcao:
            self.assertIs(mapa, mapas_por_seed[mapa["seed"]])


class TestAmbientesExperimentos(unittest.TestCase):

    def test_parametros_perfis(self):
        self.assertEqual(
            parametros_perfil("original"),
            {
                "quantidade": config.QUANTIDADE_OBSTACULOS,
                "largura_min": config.LARGURA_MIN_OBSTACULO,
                "largura_max": config.LARGURA_MAX_OBSTACULO,
                "altura_min": config.ALTURA_MIN_OBSTACULO,
                "altura_max": config.ALTURA_MAX_OBSTACULO,
            },
        )
        self.assertEqual(
            parametros_perfil("experimental"),
            {
                "quantidade": config.QUANTIDADE_OBSTACULOS_EXPERIMENTAL,
                "largura_min": config.LARGURA_MIN_OBSTACULO_EXPERIMENTAL,
                "largura_max": config.LARGURA_MAX_OBSTACULO_EXPERIMENTAL,
                "altura_min": config.ALTURA_MIN_OBSTACULO_EXPERIMENTAL,
                "altura_max": config.ALTURA_MAX_OBSTACULO_EXPERIMENTAL,
            },
        )

    def test_parametros_perfil_invalido(self):
        with self.assertRaises(ValueError):
            parametros_perfil("inexistente")

    def test_gerar_ambientes_padrao_cria_seis_perfil_seed(self):
        ambientes = gerar_ambientes()

        self.assertEqual(len(ambientes), 6)
        self.assertEqual(
            [(ambiente["perfil"], ambiente["seed_mapa"]) for ambiente in ambientes],
            [
                (perfil, seed)
                for perfil in ("original", "experimental")
                for seed in config.SEEDS_MAPAS_EXPERIMENTOS
            ],
        )
        for ambiente in ambientes:
            self.assertEqual(ambiente["mapa"]["seed"], ambiente["seed_mapa"])

    def test_gerar_ambientes_aceita_um_ambiente(self):
        ambientes = gerar_ambientes(
            perfis=("original",),
            seeds=(config.SEED,),
        )

        self.assertEqual(len(ambientes), 1)
        self.assertEqual(ambientes[0]["perfil"], "original")
        self.assertEqual(ambientes[0]["seed_mapa"], config.SEED)


if __name__ == "__main__":
    unittest.main()
