"""Testes das configurações gerais do projeto."""

import unittest

import config


class TestConfig(unittest.TestCase):

    def test_dimensoes_mapa(self):
        self.assertEqual(config.LARGURA_MAPA, 100)
        self.assertEqual(config.ALTURA_MAPA, 100)

    def test_posicao_inicial(self):
        self.assertEqual(config.POSICAO_INICIAL, (5, 5))

        x, y = config.POSICAO_INICIAL

        self.assertTrue(0 <= x <= config.LARGURA_MAPA)
        self.assertTrue(0 <= y <= config.ALTURA_MAPA)

    def test_posicao_objetivo(self):
        self.assertEqual(config.POSICAO_OBJETIVO, (95, 95))

        x, y = config.POSICAO_OBJETIVO

        self.assertTrue(0 <= x <= config.LARGURA_MAPA)
        self.assertTrue(0 <= y <= config.ALTURA_MAPA)

    def test_posicoes_distintas(self):
        self.assertNotEqual(
            config.POSICAO_INICIAL,
            config.POSICAO_OBJETIVO
        )

    def test_quantidade_obstaculos(self):
        self.assertEqual(
            config.QUANTIDADE_OBSTACULOS, 10
        )

    def test_dimensoes_obstaculos(self):
        self.assertEqual(config.LARGURA_MIN_OBSTACULO, 8)
        self.assertEqual(config.LARGURA_MAX_OBSTACULO, 20)

        self.assertEqual(config.ALTURA_MIN_OBSTACULO, 8)
        self.assertEqual(config.ALTURA_MAX_OBSTACULO, 20)

    def test_quantidade_obstaculos_experimental(self):
        self.assertEqual(
            config.QUANTIDADE_OBSTACULOS_EXPERIMENTAL, 30
        )

        self.assertGreater(
            config.QUANTIDADE_OBSTACULOS_EXPERIMENTAL,
            config.QUANTIDADE_OBSTACULOS
        )

    def test_dimensoes_obstaculos_experimentais(self):
        self.assertEqual(
            config.LARGURA_MIN_OBSTACULO_EXPERIMENTAL, 5
        )

        self.assertEqual(
            config.LARGURA_MAX_OBSTACULO_EXPERIMENTAL, 15
        )

        self.assertEqual(
            config.ALTURA_MIN_OBSTACULO_EXPERIMENTAL, 5
        )

        self.assertEqual(
            config.ALTURA_MAX_OBSTACULO_EXPERIMENTAL, 15
        )

    def test_espacamento_obstaculos(self):
        self.assertEqual(
            config.ESPACAMENTO_MIN_OBSTACULOS, 2
        )

    def test_limite_tentativas_obstaculo(self):
        self.assertIsInstance(
            config.MAX_TENTATIVAS_OBSTACULO, int
        )

        self.assertGreater(
            config.MAX_TENTATIVAS_OBSTACULO, 0
        )

    def test_seed(self):
        self.assertIsInstance(config.SEED, int)

    def test_seeds_experimentais_distintas(self):
        seeds = config.SEEDS_MAPAS_EXPERIMENTOS

        self.assertEqual(len(seeds), 3)

        for seed in seeds:
            self.assertIsInstance(seed, int)

        self.assertEqual(
            len(seeds),
            len(set(seeds))
        )

    def test_seed_principal_nos_experimentos(self):
        self.assertIn(
            config.SEED,
            config.SEEDS_MAPAS_EXPERIMENTOS
        )

    def test_composicao_seeds_experimentais(self):
        self.assertEqual(
            config.SEEDS_MAPAS_EXPERIMENTOS,
            (
                config.SEED,
                config.SEED + 1000,
                config.SEED + 2000
            )
        )

    def test_parametros_prm(self):
        self.assertEqual(config.NUMERO_AMOSTRAS, 100)
        self.assertEqual(config.K_VIZINHOS, 5)

        self.assertLessEqual(
            config.K_VIZINHOS,
            config.NUMERO_AMOSTRAS + 1
        )

    def test_parametros_validacao(self):
        self.assertGreater(config.RESOLUCAO_GRADE, 0)

        self.assertIsInstance(
            config.MAX_TENTATIVAS_MAPA, int
        )

        self.assertGreater(
            config.MAX_TENTATIVAS_MAPA, 0
        )

    def test_parametros_experimentos(self):
        self.assertEqual(
            config.AMOSTRAS_EXPERIMENTOS,
            (50, 100, 200, 500)
        )

        self.assertEqual(
            config.K_EXPERIMENTOS,
            (2, 5, 10, 20)
        )

        self.assertEqual(
            config.REPETICOES_EXPERIMENTOS, 5
        )


if __name__ == "__main__":
    unittest.main()