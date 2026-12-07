"""Testes das paletas e utilitários de cor."""

import re
import unittest

from interface.temas import (
    PALETAS,
    clarear,
    escurecer,
    obter_paleta,
    razao_contraste,
)
from visualizacao.visualizacao import CORES_ALGORITMOS


class TestTemas(unittest.TestCase):

    def test_contraste_preto_branco_e_21(self):
        self.assertAlmostEqual(
            razao_contraste("#000000", "#FFFFFF"),
            21.0,
        )

    def test_textos_atendem_contraste_wcag_nos_dois_modos(self):
        for modo, paleta in PALETAS.items():
            with self.subTest(modo=modo):
                self.assertGreaterEqual(
                    razao_contraste(paleta["texto"], paleta["fundo"]),
                    4.5,
                )
                self.assertGreaterEqual(
                    razao_contraste(
                        paleta["texto_secundario"],
                        paleta["fundo"],
                    ),
                    4.5,
                )
                self.assertGreaterEqual(
                    razao_contraste(
                        paleta["texto_secundario"],
                        paleta["superficie"],
                    ),
                    4.5,
                )
                self.assertGreaterEqual(
                    razao_contraste(
                        paleta["fundo"],
                        paleta["destaque"],
                    ),
                    4.5,
                )

    def test_modo_invalido_levanta_value_error(self):
        with self.assertRaisesRegex(ValueError, "Modo inválido"):
            obter_paleta("automático")

    def test_clarear_preserva_formato_hex_e_fator_zero(self):
        original = "#0072B2"
        resultado = clarear(original, 0.4)
        self.assertRegex(resultado, re.compile(r"^#[0-9A-Fa-f]{6}$"))
        self.assertEqual(clarear(original, 0), original)

    def test_escurecer_preserva_formato_hex_e_limites(self):
        original = "#E69F00"
        resultado = escurecer(original, 0.25)
        self.assertRegex(resultado, re.compile(r"^#[0-9A-Fa-f]{6}$"))
        self.assertEqual(escurecer(original, 0), original)
        self.assertEqual(escurecer(original, 1), "#000000")

    def test_cores_de_algoritmo_tem_contraste_na_tabela_nos_dois_modos(self):
        for modo, fator, ajustar in (
            ("claro", 0.25, escurecer),
            ("escuro", 0.48, clarear),
        ):
            paleta = PALETAS[modo]
            for algoritmo, cor in CORES_ALGORITMOS.items():
                with self.subTest(modo=modo, algoritmo=algoritmo):
                    self.assertGreaterEqual(
                        razao_contraste(
                            ajustar(cor, fator),
                            paleta["superficie"],
                        ),
                        3,
                    )


if __name__ == "__main__":
    unittest.main()
