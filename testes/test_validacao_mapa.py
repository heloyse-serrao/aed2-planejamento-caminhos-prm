"""Testes do módulo de validação do mapa."""

import unittest
from unittest.mock import patch

from backend.mapa import gerar_mapa
from backend.validacao_mapa import (
    criar_grade,
    existe_caminho_grade,
    validar_mapa,
)


def criar_mapa(obstaculos, largura=20, altura=20, inicio=(1, 1), objetivo=(19, 19)):
    """Monta um mapa pequeno à mão, no formato do contrato."""
    return {
        "largura": largura,
        "altura": altura,
        "inicio": inicio,
        "objetivo": objetivo,
        "seed": 0,
        "obstaculos": obstaculos,
    }


class TestCriarGrade(unittest.TestCase):
    def test_dimensoes_da_grade(self):
        grade = criar_grade(criar_mapa([], largura=10, altura=10), 1)
        self.assertEqual(len(grade), 11)
        self.assertEqual(len(grade[0]), 11)

    def test_celulas_livres_e_ocupadas(self):
        obstaculo = {"x": 2, "y": 2, "largura": 3, "altura": 3}
        grade = criar_grade(criar_mapa([obstaculo], largura=10, altura=10), 1)
        self.assertTrue(grade[1][1])
        self.assertFalse(grade[2][2])  # canto do obstáculo
        self.assertFalse(grade[3][3])  # interior
        self.assertFalse(grade[5][5])  # canto oposto
        self.assertTrue(grade[6][6])

    def test_resolucao_maior_gera_grade_menor(self):
        grade = criar_grade(criar_mapa([], largura=100, altura=100), 5)
        self.assertEqual(len(grade), 21)
        self.assertEqual(len(grade[0]), 21)

    def test_resolucao_invalida_criar_grade(self):
        mapa = criar_mapa([])

        for resolucao in (0, -1):
            with self.subTest(resolucao=resolucao):
                with self.assertRaises(ValueError):
                    criar_grade(mapa, resolucao)

    def test_grade_retangular(self):
        mapa = criar_mapa(
            [],
            largura=20,
            altura=10
        )

        grade = criar_grade(mapa, 2)

        self.assertEqual(len(grade), 11)
        self.assertEqual(len(grade[0]), 6)

class TestExisteCaminhoGrade(unittest.TestCase):
    def test_grade_livre(self):
        grade = [[True] * 3 for _ in range(3)]
        self.assertTrue(existe_caminho_grade(grade, (0, 0), (2, 2)))

    def test_parede_bloqueia_o_caminho(self):
        grade = [[True] * 3 for _ in range(3)]
        grade[1] = [False, False, False]
        self.assertFalse(existe_caminho_grade(grade, (0, 0), (2, 2)))

    def test_origem_ocupada(self):
        grade = [[True] * 3 for _ in range(3)]
        grade[0][0] = False
        self.assertFalse(existe_caminho_grade(grade, (0, 0), (2, 2)))

    def test_destino_ocupado(self):
        grade = [[True] * 3 for _ in range(3)]
        grade[2][2] = False
        self.assertFalse(existe_caminho_grade(grade, (0, 0), (2, 2)))

    def test_origem_igual_ao_destino(self):
        grade = [[True] * 3 for _ in range(3)]
        self.assertTrue(existe_caminho_grade(grade, (1, 1), (1, 1)))

    def test_ponto_fora_da_grade(self):
        grade = [[True] * 3 for _ in range(3)]
        self.assertFalse(existe_caminho_grade(grade, (0, 0), (5, 5)))

    def test_grade_vazia(self):
        for grade in ([], [[]]):
            with self.subTest(grade=grade):
                self.assertFalse(
                    existe_caminho_grade(
                        grade,
                        (0, 0),
                        (1, 1)
                    )
                )

class TestValidarMapa(unittest.TestCase):
    def test_mapa_sem_obstaculos(self):
        self.assertTrue(validar_mapa(criar_mapa([]), 1))

    def test_parede_completa_bloqueia(self):
        parede = {"x": 0, "y": 9, "largura": 20, "altura": 2}
        self.assertFalse(validar_mapa(criar_mapa([parede]), 1))

    def test_parede_com_abertura(self):
        parede = {"x": 0, "y": 9, "largura": 15, "altura": 2}
        self.assertTrue(validar_mapa(criar_mapa([parede]), 1))

    def test_inicio_dentro_de_obstaculo(self):
        bloco = {"x": 0, "y": 0, "largura": 5, "altura": 5}
        self.assertFalse(validar_mapa(criar_mapa([bloco]), 1))

    def test_objetivo_dentro_de_obstaculo(self):
        bloco = {"x": 15, "y": 15, "largura": 5, "altura": 5}
        self.assertFalse(validar_mapa(criar_mapa([bloco]), 1))

    def test_resolucao_maior(self):
        mapa = criar_mapa([], largura=100, altura=100, inicio=(5, 5), objetivo=(95, 95))
        self.assertTrue(validar_mapa(mapa, 5))

    def test_resolucao_invalida(self):
        with self.assertRaises(ValueError):
            validar_mapa(criar_mapa([]), 0)
        with self.assertRaises(ValueError):
            validar_mapa(criar_mapa([]), -1)

    def test_obstaculo_fino_entre_celulas_vizinhas(self):
        # Parede fina em x = 3..5: nenhum ponto da grade (x = 0, 10, 20)
        # cai dentro dela, mas o segmento entre as colunas 0 e 1 cruza.
        parede = {"x": 3, "y": 0, "largura": 2, "altura": 20}
        self.assertFalse(validar_mapa(criar_mapa([parede]), 10))

    def test_inicio_nao_alcanca_ponto_da_grade(self):
        # O início (4, 4) arredonda para (0, 0), mas o obstáculo está no meio.
        bloco = {"x": 2, "y": 0, "largura": 1, "altura": 10}
        mapa = criar_mapa([bloco], inicio=(4, 4))
        self.assertFalse(validar_mapa(mapa, 10))

    def test_objetivo_nao_alcanca_ponto_da_grade(self):
        # O objetivo (16, 16) arredonda para (20, 20), mas o obstáculo está no meio.
        bloco = {"x": 17, "y": 17, "largura": 1, "altura": 1}
        mapa = criar_mapa([bloco], objetivo=(16, 16))
        self.assertFalse(validar_mapa(mapa, 10))


class TestGerarMapaComValidacao(unittest.TestCase):
    def test_mapa_gerado_e_valido(self):
        for seed in range(101, 106):
            mapa = gerar_mapa(seed)
            self.assertTrue(validar_mapa(mapa, 1))

    def test_mesma_seed_gera_o_mesmo_mapa(self):
        self.assertEqual(gerar_mapa(101), gerar_mapa(101))

    def test_mapa_invalido_e_descartado_e_regenerado(self):
        with patch("backend.mapa.validar_mapa", side_effect=[False, True]) as falso:
            gerar_mapa(101)
        self.assertEqual(falso.call_count, 2)
        primeira = falso.call_args_list[0].args[0]
        segunda = falso.call_args_list[1].args[0]
        # A nova tentativa precisa ser um mapa diferente do descartado.
        self.assertNotEqual(primeira["obstaculos"], segunda["obstaculos"])

    def test_falha_ao_atingir_limite_de_tentativas(self):
        with patch("backend.mapa.validar_mapa", return_value=False) as falso:
            with self.assertRaises(RuntimeError):
                gerar_mapa(101, max_tentativas=3)
        self.assertEqual(falso.call_count, 3)

    def test_zero_tentativas_falha(self):
        with self.assertRaises(RuntimeError):
            gerar_mapa(101, max_tentativas=0)


if __name__ == "__main__":
    unittest.main()