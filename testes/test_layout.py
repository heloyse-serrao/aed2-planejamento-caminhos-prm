"""Testes das constantes de layout sem dependências gráficas."""

import ast
from importlib import import_module
from pathlib import Path
import unittest

from interface import layout


class TestConstantesLayout(unittest.TestCase):

    def test_todos_os_valores_sao_positivos(self):
        valores = (
            layout.LARGURA_LATERAL,
            layout.LARGURA_JANELA_MINIMA,
            layout.LARGURA_JANELA_INICIAL,
            layout.ALTURA_JANELA_MINIMA,
            layout.ALTURA_JANELA_INICIAL,
            layout.ALTURA_MINIMA_GRAFICO,
            layout.ALTURA_INICIAL_GRAFICO,
            layout.ALTURA_MINIMA_TABELA,
            layout.ALTURA_INICIAL_TABELA,
            layout.ALTURA_BARRA_ANIMACAO,
            layout.ALTURA_BARRA_STATUS,
            layout.TEMPO_DEBOUNCE_MS,
        )
        self.assertTrue(all(valor > 0 for valor in valores))

    def test_tamanhos_minimos_sao_menores_que_os_iniciais(self):
        self.assertLess(
            layout.LARGURA_JANELA_MINIMA,
            layout.LARGURA_JANELA_INICIAL,
        )
        self.assertLess(
            layout.ALTURA_JANELA_MINIMA,
            layout.ALTURA_JANELA_INICIAL,
        )
        self.assertLess(
            layout.ALTURA_MINIMA_GRAFICO,
            layout.ALTURA_INICIAL_GRAFICO,
        )
        self.assertLess(
            layout.ALTURA_MINIMA_TABELA,
            layout.ALTURA_INICIAL_TABELA,
        )

    def test_proporcao_inicial_fica_entre_zero_e_um(self):
        self.assertGreater(layout.PROPORCAO_INICIAL_DIVISOR, 0)
        self.assertLess(layout.PROPORCAO_INICIAL_DIVISOR, 1)


class TestImportsJanela(unittest.TestCase):

    def test_imports_puros_da_janela_exist(self):
        caminho_janela = (
            Path(__file__).resolve().parents[1]
            / "interface"
            / "janela.py"
        )
        arvore = ast.parse(
            caminho_janela.read_text(encoding="utf-8"),
            filename=str(caminho_janela),
        )
        modulos = {
            "interface.layout",
            "interface.animacao",
            "interface.controlador",
            "interface.entradas",
            "interface.temas",
        }

        for no in ast.walk(arvore):
            if not isinstance(no, ast.ImportFrom) or no.module not in modulos:
                continue
            modulo = import_module(no.module)
            for nome in no.names:
                with self.subTest(modulo=no.module, nome=nome.name):
                    self.assertTrue(
                        hasattr(modulo, nome.name),
                        f"{no.module} não define {nome.name}",
                    )


if __name__ == "__main__":
    unittest.main()
