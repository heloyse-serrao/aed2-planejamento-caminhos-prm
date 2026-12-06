"""Testes de integração do executor de experimentos."""

import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from experimentos.executar_todos import principal


class GrafoPequeno:

    def vizinhos(self, vertice):
        return [1] if vertice == 0 else [0]

    def peso(self, origem, destino):
        return 1.0

    def quantidade_vertices(self):
        return 2

    def quantidade_arestas(self):
        return 1

    def grau_medio(self):
        return 1.0


class TestExecutarTodos(unittest.TestCase):

    def test_principal_usa_buscas_reais_e_saida_temporaria(self):
        ambientes = [
            {
                "perfil": perfil,
                "seed_mapa": 101,
                "mapa": {
                    "seed": 101,
                    "obstaculos": [],
                },
            }
            for perfil in ("original", "experimental")
        ]
        grafo = GrafoPequeno()

        with tempfile.TemporaryDirectory() as diretorio:
            captura = io.StringIO()
            with (
                mock.patch(
                    "experimentos.executar_todos.construir_prm",
                    return_value=grafo,
                ),
                contextlib.redirect_stdout(captura),
            ):
                resultado = principal(
                    pasta_saida=diretorio,
                    ambientes=ambientes,
                    repeticoes=1,
                )

            pasta_saida = Path(diretorio)
            self.assertEqual(len(resultado["registros"]), 48)
            self.assertEqual(resultado["alertas"], [])
            self.assertTrue(
                list((pasta_saida / "tabelas").rglob("*.csv"))
            )
            self.assertTrue(
                list((pasta_saida / "graficos").rglob("*.png"))
            )
            self.assertIn("Total de registros: 48 (esperado 48)", captura.getvalue())


if __name__ == "__main__":
    unittest.main()
