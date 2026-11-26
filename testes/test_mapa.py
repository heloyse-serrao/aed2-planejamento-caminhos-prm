"""Testes do módulo backend/mapa.py."""

import unittest

import config
from backend.mapa import gerar_mapa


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


if __name__ == "__main__":
    unittest.main()