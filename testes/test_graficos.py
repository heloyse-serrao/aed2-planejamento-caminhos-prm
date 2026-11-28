"""Testes dos gráficos dos experimentos."""

import tempfile
import unittest
from pathlib import Path
from unittest import mock

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

import experimentos.graficos as graficos
from experimentos.graficos import (
    grafico_amostras_distancia,
    grafico_amostras_arestas,
    grafico_amostras_grau_medio,
    grafico_amostras_tempo_busca,
    grafico_amostras_tempo_construcao,
    grafico_amostras_visitados,
    grafico_k_conectividade,
    gerar_graficos_n,
    gerar_graficos_restantes,
    gerar_todos_graficos,
)


class TestGraficosExperimentais(unittest.TestCase):

    def setUp(self):
        self.linhas = [
            {
                "experimento": "A",
                "n": 50,
                "k": 5,
                "algoritmo": "BFS",
                "arestas": 10.0,
                "grau_medio": 1.2,
                "vertices_visitados": 12.0,
            },
            {
                "experimento": "A",
                "n": 50,
                "k": 5,
                "algoritmo": "DFS",
                "arestas": 10.0,
                "grau_medio": 1.2,
                "vertices_visitados": 8.0,
            },
            {
                "experimento": "A",
                "n": 50,
                "k": 5,
                "algoritmo": "Dijkstra",
                "arestas": 10.0,
                "grau_medio": 1.2,
                "vertices_visitados": 6.0,
            },
            {
                "experimento": "A",
                "n": 100,
                "k": 5,
                "algoritmo": "BFS",
                "arestas": 20.0,
                "grau_medio": 1.4,
                "vertices_visitados": 20.0,
            },
            {
                "experimento": "A",
                "n": 100,
                "k": 5,
                "algoritmo": "DFS",
                "arestas": 20.0,
                "grau_medio": 1.4,
                "vertices_visitados": 15.0,
            },
            {
                "experimento": "A",
                "n": 100,
                "k": 5,
                "algoritmo": "Dijkstra",
                "arestas": 20.0,
                "grau_medio": 1.4,
                "vertices_visitados": 12.0,
            },
            {
                "experimento": "B",
                "n": 200,
                "k": 2,
                "algoritmo": "BFS",
                "arestas": 999.0,
                "grau_medio": 99.0,
                "vertices_visitados": 999.0,
            },
        ]

    def tearDown(self):
        plt.close("all")

    def _inspecionar_grafico(self, funcao, nome, linhas=None):
        if linhas is None:
            linhas = self.linhas
        with tempfile.TemporaryDirectory() as diretorio:
            with mock.patch(
                "experimentos.graficos._salvar_grafico",
                wraps=graficos._salvar_grafico,
            ) as salvar:
                caminho = funcao(linhas, diretorio)
                figura = salvar.call_args.args[0]

            self.assertEqual(caminho.name, nome)
            self.assertTrue(caminho.is_file())
            return figura

    def test_grafico_amostras_arestas_cria_png_e_tem_uma_linha(self):
        figura = self._inspecionar_grafico(
            grafico_amostras_arestas,
            "amostras_arestas.png",
        )
        ax = figura.axes[0]

        self.assertEqual(len(ax.lines), 1)
        self.assertEqual(ax.get_xticks().tolist(), [50, 100])
        self.assertEqual(ax.lines[0].get_xdata().tolist(), [50, 100])
        self.assertIsNone(ax.get_legend())

    def test_grafico_amostras_grau_medio_cria_png_e_ticks(self):
        figura = self._inspecionar_grafico(
            grafico_amostras_grau_medio,
            "amostras_grau_medio.png",
        )

        self.assertEqual(figura.axes[0].get_xticks().tolist(), [50, 100])
        self.assertEqual(len(figura.axes[0].lines), 1)

    def test_grafico_amostras_visitados_cria_png_com_tres_linhas(self):
        figura = self._inspecionar_grafico(
            grafico_amostras_visitados,
            "amostras_visitados.png",
        )
        ax = figura.axes[0]

        self.assertEqual(len(ax.lines), 3)
        self.assertEqual(ax.get_xticks().tolist(), [50, 100])
        self.assertEqual(
            [linha.get_label() for linha in ax.lines],
            ["BFS", "DFS", "Dijkstra"],
        )
        self.assertIsNotNone(ax.get_legend())

    def test_linhas_de_b_sao_ignoradas(self):
        apenas_b = [
            linha for linha in self.linhas
            if linha["experimento"] == "B"
        ]

        with tempfile.TemporaryDirectory() as diretorio:
            self.assertEqual(gerar_graficos_n(apenas_b, diretorio), [])
            self.assertEqual(list(Path(diretorio).iterdir()), [])

    def test_gerar_graficos_n_devolve_tres_caminhos(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminhos = gerar_graficos_n(self.linhas, diretorio)

            self.assertEqual(
                [caminho.name for caminho in caminhos],
                [
                    "amostras_arestas.png",
                    "amostras_grau_medio.png",
                    "amostras_visitados.png",
                ],
            )
            self.assertTrue(all(caminho.is_file() for caminho in caminhos))


class TestGraficosRestantes(unittest.TestCase):

    def setUp(self):
        self.linhas_a = [
            {
                "experimento": "A",
                "n": 50,
                "k": 5,
                "algoritmo": "BFS",
                "repeticoes": 5,
                "taxa_sucesso": 0.8,
                "vertices": 50.0,
                "arestas": 80.0,
                "grau_medio": 3.2,
                "tempo_construcao": 0.125,
                "vertices_visitados": 20.0,
                "tempo_busca": 0.012,
                "vertices_no_caminho": 8.0,
                "arestas_no_caminho": 7.0,
                "distancia_total": 12.5,
            },
            {
                "experimento": "A",
                "n": 50,
                "k": 5,
                "algoritmo": "DFS",
                "repeticoes": 5,
                "taxa_sucesso": 0.6,
                "vertices": 50.0,
                "arestas": 80.0,
                "grau_medio": 3.2,
                "tempo_construcao": 0.125,
                "vertices_visitados": 25.0,
                "tempo_busca": 0.02,
                "vertices_no_caminho": 10.0,
                "arestas_no_caminho": 9.0,
                "distancia_total": 15.0,
            },
            {
                "experimento": "A",
                "n": 50,
                "k": 5,
                "algoritmo": "Dijkstra",
                "repeticoes": 5,
                "taxa_sucesso": 0.0,
                "vertices": 50.0,
                "arestas": 80.0,
                "grau_medio": 3.2,
                "tempo_construcao": 0.125,
                "vertices_visitados": 50.0,
                "tempo_busca": 0.03,
                "vertices_no_caminho": None,
                "arestas_no_caminho": None,
                "distancia_total": None,
            },
            {
                "experimento": "A",
                "n": 100,
                "k": 5,
                "algoritmo": "BFS",
                "repeticoes": 5,
                "taxa_sucesso": 0.6,
                "vertices": 100.0,
                "arestas": 170.0,
                "grau_medio": 3.4,
                "tempo_construcao": 0.25,
                "vertices_visitados": 45.0,
                "tempo_busca": 0.025,
                "vertices_no_caminho": 12.0,
                "arestas_no_caminho": 11.0,
                "distancia_total": None,
            },
            {
                "experimento": "A",
                "n": 100,
                "k": 5,
                "algoritmo": "DFS",
                "repeticoes": 5,
                "taxa_sucesso": 0.8,
                "vertices": 100.0,
                "arestas": 170.0,
                "grau_medio": 3.4,
                "tempo_construcao": 0.25,
                "vertices_visitados": 37.0,
                "tempo_busca": 0.04,
                "vertices_no_caminho": 14.0,
                "arestas_no_caminho": 13.0,
                "distancia_total": 20.0,
            },
            {
                "experimento": "A",
                "n": 100,
                "k": 5,
                "algoritmo": "Dijkstra",
                "repeticoes": 5,
                "taxa_sucesso": 0.0,
                "vertices": 100.0,
                "arestas": 170.0,
                "grau_medio": 3.4,
                "tempo_construcao": 0.25,
                "vertices_visitados": 100.0,
                "tempo_busca": 0.05,
                "vertices_no_caminho": None,
                "arestas_no_caminho": None,
                "distancia_total": None,
            },
        ]
        self.linhas_b = [
            {
                "experimento": "B",
                "n": 100,
                "k": 2,
                "algoritmo": "BFS",
                "repeticoes": 5,
                "taxa_sucesso": 0.1,
                "vertices": 100.0,
                "arestas": 90.0,
                "grau_medio": 1.8,
                "tempo_construcao": 0.2,
                "vertices_visitados": 50.0,
                "tempo_busca": 0.03,
                "vertices_no_caminho": None,
                "arestas_no_caminho": None,
                "distancia_total": None,
            },
            {
                "experimento": "B",
                "n": 100,
                "k": 2,
                "algoritmo": "DFS",
                "repeticoes": 5,
                "taxa_sucesso": 0.3,
                "vertices": 100.0,
                "arestas": 90.0,
                "grau_medio": 1.8,
                "tempo_construcao": 0.2,
                "vertices_visitados": 50.0,
                "tempo_busca": 0.03,
                "vertices_no_caminho": 20.0,
                "arestas_no_caminho": 19.0,
                "distancia_total": 35.0,
            },
            {
                "experimento": "B",
                "n": 100,
                "k": 5,
                "algoritmo": "BFS",
                "repeticoes": 5,
                "taxa_sucesso": 0.7,
                "vertices": 100.0,
                "arestas": 170.0,
                "grau_medio": 3.4,
                "tempo_construcao": 0.2,
                "vertices_visitados": 45.0,
                "tempo_busca": 0.03,
                "vertices_no_caminho": 15.0,
                "arestas_no_caminho": 14.0,
                "distancia_total": 28.0,
            },
            {
                "experimento": "B",
                "n": 100,
                "k": 5,
                "algoritmo": "DFS",
                "repeticoes": 5,
                "taxa_sucesso": 0.9,
                "vertices": 100.0,
                "arestas": 170.0,
                "grau_medio": 3.4,
                "tempo_construcao": 0.2,
                "vertices_visitados": 45.0,
                "tempo_busca": 0.03,
                "vertices_no_caminho": 14.0,
                "arestas_no_caminho": 13.0,
                "distancia_total": 27.0,
            },
            {
                "experimento": "B",
                "n": 100,
                "k": 10,
                "algoritmo": "BFS",
                "repeticoes": 5,
                "taxa_sucesso": 0.8,
                "vertices": 100.0,
                "arestas": 360.0,
                "grau_medio": 7.2,
                "tempo_construcao": 0.2,
                "vertices_visitados": 25.0,
                "tempo_busca": 0.03,
                "vertices_no_caminho": 12.0,
                "arestas_no_caminho": 11.0,
                "distancia_total": 23.0,
            },
            {
                "experimento": "B",
                "n": 100,
                "k": 10,
                "algoritmo": "DFS",
                "repeticoes": 5,
                "taxa_sucesso": 0.8,
                "vertices": 100.0,
                "arestas": 360.0,
                "grau_medio": 7.2,
                "tempo_construcao": 0.2,
                "vertices_visitados": 25.0,
                "tempo_busca": 0.03,
                "vertices_no_caminho": 12.0,
                "arestas_no_caminho": 11.0,
                "distancia_total": 23.0,
            },
            {
                "experimento": "B",
                "n": 100,
                "k": 20,
                "algoritmo": "BFS",
                "repeticoes": 5,
                "taxa_sucesso": 1.0,
                "vertices": 100.0,
                "arestas": 930.0,
                "grau_medio": 18.6,
                "tempo_construcao": 0.2,
                "vertices_visitados": 12.0,
                "tempo_busca": 0.03,
                "vertices_no_caminho": 10.0,
                "arestas_no_caminho": 9.0,
                "distancia_total": 18.0,
            },
            {
                "experimento": "B",
                "n": 100,
                "k": 20,
                "algoritmo": "DFS",
                "repeticoes": 5,
                "taxa_sucesso": 1.0,
                "vertices": 100.0,
                "arestas": 930.0,
                "grau_medio": 18.6,
                "tempo_construcao": 0.2,
                "vertices_visitados": 12.0,
                "tempo_busca": 0.03,
                "vertices_no_caminho": 10.0,
                "arestas_no_caminho": 9.0,
                "distancia_total": 18.0,
            },
        ]
        self.linhas = self.linhas_a + self.linhas_b

    def tearDown(self):
        plt.close("all")

    def _inspecionar_grafico(self, funcao, nome, linhas):
        with tempfile.TemporaryDirectory() as diretorio:
            with mock.patch(
                "experimentos.graficos._salvar_grafico",
                wraps=graficos._salvar_grafico,
            ) as salvar:
                caminho = funcao(linhas, diretorio)
                figura = salvar.call_args.args[0]

            self.assertEqual(caminho.name, nome)
            self.assertTrue(caminho.is_file())
            return figura

    def test_distancia_ignora_none_e_nao_plota_algoritmo_sem_pontos(self):
        figura = self._inspecionar_grafico(
            grafico_amostras_distancia,
            "amostras_distancia.png",
            self.linhas,
        )
        ax = figura.axes[0]
        linhas_por_algoritmo = {
            linha.get_label(): linha
            for linha in ax.lines
        }

        self.assertEqual(set(linhas_por_algoritmo), {"BFS", "DFS"})
        self.assertEqual(
            linhas_por_algoritmo["BFS"].get_xdata().tolist(),
            [50],
        )
        self.assertEqual(
            linhas_por_algoritmo["DFS"].get_xdata().tolist(),
            [50, 100],
        )
        self.assertEqual(ax.get_xticks().tolist(), [50, 100])

    def test_distancia_todos_none_salva_png_com_mensagem(self):
        linhas = [
            dict(linha, distancia_total=None)
            for linha in self.linhas_a
        ]
        figura = self._inspecionar_grafico(
            grafico_amostras_distancia,
            "amostras_distancia.png",
            linhas,
        )
        ax = figura.axes[0]

        self.assertEqual(len(ax.lines), 0)
        self.assertEqual(
            [texto.get_text() for texto in ax.texts],
            ["Nenhum caminho encontrado"],
        )

    def test_tempos_sao_convertidos_para_milissegundos(self):
        figura_construcao = self._inspecionar_grafico(
            grafico_amostras_tempo_construcao,
            "amostras_tempo_construcao.png",
            self.linhas,
        )
        ax_construcao = figura_construcao.axes[0]
        self.assertEqual(
            ax_construcao.lines[0].get_ydata().tolist(),
            [125.0, 250.0],
        )
        self.assertIn("ms", ax_construcao.get_ylabel())

        figura_busca = self._inspecionar_grafico(
            grafico_amostras_tempo_busca,
            "amostras_tempo_busca.png",
            self.linhas,
        )
        ax_busca = figura_busca.axes[0]
        self.assertEqual(len(ax_busca.lines), 3)
        self.assertEqual(
            ax_busca.lines[0].get_ydata().tolist(),
            [12.0, 25.0],
        )
        self.assertIn("ms", ax_busca.get_ylabel())

    def test_grafico_k_cria_tres_paineis_com_ticks_e_taxa_media(self):
        figura = self._inspecionar_grafico(
            grafico_k_conectividade,
            "k_conectividade.png",
            self.linhas,
        )

        self.assertEqual(len(figura.axes), 3)
        for ax in figura.axes:
            self.assertEqual(ax.get_xticks().tolist(), [2, 5, 10, 20])
            self.assertEqual(len(ax.lines), 1)
        self.assertEqual(figura.axes[0].get_ylim(), (0.0, 1.05))
        self.assertAlmostEqual(
            figura.axes[0].lines[0].get_ydata()[0],
            0.2,
        )
        self.assertEqual(
            figura._suptitle.get_text(),
            "Influência de k na conectividade",
        )

    def test_experimentos_sao_filtrados_em_graficos_de_n_e_de_k(self):
        figura_n = self._inspecionar_grafico(
            grafico_amostras_arestas,
            "amostras_arestas.png",
            self.linhas_b,
        )
        self.assertEqual(len(figura_n.axes[0].lines), 1)
        self.assertEqual(figura_n.axes[0].lines[0].get_xdata().tolist(), [])

        figura_k = self._inspecionar_grafico(
            grafico_k_conectividade,
            "k_conectividade.png",
            self.linhas_a,
        )
        self.assertEqual(
            figura_k.axes[0].get_xticks().tolist(),
            [],
        )

    def test_gerar_graficos_restantes_separa_a_e_b(self):
        with tempfile.TemporaryDirectory() as diretorio:
            somente_a = gerar_graficos_restantes(self.linhas_a, diretorio)
            somente_b = gerar_graficos_restantes(self.linhas_b, diretorio)

            self.assertEqual(
                [caminho.name for caminho in somente_a],
                [
                    "amostras_distancia.png",
                    "amostras_tempo_construcao.png",
                    "amostras_tempo_busca.png",
                ],
            )
            self.assertEqual(
                [caminho.name for caminho in somente_b],
                ["k_conectividade.png"],
            )

    def test_gerar_todos_graficos_devolve_contagem_por_experimento(self):
        with tempfile.TemporaryDirectory() as diretorio:
            todos = gerar_todos_graficos(self.linhas, diretorio)
            somente_a = gerar_todos_graficos(self.linhas_a, diretorio)
            somente_b = gerar_todos_graficos(self.linhas_b, diretorio)
            vazio = gerar_todos_graficos([], diretorio)

            self.assertEqual(len(todos), 7)
            self.assertEqual(len(somente_a), 6)
            self.assertEqual(len(somente_b), 1)
            self.assertEqual([caminho.name for caminho in vazio], [])
            self.assertTrue(
                all(caminho.is_file() for caminho in todos)
            )


if __name__ == "__main__":
    unittest.main()
