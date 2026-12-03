"""Testes automatizados do PRM simplificado."""

import random
import unittest
import config
from unittest.mock import patch

from backend.grafo import Grafo
from backend.colisao import ponto_livre, segmento_livre
from backend.mapa import gerar_mapa

from backend.prm import (
    distancia_euclidiana,
    gerar_amostras,
    encontrar_vizinhos,
    construir_prm
)


class TestDistanciaEuclidiana(unittest.TestCase):

    def test_distancia_conhecida(self):
        self.assertAlmostEqual(
            distancia_euclidiana((0, 0), (3, 4)),
            5.0
        )

    def test_pontos_iguais(self):
        self.assertEqual(
            distancia_euclidiana((5, 5), (5, 5)),
            0.0
        )

    def test_simetria(self):
        a = (5, 5)
        b = (95, 95)

        self.assertAlmostEqual(
            distancia_euclidiana(a, b),
            distancia_euclidiana(b, a)
        )

    def test_distancia_horizontal(self):
        self.assertAlmostEqual(
            distancia_euclidiana((10, 20), (30, 20)),
            20.0
        )

    def test_distancia_vertical(self):
        self.assertAlmostEqual(
            distancia_euclidiana((10, 20), (10, 40)),
            20.0
        )


class TestGerarAmostras(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.mapa = gerar_mapa(seed=101)

    def test_quantidade_amostras(self):
        amostras = gerar_amostras(
            self.mapa, 100, random.Random(101)
        )

        self.assertEqual(len(amostras), 100)

    def test_amostras_livres(self):
        amostras = gerar_amostras(
            self.mapa, 100, random.Random(101)
        )

        for ponto in amostras:
            self.assertTrue(ponto_livre(ponto, self.mapa))

    def test_amostras_distintas(self):
        amostras = gerar_amostras(
            self.mapa, 100, random.Random(101)
        )

        self.assertEqual(len(amostras), len(set(amostras)))

    def test_amostras_nao_incluem_inicio_e_objetivo(self):
        amostras = gerar_amostras(
            self.mapa, 100, random.Random(101)
        )

        self.assertNotIn(self.mapa["inicio"], amostras)
        self.assertNotIn(self.mapa["objetivo"], amostras)

    def test_mesma_seed_gera_mesmas_amostras(self):
        a = gerar_amostras(
            self.mapa, 50, random.Random(101)
        )

        b = gerar_amostras(
            self.mapa, 50, random.Random(101)
        )

        self.assertEqual(a, b)

    def test_seeds_diferentes_geram_amostras_diferentes(self):
        a = gerar_amostras(
            self.mapa, 50, random.Random(101)
        )

        b = gerar_amostras(
            self.mapa, 50, random.Random(102)
        )

        self.assertNotEqual(a, b)

    def test_zero_amostras(self):
        self.assertEqual(
            gerar_amostras(self.mapa, 0, random.Random(101)),
            []
        )

    def test_quantidade_negativa(self):
        with self.assertRaises(ValueError):
            gerar_amostras(
                self.mapa, -1, random.Random(101)
            )

    def test_limite_de_tentativas(self):
        with patch(
            "backend.prm.ponto_livre",
            return_value=False
        ):
            with self.assertRaises(RuntimeError):
                gerar_amostras(
                    self.mapa, 1, random.Random(101)
                )


class TestEncontrarVizinhos(unittest.TestCase):

    def setUp(self):
        self.grafo = Grafo()

        self.grafo.adicionar_vertice(0, (0, 0))
        self.grafo.adicionar_vertice(1, (10, 0))
        self.grafo.adicionar_vertice(2, (1, 0))
        self.grafo.adicionar_vertice(3, (3, 0))
        self.grafo.adicionar_vertice(4, (2, 0))

    def test_vizinhos_mais_proximos(self):
        self.assertEqual(
            encontrar_vizinhos(self.grafo, 0, 3),
            [2, 4, 3]
        )

    def test_nao_inclui_proprio_vertice(self):
        vizinhos = encontrar_vizinhos(self.grafo, 0, 5)

        self.assertNotIn(0, vizinhos)

    def test_k_maior_que_quantidade_disponivel(self):
        self.assertEqual(
            encontrar_vizinhos(self.grafo, 0, 10),
            [2, 4, 3, 1]
        )

    def test_vertice_inexistente(self):
        with self.assertRaises(ValueError):
            encontrar_vizinhos(self.grafo, 99, 5)

    def test_k_invalido(self):
        for k in (0, -1):
            with self.subTest(k=k):
                with self.assertRaises(ValueError):
                    encontrar_vizinhos(self.grafo, 0, k)

    def test_vertice_sem_vizinhos(self):
        grafo = Grafo()
        grafo.adicionar_vertice(0, (0, 0))

        self.assertEqual(
            encontrar_vizinhos(grafo, 0, 5),
            []
        )

    def test_desempate_por_identificador(self):
        grafo = Grafo()

        grafo.adicionar_vertice(0, (0, 0))
        grafo.adicionar_vertice(2, (1, 0))
        grafo.adicionar_vertice(1, (0, 1))

        self.assertEqual(
            encontrar_vizinhos(grafo, 0, 2),
            [1, 2]
        )


class TestConstruirPRM(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.mapa = gerar_mapa(seed=101)
        cls.grafo = construir_prm(cls.mapa, 100, 5, 101)

    def test_retorna_grafo(self):
        self.assertIsInstance(self.grafo, Grafo)

    def test_quantidade_vertices(self):
        self.assertEqual(
            self.grafo.quantidade_vertices(),
            102
        )

    def test_identificadores_inicio_e_objetivo(self):
        self.assertEqual(
            self.grafo.vertices[0],
            self.mapa["inicio"]
        )

        self.assertEqual(
            self.grafo.vertices[1],
            self.mapa["objetivo"]
        )

    def test_identificadores_das_amostras(self):
        self.assertEqual(
            set(self.grafo.vertices),
            set(range(102))
        )

    def test_vertices_livres(self):
        for ponto in self.grafo.vertices.values():
            self.assertTrue(ponto_livre(ponto, self.mapa))

    def test_vertices_distintos(self):
        pontos = list(self.grafo.vertices.values())

        self.assertEqual(len(pontos), len(set(pontos)))

    def test_arestas_livres_de_colisao(self):
        for origem in self.grafo.vertices:
            for destino, peso in self.grafo.obter_vizinhos(origem):
                self.assertTrue(
                    segmento_livre(
                        self.grafo.vertices[origem],
                        self.grafo.vertices[destino],
                        self.mapa
                    )
                )

    def test_pesos_euclidianos(self):
        for origem in self.grafo.vertices:
            for destino, peso in self.grafo.obter_vizinhos(origem):
                esperado = distancia_euclidiana(
                    self.grafo.vertices[origem],
                    self.grafo.vertices[destino]
                )

                self.assertAlmostEqual(peso, esperado)

    def test_grafo_nao_direcionado(self):
        for origem in self.grafo.vertices:
            for destino, peso in self.grafo.obter_vizinhos(origem):
                self.assertIn(
                    (origem, peso),
                    self.grafo.obter_vizinhos(destino)
                )

    def test_sem_lacos(self):
        for origem in self.grafo.vertices:
            for destino, peso in self.grafo.obter_vizinhos(origem):
                self.assertNotEqual(origem, destino)

    def test_sem_arestas_duplicadas(self):
        for origem in self.grafo.vertices:
            vizinhos = self.grafo.obter_vizinhos(origem)

            destinos = [
                destino for destino, peso in vizinhos
            ]

            self.assertEqual(
                len(destinos),
                len(set(destinos))
            )

    def test_reprodutibilidade(self):
        outro = construir_prm(self.mapa, 100, 5, 101)

        self.assertEqual(
            self.grafo.vertices,
            outro.vertices
        )

        self.assertEqual(
            self.grafo.adjacencias,
            outro.adjacencias
        )

    def test_quantidade_negativa_amostras(self):
        with self.assertRaises(ValueError):
            construir_prm(self.mapa, -1, 5, 101)

    def test_k_invalido(self):
        with self.assertRaises(ValueError):
            construir_prm(self.mapa, 100, 0, 101)

    def test_zero_amostras(self):
        grafo = construir_prm(self.mapa, 0, 5, 101)

        self.assertEqual(grafo.quantidade_vertices(), 2)

    def test_conexao_bloqueada_por_obstaculo(self):
        mapa = {
            "largura": 100,
            "altura": 100,
            "inicio": (5, 50),
            "objetivo": (95, 50),
            "seed": 101,
            "obstaculos": [
                {
                    "x": 40,
                    "y": 40,
                    "largura": 20,
                    "altura": 20
                }
            ]
        }

        grafo = construir_prm(mapa, 0, 1, 101)

        self.assertEqual(grafo.quantidade_arestas(), 0)

    def test_conexao_livre_sem_obstaculos(self):
        mapa = {
            "largura": 100,
            "altura": 100,
            "inicio": (5, 50),
            "objetivo": (95, 50),
            "seed": 101,
            "obstaculos": []
        }

        grafo = construir_prm(mapa, 0, 1, 101)

        self.assertEqual(grafo.quantidade_arestas(), 1)
        self.assertAlmostEqual(grafo.obter_peso(0, 1), 90.0)

    def test_inicio_ocupado(self):
        mapa = {
            **self.mapa,
            "obstaculos": [
                {
                    "x": 0,
                    "y": 0,
                    "largura": 10,
                    "altura": 10
                }
            ]
        }

        with self.assertRaises(ValueError):
            construir_prm(mapa, 100, 5, 101)

    def test_objetivo_ocupado(self):
        mapa = {
            **self.mapa,
            "obstaculos": [
                {
                    "x": 90,
                    "y": 90,
                    "largura": 10,
                    "altura": 10
                }
            ]
        }

        with self.assertRaises(ValueError):
            construir_prm(mapa, 100, 5, 101)

    def test_inicio_igual_ao_objetivo(self):
        mapa = {
            **self.mapa,
            "objetivo": self.mapa["inicio"]
        }

        with self.assertRaises(ValueError):
            construir_prm(mapa, 100, 5, 101)

    def test_prm_cenarios_experimentais(self):
        for seed in config.SEEDS_MAPAS_EXPERIMENTOS:

            with self.subTest(seed=seed):

                mapa = gerar_mapa(
                    seed=seed,
                    quantidade=config.QUANTIDADE_OBSTACULOS_EXPERIMENTAL,
                    largura_min=config.LARGURA_MIN_OBSTACULO_EXPERIMENTAL,
                    largura_max=config.LARGURA_MAX_OBSTACULO_EXPERIMENTAL,
                    altura_min=config.ALTURA_MIN_OBSTACULO_EXPERIMENTAL,
                    altura_max=config.ALTURA_MAX_OBSTACULO_EXPERIMENTAL
                )

                grafo = construir_prm(
                    mapa,
                    config.NUMERO_AMOSTRAS,
                    config.K_VIZINHOS,
                    config.SEED
                )

                self.assertEqual(
                    grafo.quantidade_vertices(),
                    config.NUMERO_AMOSTRAS + 2
                )

                for ponto in grafo.vertices.values():
                    self.assertTrue(
                        ponto_livre(ponto, mapa)
                    )

                for origem in grafo.vertices:

                    for destino, peso in grafo.obter_vizinhos(origem):

                        if origem < destino:

                            self.assertTrue(
                                segmento_livre(
                                    grafo.vertices[origem],
                                    grafo.vertices[destino],
                                    mapa
                                )
                            )

                            self.assertAlmostEqual(
                                peso,
                                distancia_euclidiana(
                                    grafo.vertices[origem],
                                    grafo.vertices[destino]
                                )
                            )

                            self.assertIn(
                                (origem, peso),
                                grafo.obter_vizinhos(destino)
                            )

    def test_quantidades_experimentais_amostras(self):
        for n in config.AMOSTRAS_EXPERIMENTOS:

            with self.subTest(n=n):

                grafo = construir_prm(
                    self.mapa,
                    n,
                    config.K_VIZINHOS,
                    config.SEED
                )

                self.assertEqual(
                    grafo.quantidade_vertices(),
                    n + 2
                )

                self.assertLessEqual(
                    grafo.quantidade_arestas(),
                    (n + 2) * config.K_VIZINHOS
                )

    def test_valores_experimentais_k(self):
        arestas_anteriores = set()

        for k in sorted(config.K_EXPERIMENTOS):

            with self.subTest(k=k):

                grafo = construir_prm(
                    self.mapa,
                    config.NUMERO_AMOSTRAS,
                    k,
                    config.SEED
                )

                self.assertEqual(
                    grafo.vertices,
                    self.grafo.vertices
                )

                arestas_atuais = {
                    (origem, destino)
                    for origem in grafo.vertices
                    for destino, _ in grafo.obter_vizinhos(origem)
                    if origem < destino
                }

                self.assertTrue(
                    arestas_anteriores.issubset(
                        arestas_atuais
                    )
                )

                arestas_anteriores = arestas_atuais

    def test_independencia_gerador_aleatorio_global(self):
        estado_original = random.getstate()

        try:
            random.seed(999)
            estado_antes = random.getstate()

            grafo = construir_prm(
                self.mapa,
                100,
                5,
                101
            )

            self.assertEqual(
                random.getstate(),
                estado_antes
            )

            self.assertEqual(
                grafo.vertices,
                self.grafo.vertices
            )

            self.assertEqual(
                grafo.adjacencias,
                self.grafo.adjacencias
            )

        finally:
            random.setstate(estado_original)
if __name__ == "__main__":
    unittest.main()