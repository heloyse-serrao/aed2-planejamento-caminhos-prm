"""Testes do módulo de detecção de colisões."""

import unittest

from backend.colisao import (
    dentro_limites,
    ponto_dentro_obstaculo,
    ponto_livre,
    segmento_livre,
)


def criar_mapa(obstaculos):
    """Monta um mapa pequeno à mão, no formato do contrato."""
    return {
        "largura": 100,
        "altura": 100,
        "inicio": (5, 5),
        "objetivo": (95, 95),
        "seed": 101,
        "obstaculos": obstaculos,
    }


# Ocupa a região 30 <= x <= 45 e 40 <= y <= 50.
OBSTACULO = {"x": 30, "y": 40, "largura": 15, "altura": 10}


class TestDentroLimites(unittest.TestCase):
    def setUp(self):
        self.mapa = criar_mapa([])

    def test_ponto_no_centro(self):
        self.assertTrue(dentro_limites((50, 50), self.mapa))

    def test_cantos_do_mapa(self):
        self.assertTrue(dentro_limites((0, 0), self.mapa))
        self.assertTrue(dentro_limites((100, 100), self.mapa))

    def test_fora_dos_limites(self):
        self.assertFalse(dentro_limites((-1, 50), self.mapa))
        self.assertFalse(dentro_limites((100.1, 50), self.mapa))
        self.assertFalse(dentro_limites((50, -1), self.mapa))
        self.assertFalse(dentro_limites((50, 101), self.mapa))


class TestPontoDentroObstaculo(unittest.TestCase):
    def test_ponto_no_interior(self):
        self.assertTrue(ponto_dentro_obstaculo((35, 45), OBSTACULO))

    def test_ponto_na_borda(self):
        self.assertTrue(ponto_dentro_obstaculo((30, 45), OBSTACULO))
        self.assertTrue(ponto_dentro_obstaculo((45, 45), OBSTACULO))
        self.assertTrue(ponto_dentro_obstaculo((35, 40), OBSTACULO))
        self.assertTrue(ponto_dentro_obstaculo((35, 50), OBSTACULO))

    def test_ponto_no_canto(self):
        self.assertTrue(ponto_dentro_obstaculo((30, 40), OBSTACULO))
        self.assertTrue(ponto_dentro_obstaculo((45, 50), OBSTACULO))

    def test_ponto_fora(self):
        self.assertFalse(ponto_dentro_obstaculo((29, 45), OBSTACULO))
        self.assertFalse(ponto_dentro_obstaculo((46, 45), OBSTACULO))
        self.assertFalse(ponto_dentro_obstaculo((35, 39), OBSTACULO))
        self.assertFalse(ponto_dentro_obstaculo((35, 51), OBSTACULO))


class TestPontoLivre(unittest.TestCase):
    def setUp(self):
        self.mapa = criar_mapa([OBSTACULO])

    def test_ponto_livre(self):
        self.assertTrue(ponto_livre((5, 5), self.mapa))

    def test_ponto_dentro_de_obstaculo(self):
        self.assertFalse(ponto_livre((35, 45), self.mapa))

    def test_ponto_na_borda_do_obstaculo_esta_ocupado(self):
        self.assertFalse(ponto_livre((30, 45), self.mapa))

    def test_ponto_fora_do_mapa(self):
        self.assertFalse(ponto_livre((150, 50), self.mapa))

    def test_mapa_sem_obstaculos(self):
        self.assertTrue(ponto_livre((35, 45), criar_mapa([])))


class TestSegmentoLivre(unittest.TestCase):
    def setUp(self):
        self.mapa = criar_mapa([OBSTACULO])

    def test_segmento_longe_do_obstaculo(self):
        self.assertTrue(segmento_livre((5, 5), (20, 20), self.mapa))

    def test_segmento_passando_ao_lado(self):
        self.assertTrue(segmento_livre((20, 39), (60, 39), self.mapa))

    def test_segmento_atravessa_na_horizontal(self):
        self.assertFalse(segmento_livre((20, 45), (60, 45), self.mapa))

    def test_segmento_atravessa_na_vertical(self):
        self.assertFalse(segmento_livre((37, 30), (37, 60), self.mapa))

    def test_segmento_vertical_livre(self):
        self.assertTrue(segmento_livre((10, 30), (10, 60), self.mapa))

    def test_segmento_termina_dentro_do_obstaculo(self):
        self.assertFalse(segmento_livre((20, 45), (35, 45), self.mapa))

    def test_segmento_desliza_pela_borda(self):
        # Corre exatamente sobre a borda de baixo (y = 40).
        self.assertFalse(segmento_livre((20, 40), (60, 40), self.mapa))

    def test_segmento_toca_apenas_o_canto(self):
        # Passa só pelo canto (45, 50), sem entrar no obstáculo.
        self.assertFalse(segmento_livre((40, 55), (50, 45), self.mapa))

    def test_segmento_com_extremo_fora_do_mapa(self):
        self.assertFalse(segmento_livre((-5, 5), (10, 10), self.mapa))
        self.assertFalse(segmento_livre((10, 10), (10, 101), self.mapa))

    def test_segmento_nos_limites_do_mapa(self):
        self.assertTrue(segmento_livre((0, 0), (100, 0), self.mapa))

    def test_segmento_de_um_ponto_so_livre(self):
        self.assertTrue(segmento_livre((5, 5), (5, 5), self.mapa))

    def test_segmento_de_um_ponto_so_dentro_do_obstaculo(self):
        self.assertFalse(segmento_livre((35, 45), (35, 45), self.mapa))

    def test_mapa_sem_obstaculos(self):
        mapa = criar_mapa([])
        self.assertTrue(segmento_livre((5, 5), (95, 95), mapa))

    def test_varios_obstaculos(self):
        segundo = {"x": 60, "y": 10, "largura": 10, "altura": 10}
        mapa = criar_mapa([OBSTACULO, segundo])
        # Atravessa o segundo obstáculo (60 <= x <= 70, 10 <= y <= 20).
        self.assertFalse(segmento_livre((50, 15), (80, 15), mapa))
        # Passa entre os dois obstáculos.
        self.assertTrue(segmento_livre((50, 30), (80, 30), mapa))

    def test_segmento_atravessa_na_diagonal(self):
        self.assertFalse(
            segmento_livre(
                (20, 30),
                (60, 70),
                self.mapa
            )
        )

    def test_segmentos_com_coordenadas_decimais(self):
        self.assertFalse(
            segmento_livre(
                (20.5, 45.5),
                (60.7, 45.5),
                self.mapa
            )
        )

        self.assertTrue(
            segmento_livre(
                (20.5, 39.99),
                (60.7, 39.99),
                self.mapa
            )
        )

    def test_simetria_segmento_livre(self):
        casos = (
            ((5, 5), (20, 20)),
            ((20, 45), (60, 45)),
            ((37, 30), (37, 60)),
            ((20, 30), (60, 70)),
            ((40, 55), (50, 45)),
            ((20.5, 39.99), (60.7, 39.99)),
        )

        for a, b in casos:
            with self.subTest(a=a, b=b):
                self.assertEqual(
                    segmento_livre(a, b, self.mapa),
                    segmento_livre(b, a, self.mapa)
                )

if __name__ == "__main__":
    unittest.main()