"""Testes de leitura dos parâmetros da interface."""

import unittest

from interface.entradas import ler_parametros, validar_campos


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
                with self.assertRaises(ValueError) as contexto:
                    ler_parametros(*argumentos)
                self.assertIn(campo.lower(), str(contexto.exception).lower())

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

    def test_validar_campos_retorna_erros_de_cada_tipo(self):
        casos = (
            (
                ("", "101", "100", "5", "101"),
                "perfil",
            ),
            (
                ("outro", "101", "100", "5", "101"),
                "perfil",
            ),
            (
                ("original", "", "100", "5", "101"),
                "seed_mapa",
            ),
            (
                ("original", "abc", "100", "5", "101"),
                "seed_mapa",
            ),
            (
                ("original", "101", "", "5", "101"),
                "n",
            ),
            (
                ("original", "101", "abc", "5", "101"),
                "n",
            ),
            (
                ("original", "101", "0", "5", "101"),
                "n",
            ),
            (
                ("original", "101", "100", "", "101"),
                "k",
            ),
            (
                ("original", "101", "100", "abc", "101"),
                "k",
            ),
            (
                ("original", "101", "100", "0", "101"),
                "k",
            ),
            (
                ("original", "101", "100", "5", ""),
                "seed_prm",
            ),
            (
                ("original", "101", "100", "5", "abc"),
                "seed_prm",
            ),
        )
        for argumentos, campo in casos:
            with self.subTest(campo=campo, argumentos=argumentos):
                erros = validar_campos(*argumentos)
                self.assertIn(campo, erros)
                self.assertTrue(erros[campo])

    def test_validar_campos_retorna_varios_erros(self):
        erros = validar_campos("inválido", "abc", "0", "-1", "")
        self.assertEqual(
            set(erros),
            {"perfil", "seed_mapa", "n", "k", "seed_prm"},
        )
        self.assertIn("Você digitou", erros["seed_mapa"])
        self.assertIn("maior ou igual a 1", erros["n"])
        self.assertIn("maior ou igual a 1", erros["k"])

    def test_validar_campos_vazio_indica_que_tudo_e_valido(self):
        erros = validar_campos("original", "101", "100", "5", "101")
        self.assertEqual(erros, {})

    def test_ler_parametros_usa_validacao_e_levanta_value_error(self):
        with self.assertRaisesRegex(ValueError, "N deve ser"):
            ler_parametros("original", "101", "abc", "5", "101")


if __name__ == "__main__":
    unittest.main()
