"""Testes do módulo backend/mapa.py."""

import random
import unittest

from itertools import combinations
from unittest.mock import patch

import config

from backend.mapa import (
    gerar_mapa,
    gerar_obstaculos,
    _obstaculos_em_conflito,
    FalhaGeracaoObstaculos,
)

from backend.validacao_mapa import validar_mapa

class TestMapa(unittest.TestCase):
    def test_mapa_tem_os_campos_do_contrato(self):
        mapa = gerar_mapa(101)
        campos = {"largura", "altura", "inicio", "objetivo", "seed", "obstaculos"}
        self.assertEqual(set(mapa.keys()), campos)

    def test_quantidade_de_obstaculos(self):
        mapa = gerar_mapa(101)
        self.assertEqual(len(mapa["obstaculos"]), config.QUANTIDADE_OBSTACULOS)

    def test_tamanho_dos_obstaculos_respeita_os_limites(self):
        for seed in range(101, 111):
            for obst in gerar_mapa(seed)["obstaculos"]:
                self.assertGreaterEqual(obst["largura"], config.LARGURA_MIN_OBSTACULO)
                self.assertLessEqual(obst["largura"], config.LARGURA_MAX_OBSTACULO)
                self.assertGreaterEqual(obst["altura"], config.ALTURA_MIN_OBSTACULO)
                self.assertLessEqual(obst["altura"], config.ALTURA_MAX_OBSTACULO)

    def test_obstaculos_ficam_dentro_do_mapa(self):
        for seed in range(101, 111):
            mapa = gerar_mapa(seed)
            for obst in mapa["obstaculos"]:
                self.assertGreaterEqual(obst["x"], 0)
                self.assertGreaterEqual(obst["y"], 0)
                self.assertLessEqual(obst["x"] + obst["largura"], mapa["largura"])
                self.assertLessEqual(obst["y"] + obst["altura"], mapa["altura"])

    def test_nenhum_obstaculo_cobre_inicio_e_objetivo(self):
        for seed in range(101, 111):
            mapa = gerar_mapa(seed)
            for ponto in (mapa["inicio"], mapa["objetivo"]):
                px, py = ponto
                for obst in mapa["obstaculos"]:
                    cobre_x = obst["x"] <= px <= obst["x"] + obst["largura"]
                    cobre_y = obst["y"] <= py <= obst["y"] + obst["altura"]
                    self.assertFalse(cobre_x and cobre_y)

    def test_mesma_seed_gera_o_mesmo_mapa(self):
        self.assertEqual(gerar_mapa(101), gerar_mapa(101))

    def test_seeds_diferentes_geram_mapas_diferentes(self):
        mapa_a = gerar_mapa(101)
        mapa_b = gerar_mapa(102)
        self.assertNotEqual(mapa_a["obstaculos"], mapa_b["obstaculos"])

    def test_obstaculos_nao_se_sobrepoem(self):
        for seed in config.SEEDS_MAPAS_EXPERIMENTOS:
            with self.subTest(seed=seed):
                mapa = gerar_mapa(seed)

                for a, b in combinations(
                    mapa["obstaculos"], 2
                ):
                    self.assertFalse(
                        _obstaculos_em_conflito(a, b, 0)
                    )

    def test_espacamento_minimo_entre_obstaculos(self):
        for seed in config.SEEDS_MAPAS_EXPERIMENTOS:
            with self.subTest(seed=seed):
                mapa = gerar_mapa(seed)

                for a, b in combinations(
                    mapa["obstaculos"], 2
                ):
                    separacao_x = max(
                        b["x"] - (a["x"] + a["largura"]),
                        a["x"] - (b["x"] + b["largura"]),
                        0
                    )

                    separacao_y = max(
                        b["y"] - (a["y"] + a["altura"]),
                        a["y"] - (b["y"] + b["altura"]),
                        0
                    )

                    self.assertGreaterEqual(
                        max(separacao_x, separacao_y),
                        config.ESPACAMENTO_MIN_OBSTACULOS
                    )

    def test_mapas_experimentais_validos(self):
        for seed in config.SEEDS_MAPAS_EXPERIMENTOS:
            with self.subTest(seed=seed):
                mapa = gerar_mapa(seed)

                self.assertTrue(
                    validar_mapa(
                        mapa,
                        config.RESOLUCAO_GRADE
                    )
                )

    def test_reprodutibilidade_mapas_experimentais(self):
        for seed in config.SEEDS_MAPAS_EXPERIMENTOS:
            with self.subTest(seed=seed):
                self.assertEqual(
                    gerar_mapa(seed),
                    gerar_mapa(seed)
                )

    def test_quantidade_negativa_obstaculos(self):
        with self.assertRaises(ValueError):
            gerar_obstaculos(
                random.Random(101),
                quantidade=-1
            )

    def test_espacamento_negativo(self):
        with self.assertRaises(ValueError):
            gerar_obstaculos(
                random.Random(101),
                espacamento=-1
            )

    def test_falha_posicionamento_obstaculos(self):
        with self.assertRaises(FalhaGeracaoObstaculos):
            gerar_obstaculos(
                random.Random(101),
                quantidade=1,
                largura_min=10,
                largura_max=10,
                altura_min=10,
                altura_max=10,
                largura_mapa=10,
                altura_mapa=10,
                inicio=(5, 5),
                objetivo=(9, 9),
                max_tentativas=3
            )

    @patch("backend.mapa.validar_mapa", return_value=True)
    @patch("backend.mapa.gerar_obstaculos")
    def test_regeneracao_apos_falha_posicionamento(
        self,
        mock_gerar_obstaculos,
        mock_validar_mapa
    ):
        obstaculos = [
            {
                "x": 20,
                "y": 20,
                "largura": 10,
                "altura": 10
            }
        ]

        mock_gerar_obstaculos.side_effect = [
            FalhaGeracaoObstaculos("Falha simulada"),
            obstaculos
        ]

        mapa = gerar_mapa(
            seed=101,
            quantidade=1,
            max_tentativas=2
        )

        self.assertEqual(
            mock_gerar_obstaculos.call_count,
            2
        )

        self.assertEqual(
            mapa["obstaculos"],
            obstaculos
        )

        mock_validar_mapa.assert_called_once()

        rng_primeira = (
            mock_gerar_obstaculos.call_args_list[0].args[0]
        )

        rng_segunda = (
            mock_gerar_obstaculos.call_args_list[1].args[0]
        )

        self.assertIs(rng_primeira, rng_segunda)

    @patch(
        "backend.mapa.gerar_obstaculos",
        side_effect=FalhaGeracaoObstaculos("Falha simulada")
    )
    def test_limite_tentativas_mapa(
        self,
        mock_gerar_obstaculos
    ):
        with self.assertRaises(RuntimeError):
            gerar_mapa(
                seed=101,
                max_tentativas=3
            )

        self.assertEqual(
            mock_gerar_obstaculos.call_count,
            3
        )

    def _gerar_mapa_experimental(self, seed):
        """Gera um mapa com a configuração experimental."""

        return gerar_mapa(
            seed=seed,
            quantidade=config.QUANTIDADE_OBSTACULOS_EXPERIMENTAL,
            largura_min=config.LARGURA_MIN_OBSTACULO_EXPERIMENTAL,
            largura_max=config.LARGURA_MAX_OBSTACULO_EXPERIMENTAL,
            altura_min=config.ALTURA_MIN_OBSTACULO_EXPERIMENTAL,
            altura_max=config.ALTURA_MAX_OBSTACULO_EXPERIMENTAL,
        )

    def test_quantidade_obstaculos_experimental(self):
        for seed in config.SEEDS_MAPAS_EXPERIMENTOS:
            with self.subTest(seed=seed):
                mapa = self._gerar_mapa_experimental(seed)

                self.assertEqual(
                    len(mapa["obstaculos"]),
                    config.QUANTIDADE_OBSTACULOS_EXPERIMENTAL
                )

    def test_dimensoes_obstaculos_experimentais(self):
        for seed in config.SEEDS_MAPAS_EXPERIMENTOS:
            with self.subTest(seed=seed):
                mapa = self._gerar_mapa_experimental(seed)

                for obstaculo in mapa["obstaculos"]:
                    self.assertGreaterEqual(
                        obstaculo["largura"],
                        config.LARGURA_MIN_OBSTACULO_EXPERIMENTAL
                    )

                    self.assertLessEqual(
                        obstaculo["largura"],
                        config.LARGURA_MAX_OBSTACULO_EXPERIMENTAL
                    )

                    self.assertGreaterEqual(
                        obstaculo["altura"],
                        config.ALTURA_MIN_OBSTACULO_EXPERIMENTAL
                    )

                    self.assertLessEqual(
                        obstaculo["altura"],
                        config.ALTURA_MAX_OBSTACULO_EXPERIMENTAL
                    )

    def test_espacamento_mapa_experimental(self):
        for seed in config.SEEDS_MAPAS_EXPERIMENTOS:
            with self.subTest(seed=seed):
                mapa = self._gerar_mapa_experimental(seed)

                for a, b in combinations(
                    mapa["obstaculos"], 2
                ):
                    separacao_x = max(
                        b["x"] - (a["x"] + a["largura"]),
                        a["x"] - (b["x"] + b["largura"]),
                        0
                    )

                    separacao_y = max(
                        b["y"] - (a["y"] + a["altura"]),
                        a["y"] - (b["y"] + b["altura"]),
                        0
                    )

                    self.assertGreaterEqual(
                        max(separacao_x, separacao_y),
                        config.ESPACAMENTO_MIN_OBSTACULOS
                    )

    def test_cenario_experimental_valido(self):
        for seed in config.SEEDS_MAPAS_EXPERIMENTOS:
            with self.subTest(seed=seed):
                mapa = self._gerar_mapa_experimental(seed)

                self.assertTrue(
                    validar_mapa(
                        mapa,
                        config.RESOLUCAO_GRADE
                    )
                )

    def test_cenario_experimental_reprodutivel(self):
        for seed in config.SEEDS_MAPAS_EXPERIMENTOS:
            with self.subTest(seed=seed):
                self.assertEqual(
                    self._gerar_mapa_experimental(seed),
                    self._gerar_mapa_experimental(seed)
                )

    def test_limites_mapa_experimental(self):
        for seed in config.SEEDS_MAPAS_EXPERIMENTOS:
            with self.subTest(seed=seed):
                mapa = self._gerar_mapa_experimental(seed)

                for obstaculo in mapa["obstaculos"]:
                    self.assertGreaterEqual(obstaculo["x"], 0)
                    self.assertGreaterEqual(obstaculo["y"], 0)

                    self.assertLessEqual(
                        obstaculo["x"] + obstaculo["largura"],
                        mapa["largura"]
                    )

                    self.assertLessEqual(
                        obstaculo["y"] + obstaculo["altura"],
                        mapa["altura"]
                    )

    def test_protecao_inicio_objetivo_experimental(self):
        for seed in config.SEEDS_MAPAS_EXPERIMENTOS:
            with self.subTest(seed=seed):
                mapa = self._gerar_mapa_experimental(seed)

                for px, py in (
                    mapa["inicio"],
                    mapa["objetivo"]
                ):
                    for obstaculo in mapa["obstaculos"]:
                        cobre_x = (
                            obstaculo["x"] <= px
                            <= obstaculo["x"] + obstaculo["largura"]
                        )

                        cobre_y = (
                            obstaculo["y"] <= py
                            <= obstaculo["y"] + obstaculo["altura"]
                        )

                        self.assertFalse(cobre_x and cobre_y)

    def test_conflitos_geometricos_obstaculos(self):
        obstaculo_a = {
            "x": 10,
            "y": 10,
            "largura": 10,
            "altura": 10
        }

        casos = (
            ("Sobreposicao", 15, 15, 10, 10, True),
            ("Encostados", 20, 10, 10, 10, True),
            ("Separacao insuficiente", 21, 10, 10, 10, True),
            ("Separacao exata", 22, 10, 10, 10, False),
            ("Separacao suficiente", 25, 10, 10, 10, False),
            ("Contido", 12, 12, 5, 5, True),
            ("Separacao vertical", 10, 22, 10, 10, False),
        )

        for nome, x, y, largura, altura, esperado in casos:
            with self.subTest(caso=nome):
                obstaculo_b = {
                    "x": x,
                    "y": y,
                    "largura": largura,
                    "altura": altura
                }

                self.assertEqual(
                    _obstaculos_em_conflito(
                        obstaculo_a,
                        obstaculo_b,
                        2
                    ),
                    esperado
                )

                self.assertEqual(
                    _obstaculos_em_conflito(
                        obstaculo_b,
                        obstaculo_a,
                        2
                    ),
                    esperado
                )

    def test_dimensoes_invalidas_obstaculos(self):
        casos = (
            {"largura_min": 0},
            {"altura_min": 0},
            {"largura_min": 21, "largura_max": 20},
            {"altura_min": 21, "altura_max": 20},
            {"largura_max": 101},
            {"altura_max": 101},
        )

        for parametros in casos:
            with self.subTest(parametros=parametros):
                with self.assertRaises(ValueError):
                    gerar_obstaculos(
                        random.Random(101),
                        **parametros
                    )

    def test_limite_invalido_tentativas_obstaculo(self):
        for limite in (0, -1):
            with self.subTest(limite=limite):
                with self.assertRaises(ValueError):
                    gerar_obstaculos(
                        random.Random(101),
                        max_tentativas=limite
                    )

    def test_gerar_mapa_sem_obstaculos(self):
        mapa = gerar_mapa(
            seed=101,
            quantidade=0
        )

        self.assertEqual(mapa["obstaculos"], [])

        self.assertTrue(
            validar_mapa(
                mapa,
                config.RESOLUCAO_GRADE
            )
        )

if __name__ == "__main__":
    unittest.main()