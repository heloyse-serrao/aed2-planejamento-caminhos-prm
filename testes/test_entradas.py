"""Testes de leitura dos parâmetros da interface."""

import unittest

from interface.entradas import ler_parametros


class TestLerParametros(unittest.TestCase):

    def test_converte_campos_validos(self):
        parametros = ler_parametros(
            " experimental ",
            "1101",
            "100",
            "5",
            "202",
        )
        self.assertEqual(
            parametros,
            ("experimental", 1101, 100, 5, 202),
        )

    def test_campos_vazios_levantam_value_error(self):
        valores = ["original", "101", "100", "5", "101"]
        for indice, campo in enumerate(
            ("perfil", "seed do mapa", "N", "k", "seed do PRM")
        ):
            with self.subTest(campo=campo):
                argumentos = list(valores)
                argumentos[indice] = "   "
                with self.assertRaisesRegex(ValueError, campo):
                    ler_parametros(*argumentos)

    def test_campos_numericos_nao_inteiros_levantam_value_error(self):
        valores = ["original", "101", "100", "5", "101"]
        for indice, campo in (
            (1, "Seed do mapa"),
            (2, "N"),
            (3, "k"),
            (4, "Seed do PRM"),
        ):
            with self.subTest(campo=campo):
                argumentos = list(valores)
                argumentos[indice] = "1.5"
                with self.assertRaisesRegex(ValueError, campo):
                    ler_parametros(*argumentos)

    def test_perfil_desconhecido_levanta_value_error(self):
        with self.assertRaisesRegex(ValueError, "Perfil inválido"):
            ler_parametros("outro", "101", "100", "5", "101")

    def test_n_e_k_precisam_ser_positivos(self):
        for campo, argumentos in (
            ("N", ("original", "101", "0", "5", "101")),
            ("k", ("original", "101", "100", "0", "101")),
        ):
            with self.subTest(campo=campo):
                with self.assertRaisesRegex(ValueError, campo):
                    ler_parametros(*argumentos)


if __name__ == "__main__":
    unittest.main()
