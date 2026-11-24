"""Testes das configurações gerais do projeto."""

import unittest
import config


class TestConfig(unittest.TestCase):

    def test_dimensoes_mapa(self):
        self.assertEqual(config.LARGURA_MAPA, 100)
        self.assertEqual(config.ALTURA_MAPA, 100)

    def test_posicao_inicial(self):
        x, y = config.POSICAO_INICIAL

        self.assertTrue(0 <= x <= config.LARGURA_MAPA)
        self.assertTrue(0 <= y <= config.ALTURA_MAPA)

    def test_posicao_objetivo(self):
        x, y = config.POSICAO_OBJETIVO

        self.assertTrue(0 <= x <= config.LARGURA_MAPA)
        self.assertTrue(0 <= y <= config.ALTURA_MAPA)

    def test_posicoes_distintas(self):
        self.assertNotEqual(
            config.POSICAO_INICIAL,
            config.POSICAO_OBJETIVO
        )

    def test_quantidade_obstaculos(self):
        self.assertGreaterEqual(
            config.QUANTIDADE_OBSTACULOS, 0
        )

    def test_dimensoes_obstaculos(self):
        self.assertGreater(config.LARGURA_MIN_OBSTACULO, 0)
        self.assertGreater(config.ALTURA_MIN_OBSTACULO, 0)

        self.assertLessEqual(
            config.LARGURA_MIN_OBSTACULO,
            config.LARGURA_MAX_OBSTACULO
        )

        self.assertLessEqual(
            config.ALTURA_MIN_OBSTACULO,
            config.ALTURA_MAX_OBSTACULO
        )

        self.assertLessEqual(
            config.LARGURA_MAX_OBSTACULO,
            config.LARGURA_MAPA
        )

        self.assertLessEqual(
            config.ALTURA_MAX_OBSTACULO,
            config.ALTURA_MAPA
        )

    def test_seed(self):
        self.assertIsInstance(config.SEED, int)

    def test_parametros_prm(self):
        self.assertGreater(config.NUMERO_AMOSTRAS, 0)
        self.assertGreater(config.K_VIZINHOS, 0)

        self.assertLessEqual(
            config.K_VIZINHOS,
            config.NUMERO_AMOSTRAS + 1
        )

    def test_parametros_validacao(self):
        self.assertGreater(config.RESOLUCAO_GRADE, 0)
        self.assertGreater(config.MAX_TENTATIVAS_MAPA, 0)

    def test_parametros_experimentos(self):
        self.assertEqual(
            config.AMOSTRAS_EXPERIMENTOS,
            (50, 100, 200, 500)
        )

        self.assertGreater(
            config.REPETICOES_EXPERIMENTOS, 0
        )


if __name__ == "__main__":
    unittest.main()