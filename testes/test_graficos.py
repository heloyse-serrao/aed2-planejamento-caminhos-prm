"""Testes dos gráficos experimentais por perfil e ambiente."""

import tempfile
import unittest
from pathlib import Path
from unittest import mock

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

import experimentos.graficos as graficos
from experimentos.graficos import (
    grafico_amostras_arestas,
    grafico_amostras_distancia,
    grafico_amostras_grau_medio,
    grafico_amostras_tempo_busca,
    grafico_amostras_tempo_construcao,
    grafico_amostras_visitados,
    grafico_comparacao_perfis,
    grafico_k_conectividade,
    gerar_todos_graficos,
)


ALGORITMOS = ("BFS", "DFS", "Dijkstra")


def criar_linha(experimento, perfil, seed_mapa, eixo, algoritmo, deslocamento=0):
    """Cria uma linha agregada fictícia para os testes."""
    if experimento == "A":
        n = eixo
        k = 5
        arestas = n * 1.6 + deslocamento
        grau_medio = 3.2 + n / 500 + deslocamento / 100
        vertices_visitados = n / 2 + ALGORITMOS.index(algoritmo)
        tempo_construcao = n / 400
        tempo_busca = (n / 1000) + ALGORITMOS.index(algoritmo) / 100
        distancia = None if algoritmo == "Dijkstra" or n == 50 else n / 4
        taxa_sucesso = (
            0.4
            + ALGORITMOS.index(algoritmo) / 10
            + (0.3 if perfil == "experimental" else 0)
        )
    else:
        n = 100
        k = eixo
        arestas = k * 20 + deslocamento
        grau_medio = k * 0.4 + deslocamento / 100
        vertices_visitados = 30 + ALGORITMOS.index(algoritmo)
        tempo_construcao = 0.2
        tempo_busca = 0.02 + ALGORITMOS.index(algoritmo) / 100
        distancia = 25.0
        taxa_sucesso = (
            0.2
            + k / 100
            + ALGORITMOS.index(algoritmo) / 10
            + (0.3 if perfil == "experimental" else 0)
        )

    return {
        "experimento": experimento,
        "perfil": perfil,
        "seed_mapa": seed_mapa,
        "ambientes": 2 if seed_mapa is None else None,
        "quantidade_obstaculos": 10,
        "n": n,
        "k": k,
        "algoritmo": algoritmo,
        "repeticoes": 5,
        "taxa_sucesso": taxa_sucesso,
        "vertices": float(n),
        "arestas": arestas,
        "grau_medio": grau_medio,
        "tempo_construcao": tempo_construcao,
        "vertices_visitados": vertices_visitados,
        "tempo_busca": tempo_busca,
        "vertices_no_caminho": None if distancia is None else 10.0,
        "arestas_no_caminho": None if distancia is None else 9.0,
        "distancia_total": distancia,
    }


def criar_linhas(perfil, seed_mapa=None, deslocamento=0):
    linhas = []
    for n in (50, 100):
        for algoritmo in ALGORITMOS:
            linhas.append(
                criar_linha(
                    "A",
                    perfil,
                    seed_mapa,
                    n,
                    algoritmo,
                    deslocamento,
                )
            )
    for k in (2, 5):
        for algoritmo in ("BFS", "DFS"):
            linhas.append(
                criar_linha(
                    "B",
                    perfil,
                    seed_mapa,
                    k,
                    algoritmo,
                    deslocamento,
                )
            )
    return linhas


class TestGraficosPorPerfilEAmbiente(unittest.TestCase):

    def setUp(self):
        self.linhas_perfil = (
            criar_linhas("original")
            + criar_linhas("experimental", deslocamento=500)
        )
        self.linhas_ambiente = (
            criar_linhas("original", 101, 100)
            + criar_linhas("original", 202, 200)
            + criar_linhas("experimental", 101, 300)
            + criar_linhas("experimental", 202, 400)
        )
        self.linhas = self.linhas_perfil + self.linhas_ambiente

    def tearDown(self):
        plt.close("all")

    def _inspecionar(
        self,
        funcao,
        nome,
        linhas=None,
        perfil="original",
        seed_mapa=None,
    ):
        if linhas is None:
            linhas = self.linhas
        with tempfile.TemporaryDirectory() as diretorio:
            with mock.patch(
                "experimentos.graficos._salvar_grafico",
                wraps=graficos._salvar_grafico,
            ) as salvar:
                caminho = funcao(
                    linhas,
                    perfil,
                    seed_mapa,
                    diretorio,
                )
                figura = salvar.call_args.args[0]
            self.assertEqual(caminho.name, nome)
            self.assertTrue(caminho.is_file())
            return figura

    def test_graficos_a_filtram_perfil_e_nivel(self):
        figura = self._inspecionar(
            grafico_amostras_arestas,
            "amostras_arestas_original.png",
        )
        linha = figura.axes[0].lines[0]
        self.assertEqual(linha.get_xdata().tolist(), [50, 100])
        self.assertEqual(linha.get_ydata().tolist(), [80.0, 160.0])

        figura_ambiente = self._inspecionar(
            grafico_amostras_arestas,
            "amostras_arestas_original_seed101.png",
            perfil="original",
            seed_mapa=101,
        )
        self.assertEqual(
            figura_ambiente.axes[0].lines[0].get_ydata().tolist(),
            [180.0, 260.0],
        )
        self.assertIn("Perfil original, seed 101", figura_ambiente.axes[0].get_title())

    def test_graficos_b_filtram_perfil_e_nivel(self):
        figura = self._inspecionar(
            grafico_k_conectividade,
            "k_conectividade_original.png",
        )
        self.assertEqual(
            figura.axes[0].lines[0].get_xdata().tolist(),
            [2, 5],
        )
        self.assertEqual(figura.axes[0].get_xticks().tolist(), [2, 5])
        self.assertAlmostEqual(
            figura.axes[0].lines[0].get_ydata()[0],
            0.27,
        )
        self.assertIn("Perfil original", figura._suptitle.get_text())

    def test_funcoes_de_grafico_criam_pngs_com_perfil(self):
        casos = (
            (grafico_amostras_grau_medio, "amostras_grau_medio"),
            (grafico_amostras_visitados, "amostras_visitados"),
            (grafico_amostras_distancia, "amostras_distancia"),
            (
                grafico_amostras_tempo_construcao,
                "amostras_tempo_construcao",
            ),
            (grafico_amostras_tempo_busca, "amostras_tempo_busca"),
        )
        for funcao, nome in casos:
            with self.subTest(nome=nome):
                figura = self._inspecionar(
                    funcao,
                    f"{nome}_original.png",
                )
                self.assertIn("Perfil original", figura.axes[0].get_title())

    def test_tempo_continua_em_milissegundos(self):
        figura_construcao = self._inspecionar(
            grafico_amostras_tempo_construcao,
            "amostras_tempo_construcao_original.png",
        )
        self.assertEqual(
            figura_construcao.axes[0].lines[0].get_ydata().tolist(),
            [125.0, 250.0],
        )
        self.assertIn("ms", figura_construcao.axes[0].get_ylabel())

        figura_busca = self._inspecionar(
            grafico_amostras_tempo_busca,
            "amostras_tempo_busca_original.png",
        )
        self.assertEqual(
            figura_busca.axes[0].lines[0].get_ydata().tolist(),
            [50.0, 100.0],
        )
        self.assertIn("ms", figura_busca.axes[0].get_ylabel())

    def test_tempo_construcao_diferente_entre_algoritmos_nao_falha(self):
        linhas = [dict(linha) for linha in self.linhas_perfil]
        bfs = next(
            linha
            for linha in linhas
            if linha["experimento"] == "A"
            and linha["perfil"] == "original"
            and linha["n"] == 50
            and linha["algoritmo"] == "BFS"
        )
        bfs["tempo_construcao"] = 0.5

        figura = self._inspecionar(
            grafico_amostras_tempo_construcao,
            "amostras_tempo_construcao_original.png",
            linhas,
        )
        self.assertAlmostEqual(
            figura.axes[0].lines[0].get_ydata()[0],
            (0.5 + 0.125 + 0.125) / 3 * 1000,
        )

    def test_arestas_diferentes_entre_algoritmos_falham(self):
        linhas = [dict(linha) for linha in self.linhas_perfil]
        bfs = next(
            linha
            for linha in linhas
            if linha["experimento"] == "A"
            and linha["perfil"] == "original"
            and linha["n"] == 50
            and linha["algoritmo"] == "BFS"
        )
        bfs["arestas"] += 0.01

        with tempfile.TemporaryDirectory() as diretorio:
            with self.assertRaises(ValueError):
                grafico_amostras_arestas(
                    linhas,
                    "original",
                    pasta=diretorio,
                )

    def test_distancia_none_nao_e_plotada(self):
        figura = self._inspecionar(
            grafico_amostras_distancia,
            "amostras_distancia_original.png",
        )
        linhas_por_algoritmo = {
            linha.get_label(): linha
            for linha in figura.axes[0].lines
        }
        self.assertEqual(set(linhas_por_algoritmo), {"BFS", "DFS"})
        self.assertEqual(
            linhas_por_algoritmo["BFS"].get_xdata().tolist(),
            [100],
        )
        self.assertEqual(
            linhas_por_algoritmo["DFS"].get_xdata().tolist(),
            [100],
        )

    def test_duplicata_por_eixo_e_algoritmo_levanta_value_error(self):
        duplicadas = list(self.linhas_perfil)
        duplicadas.append(dict(duplicadas[0]))
        with tempfile.TemporaryDirectory() as diretorio:
            with self.assertRaises(ValueError):
                grafico_amostras_visitados(
                    duplicadas,
                    "original",
                    pasta=diretorio,
                )

    def test_duplicata_no_experimento_b_levanta_value_error(self):
        linhas_b = [
            linha
            for linha in self.linhas_perfil
            if linha["experimento"] == "B"
            and linha["perfil"] == "original"
        ]
        linhas_b.append(dict(linhas_b[0]))
        with tempfile.TemporaryDirectory() as diretorio:
            with self.assertRaises(ValueError):
                grafico_k_conectividade(
                    linhas_b,
                    "original",
                    pasta=diretorio,
                )

    def test_perfil_inexistente_levanta_value_error(self):
        with tempfile.TemporaryDirectory() as diretorio:
            with self.assertRaises(ValueError):
                grafico_amostras_arestas(
                    self.linhas,
                    "ausente",
                    pasta=diretorio,
                )

    def test_comparacao_de_perfis_gera_dois_graficos(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminhos = grafico_comparacao_perfis(
                self.linhas,
                diretorio,
            )
            self.assertEqual(
                [caminho.name for caminho in caminhos],
                [
                    "comparacao_perfis_n.png",
                    "comparacao_perfis_k.png",
                ],
            )
            self.assertTrue(all(caminho.is_file() for caminho in caminhos))

    def test_um_perfil_nao_gera_comparacao(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminhos = grafico_comparacao_perfis(
                criar_linhas("original"),
                diretorio,
            )
            self.assertEqual(caminhos, [])
            self.assertEqual(list(Path(diretorio).iterdir()), [])

    def test_gerar_todos_cria_subpastas_e_caminhos_esperados(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminhos = gerar_todos_graficos(
                self.linhas_perfil,
                self.linhas_ambiente,
                diretorio,
            )
            raiz = Path(diretorio)
            self.assertTrue((raiz / "perfis").is_dir())
            self.assertTrue((raiz / "ambientes").is_dir())
            self.assertTrue((raiz / "perfis" / "original").is_dir())
            self.assertTrue(
                (raiz / "ambientes" / "original_seed101").is_dir()
            )
            self.assertEqual(len(caminhos), 44)
            self.assertTrue(all(caminho.is_file() for caminho in caminhos))

    def test_sem_linhas_ambiente_nao_cria_subpasta(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminhos = gerar_todos_graficos(
                self.linhas_perfil,
                pasta=diretorio,
            )
            self.assertEqual(len(caminhos), 16)
            self.assertTrue((Path(diretorio) / "perfis").is_dir())
            self.assertFalse((Path(diretorio) / "ambientes").exists())

    def test_um_perfil_nao_gera_comparacoes_no_fluxo_completo(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminhos = gerar_todos_graficos(
                criar_linhas("original"),
                pasta=diretorio,
            )
            self.assertEqual(len(caminhos), 7)
            self.assertFalse(
                any(caminho.name.startswith("comparacao_") for caminho in caminhos)
            )


if __name__ == "__main__":
    unittest.main()
