"""Testes do controlador da simulação."""

import unittest
from unittest import mock

from backend.grafo import Grafo
from interface.controlador import executar_simulacao, linhas_resumo


def resultado_falso(
    algoritmo,
    encontrou=True,
    tempo_execucao=0.012,
):
    return {
        "algoritmo": algoritmo,
        "encontrou_caminho": encontrou,
        "ordem_visita": [0, 1],
        "vertices_visitados": 2,
        "caminho": [0, 1] if encontrou else [],
        "vertices_no_caminho": 2 if encontrou else 0,
        "arestas_no_caminho": 1 if encontrou else 0,
        "distancia_total": 3.5 if encontrou else None,
        "tempo_execucao": tempo_execucao,
    }


class TestControlador(unittest.TestCase):

    def setUp(self):
        self.grafo = Grafo()
        self.grafo.adicionar_vertice(0, (0.0, 0.0))
        self.grafo.adicionar_vertice(1, (3.0, 0.0))
        self.grafo.adicionar_aresta(0, 1, 3.0)
        self.mapa = {
            "seed": 101,
            "obstaculos": [],
        }

    def _buscas_falsas(self, chamadas):
        def busca(algoritmo, encontrou=True):
            def executar(grafo, inicio=0, objetivo=1):
                return resultado_falso(algoritmo, encontrou)

            executar_mock = mock.Mock(wraps=executar)
            chamadas.append((algoritmo, executar_mock))
            return executar_mock

        return {
            "BFS": busca("BFS", False),
            "DFS": busca("DFS", True),
        }

    def test_parametros_invalidos_levantam_value_error(self):
        buscas = {"BFS": lambda grafo, inicio=0, objetivo=1: {}}
        casos = (
            ("perfil desconhecido", ("outro", 101, 10, 2, 101, buscas)),
            ("n zero", ("original", 101, 0, 2, 101, buscas)),
            ("k zero", ("original", 101, 10, 0, 101, buscas)),
            ("buscas vazio", ("original", 101, 10, 2, 101, {})),
        )
        for nome, argumentos in casos:
            with self.subTest(caso=nome):
                with self.assertRaisesRegex(ValueError, ".+"):
                    executar_simulacao(*argumentos)

    def test_buscas_recebem_o_mesmo_grafo_e_origem_destino(self):
        chamadas = []
        buscas = self._buscas_falsas(chamadas)
        with (
            mock.patch(
                "interface.controlador.gerar_ambientes",
                return_value=[
                    {
                        "perfil": "original",
                        "seed_mapa": 101,
                        "mapa": self.mapa,
                    }
                ],
            ),
            mock.patch(
                "interface.controlador.construir_prm",
                return_value=self.grafo,
            ) as construir,
        ):
            simulacao = executar_simulacao(
                "original",
                101,
                20,
                4,
                102,
                buscas,
            )

        construir.assert_called_once_with(self.mapa, 20, 4, 102)
        self.assertIs(simulacao["grafo"], self.grafo)
        self.assertEqual(len(chamadas), 2)
        for algoritmo, executar_mock in chamadas:
            with self.subTest(algoritmo=algoritmo):
                self.assertEqual(executar_mock.call_count, 1)
                self.assertEqual(
                    executar_mock.call_args.args,
                    (self.grafo, 0, 1),
                )
                self.assertEqual(executar_mock.call_args.kwargs, {})
        self.assertEqual(simulacao["vertices"], 2)
        self.assertEqual(simulacao["arestas"], 1)

    def test_sem_caminho_resumo_tem_none_e_tempo_em_ms(self):
        chamadas = []
        buscas = self._buscas_falsas(chamadas)
        with (
            mock.patch(
                "interface.controlador.gerar_ambientes",
                return_value=[
                    {
                        "perfil": "original",
                        "seed_mapa": 101,
                        "mapa": self.mapa,
                    }
                ],
            ),
            mock.patch(
                "interface.controlador.construir_prm",
                return_value=self.grafo,
            ),
        ):
            simulacao = executar_simulacao(
                "original",
                101,
                20,
                4,
                102,
                buscas,
            )

        linhas = linhas_resumo(simulacao)
        linha_bfs = next(
            linha for linha in linhas if linha["algoritmo"] == "BFS"
        )
        self.assertFalse(linha_bfs["encontrou_caminho"])
        self.assertIsNone(linha_bfs["vertices_no_caminho"])
        self.assertIsNone(linha_bfs["arestas_no_caminho"])
        self.assertIsNone(linha_bfs["distancia_total"])
        self.assertEqual(linha_bfs["tempo_busca"], 12.0)
        self.assertEqual(
            set(linha_bfs),
            {
                "algoritmo",
                "encontrou_caminho",
                "vertices_visitados",
                "vertices_no_caminho",
                "arestas_no_caminho",
                "distancia_total",
                "tempo_busca",
            },
        )

    def test_mesma_seed_reproduz_mapa_e_grafo(self):
        buscas = {
            "BFS": lambda grafo, inicio=0, objetivo=1: resultado_falso("BFS")
        }
        primeira = executar_simulacao(
            "original",
            101,
            30,
            4,
            222,
            buscas,
        )
        segunda = executar_simulacao(
            "original",
            101,
            30,
            4,
            222,
            buscas,
        )

        self.assertEqual(primeira["mapa"], segunda["mapa"])
        self.assertEqual(
            primeira["grafo"].vertices,
            segunda["grafo"].vertices,
        )
        self.assertEqual(
            primeira["grafo"].adjacencias,
            segunda["grafo"].adjacencias,
        )
        self.assertEqual(primeira["arestas"], segunda["arestas"])


if __name__ == "__main__":
    unittest.main()
