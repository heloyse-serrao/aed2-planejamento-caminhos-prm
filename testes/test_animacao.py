"""Testes do controle de animação da busca."""

import unittest

from interface.animacao import (
    ControleAnimacao,
    decidir_indice_quadro,
    intervalo_ms,
)


class TestControleAnimacao(unittest.TestCase):

    def test_ordem_vazia_comeca_e_termina_sem_visitas(self):
        controle = ControleAnimacao([], [])
        self.assertEqual(controle.total, 0)
        self.assertEqual(controle.indice, 0)
        self.assertEqual(controle.vertices_visitados(), [])
        self.assertIsNone(controle.ultimo_visitado())
        self.assertTrue(controle.terminou())
        self.assertFalse(controle.mostrar_caminho())

    def test_avanco_e_volta_atualizam_visitas(self):
        controle = ControleAnimacao([4, 8, 12], [4, 12])
        controle.avancar()
        controle.avancar()
        self.assertEqual(controle.indice, 2)
        self.assertEqual(controle.vertices_visitados(), [4, 8])
        self.assertEqual(controle.ultimo_visitado(), 8)
        controle.voltar()
        self.assertEqual(controle.vertices_visitados(), [4])
        self.assertEqual(controle.ultimo_visitado(), 4)

    def test_avancar_e_voltar_respeitam_limites(self):
        controle = ControleAnimacao([1], [1])
        controle.voltar()
        self.assertEqual(controle.indice, 0)
        controle.avancar()
        controle.avancar()
        self.assertEqual(controle.indice, 1)

    def test_reiniciar_volta_ao_inicio(self):
        controle = ControleAnimacao([1, 2], [1, 2])
        controle.ir_para_fim()
        controle.reiniciar()
        self.assertEqual(controle.indice, 0)
        self.assertEqual(controle.vertices_visitados(), [])
        self.assertFalse(controle.terminou())

    def test_ir_para_fim_marca_todas_as_visitas(self):
        controle = ControleAnimacao([1, 2, 3], [1, 3])
        self.assertEqual(controle.total, 3)
        controle.ir_para_fim()
        self.assertEqual(controle.indice, 3)
        self.assertEqual(controle.vertices_visitados(), [1, 2, 3])
        self.assertEqual(controle.ultimo_visitado(), 3)
        self.assertTrue(controle.terminou())

    def test_caminho_so_aparece_no_fim_quando_nao_vazio(self):
        com_caminho = ControleAnimacao([1, 2], [1, 2])
        com_caminho.avancar()
        self.assertFalse(com_caminho.mostrar_caminho())
        com_caminho.ir_para_fim()
        self.assertTrue(com_caminho.mostrar_caminho())

        sem_caminho = ControleAnimacao([1], [])
        sem_caminho.ir_para_fim()
        self.assertFalse(sem_caminho.mostrar_caminho())


class TestDecisaoQuadroAnimacao(unittest.TestCase):

    def test_selecionar_em_repouso_mantem_quadro_final(self):
        controle = ControleAnimacao([0, 3, 1], [0, 3, 1])
        controle.indice = decidir_indice_quadro(
            "selecionar",
            controle.indice,
            controle.total,
        )
        self.assertEqual(controle.indice, controle.total)
        self.assertTrue(controle.mostrar_caminho())

    def test_reiniciar_volta_ao_quadro_zero(self):
        indice = decidir_indice_quadro("reiniciar", 4, 4)
        self.assertEqual(indice, 0)

    def test_concluir_animacao_mostra_quadro_final(self):
        controle = ControleAnimacao([0, 2, 1], [0, 2, 1])
        controle.indice = 2
        controle.indice = decidir_indice_quadro(
            "concluir",
            controle.indice,
            controle.total,
        )
        self.assertEqual(controle.indice, controle.total)
        self.assertTrue(controle.mostrar_caminho())

    def test_trocar_algoritmo_durante_play_mostra_quadro_final(self):
        controle = ControleAnimacao([0, 4, 1], [0, 4, 1])
        controle.indice = 1
        controle.indice = decidir_indice_quadro(
            "trocar_algoritmo",
            controle.indice,
            controle.total,
        )
        self.assertEqual(controle.indice, controle.total)
        self.assertTrue(controle.mostrar_caminho())

    def test_quadro_final_e_valido_para_todos_os_algoritmos(self):
        for algoritmo in ("BFS", "DFS", "Dijkstra"):
            with self.subTest(algoritmo=algoritmo):
                controle = ControleAnimacao([0, 5, 1], [0, 5, 1])
                controle.indice = decidir_indice_quadro(
                    "selecionar",
                    controle.indice,
                    controle.total,
                )
                self.assertEqual(controle.indice, controle.total)
                self.assertTrue(controle.mostrar_caminho())


class TestIntervaloMs(unittest.TestCase):

    def test_extremos_de_velocidade(self):
        self.assertEqual(intervalo_ms(1), 800)
        self.assertEqual(intervalo_ms(10), 30)

    def test_velocidade_fora_da_faixa_levanta_value_error(self):
        for velocidade in (0, 11, float("nan"), "5"):
            with self.subTest(velocidade=velocidade):
                with self.assertRaisesRegex(ValueError, "entre 1 e 10"):
                    intervalo_ms(velocidade)


if __name__ == "__main__":
    unittest.main()
