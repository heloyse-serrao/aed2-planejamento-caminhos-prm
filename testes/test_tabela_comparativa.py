"""Testes das tabelas comparativas dos experimentos."""

import csv
import tempfile
import unittest
from pathlib import Path

from experimentos.tabela_comparativa import (
    CAMPOS_TABELA_SECAO17,
    agregar_registros,
    exportar_csv,
    gerar_tabelas,
    tabela_secao17,
)


class TestTabelaComparativa(unittest.TestCase):

    def setUp(self):
        self.registros = [
            {
                "experimento": "A",
                "n": 50,
                "k": 5,
                "repeticao": 0,
                "seed": 101,
                "algoritmo": "DFS",
                "vertices": 10,
                "arestas": 5,
                "grau_medio": 1.0,
                "tempo_construcao": 0.1,
                "encontrou_caminho": False,
                "vertices_visitados": 3,
                "vertices_no_caminho": 0,
                "arestas_no_caminho": 0,
                "distancia_total": None,
                "tempo_busca": 0.01,
            },
            {
                "experimento": "A",
                "n": 50,
                "k": 5,
                "repeticao": 0,
                "seed": 101,
                "algoritmo": "BFS",
                "vertices": 10,
                "arestas": 5,
                "grau_medio": 1.0,
                "tempo_construcao": 0.1,
                "encontrou_caminho": True,
                "vertices_visitados": 4,
                "vertices_no_caminho": 4,
                "arestas_no_caminho": 3,
                "distancia_total": 10.0,
                "tempo_busca": 0.01,
            },
            {
                "experimento": "A",
                "n": 100,
                "k": 5,
                "repeticao": 0,
                "seed": 101,
                "algoritmo": "BFS",
                "vertices": 20,
                "arestas": 10,
                "grau_medio": 1.0,
                "tempo_construcao": 0.2,
                "encontrou_caminho": True,
                "vertices_visitados": 8,
                "vertices_no_caminho": 5,
                "arestas_no_caminho": 4,
                "distancia_total": 20.0,
                "tempo_busca": 0.02,
            },
            {
                "experimento": "A",
                "n": 50,
                "k": 5,
                "repeticao": 1,
                "seed": 102,
                "algoritmo": "BFS",
                "vertices": 12,
                "arestas": 7,
                "grau_medio": 7 / 6,
                "tempo_construcao": 0.2,
                "encontrou_caminho": True,
                "vertices_visitados": 6,
                "vertices_no_caminho": 6,
                "arestas_no_caminho": 5,
                "distancia_total": 20.0,
                "tempo_busca": 0.03,
            },
            {
                "experimento": "A",
                "n": 50,
                "k": 5,
                "repeticao": 2,
                "seed": 103,
                "algoritmo": "BFS",
                "vertices": 14,
                "arestas": 9,
                "grau_medio": 9 / 7,
                "tempo_construcao": 0.3,
                "encontrou_caminho": False,
                "vertices_visitados": 8,
                "vertices_no_caminho": 0,
                "arestas_no_caminho": 0,
                "distancia_total": None,
                "tempo_busca": 0.05,
            },
            {
                "experimento": "A",
                "n": 50,
                "k": 5,
                "repeticao": 1,
                "seed": 102,
                "algoritmo": "DFS",
                "vertices": 12,
                "arestas": 7,
                "grau_medio": 7 / 6,
                "tempo_construcao": 0.1,
                "encontrou_caminho": False,
                "vertices_visitados": 5,
                "vertices_no_caminho": 0,
                "arestas_no_caminho": 0,
                "distancia_total": None,
                "tempo_busca": 0.02,
            },
            {
                "experimento": "A",
                "n": 50,
                "k": 5,
                "repeticao": 2,
                "seed": 103,
                "algoritmo": "DFS",
                "vertices": 14,
                "arestas": 9,
                "grau_medio": 9 / 7,
                "tempo_construcao": 0.3,
                "encontrou_caminho": False,
                "vertices_visitados": 7,
                "vertices_no_caminho": 0,
                "arestas_no_caminho": 0,
                "distancia_total": None,
                "tempo_busca": 0.03,
            },
            {
                "experimento": "A",
                "n": 50,
                "k": 5,
                "repeticao": 0,
                "seed": 101,
                "algoritmo": "Dijkstra",
                "vertices": 10,
                "arestas": 5,
                "grau_medio": 1.0,
                "tempo_construcao": 0.1,
                "encontrou_caminho": True,
                "vertices_visitados": 6,
                "vertices_no_caminho": 4,
                "arestas_no_caminho": 3,
                "distancia_total": 12.0,
                "tempo_busca": 0.02,
            },
            {
                "experimento": "A",
                "n": 50,
                "k": 5,
                "repeticao": 1,
                "seed": 102,
                "algoritmo": "Dijkstra",
                "vertices": 12,
                "arestas": 7,
                "grau_medio": 7 / 6,
                "tempo_construcao": 0.2,
                "encontrou_caminho": True,
                "vertices_visitados": 7,
                "vertices_no_caminho": 5,
                "arestas_no_caminho": 4,
                "distancia_total": 16.0,
                "tempo_busca": 0.03,
            },
            {
                "experimento": "A",
                "n": 50,
                "k": 5,
                "repeticao": 2,
                "seed": 103,
                "algoritmo": "Dijkstra",
                "vertices": 14,
                "arestas": 9,
                "grau_medio": 9 / 7,
                "tempo_construcao": 0.3,
                "encontrou_caminho": True,
                "vertices_visitados": 9,
                "vertices_no_caminho": 6,
                "arestas_no_caminho": 5,
                "distancia_total": 18.0,
                "tempo_busca": 0.04,
            },
            {
                "experimento": "B",
                "n": 100,
                "k": 2,
                "repeticao": 0,
                "seed": 101,
                "algoritmo": "BFS",
                "vertices": 20,
                "arestas": 10,
                "grau_medio": 1.0,
                "tempo_construcao": 0.2,
                "encontrou_caminho": True,
                "vertices_visitados": 8,
                "vertices_no_caminho": 5,
                "arestas_no_caminho": 4,
                "distancia_total": 20.0,
                "tempo_busca": 0.02,
            },
        ]

    def test_agregar_registros_calcula_medias_taxa_e_medias_de_caminho(self):
        agregados = agregar_registros(self.registros)
        bfs = next(
            linha
            for linha in agregados
            if linha["experimento"] == "A"
            and linha["n"] == 50
            and linha["algoritmo"] == "BFS"
        )

        self.assertEqual(bfs["repeticoes"], 3)
        self.assertAlmostEqual(bfs["taxa_sucesso"], 2 / 3)
        self.assertEqual(bfs["vertices"], 12)
        self.assertEqual(bfs["arestas"], 7)
        self.assertAlmostEqual(bfs["grau_medio"], (1 + 7 / 6 + 9 / 7) / 3)
        self.assertEqual(bfs["tempo_construcao"], 0.2)
        self.assertEqual(bfs["vertices_visitados"], 6)
        self.assertAlmostEqual(bfs["tempo_busca"], 0.03)
        self.assertEqual(bfs["vertices_no_caminho"], 5)
        self.assertEqual(bfs["arestas_no_caminho"], 4)
        self.assertEqual(bfs["distancia_total"], 15)

    def test_grupo_sem_caminhos_tem_medias_none(self):
        agregados = agregar_registros(self.registros)
        dfs = next(
            linha
            for linha in agregados
            if linha["experimento"] == "A"
            and linha["n"] == 50
            and linha["algoritmo"] == "DFS"
        )

        self.assertEqual(dfs["taxa_sucesso"], 0)
        self.assertIsNone(dfs["vertices_no_caminho"])
        self.assertIsNone(dfs["arestas_no_caminho"])
        self.assertIsNone(dfs["distancia_total"])

    def test_agregar_registros_ordena_por_experimento_n_k_e_algoritmo(self):
        agregados = agregar_registros(self.registros)

        self.assertEqual(
            [
                (linha["experimento"], linha["n"], linha["k"], linha["algoritmo"])
                for linha in agregados
            ],
            [
                ("A", 50, 5, "BFS"),
                ("A", 50, 5, "DFS"),
                ("A", 50, 5, "Dijkstra"),
                ("A", 100, 5, "BFS"),
                ("B", 100, 2, "BFS"),
            ],
        )

    def test_tabela_secao17_tem_colunas_e_valores_corretos(self):
        agregados = agregar_registros(self.registros)
        tabela = tabela_secao17(agregados)

        self.assertEqual(list(tabela[0].keys()), list(CAMPOS_TABELA_SECAO17))
        self.assertEqual([linha["N"] for linha in tabela], [50, 100])
        self.assertEqual(tabela[0]["Vertices"], 12)
        self.assertEqual(tabela[0]["Arestas"], 7)
        self.assertEqual(tabela[0]["BFS visit."], 6)
        self.assertEqual(tabela[0]["DFS visit."], 5)
        self.assertEqual(tabela[0]["Dijkstra visit."], 22 / 3)
        self.assertEqual(tabela[0]["Caminho BFS"], 5)
        self.assertIsNone(tabela[0]["Caminho DFS"])
        self.assertEqual(tabela[0]["Caminho Dijkstra"], 5)

    def test_exportar_csv_escreve_cabecalho_none_vazio_e_arredonda_float(self):
        linha = {"inteiro": 3, "ausente": None, "decimal": 1.23456789}

        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "subpasta" / "tabela.csv"
            caminho_retornado = exportar_csv([linha], caminho)

            self.assertEqual(caminho_retornado, caminho)
            with caminho.open(encoding="utf-8", newline="") as arquivo:
                leitor = csv.DictReader(arquivo)
                self.assertEqual(
                    leitor.fieldnames,
                    ["inteiro", "ausente", "decimal"],
                )
                registros = list(leitor)

        self.assertEqual(
            registros,
            [{"inteiro": "3", "ausente": "", "decimal": "1.234568"}],
        )

    def test_gerar_tabelas_cria_arquivos_e_pula_experimento_ausente(self):
        registros = [
            registro
            for registro in self.registros
            if registro["experimento"] in ("A", "B")
        ]

        with tempfile.TemporaryDirectory() as diretorio:
            pasta = Path(diretorio) / "tabelas"
            caminhos = gerar_tabelas(registros, pasta)

            self.assertEqual(
                {caminho.name for caminho in caminhos},
                {
                    "experimento_a.csv",
                    "experimento_b.csv",
                    "secao17_experimento_a.csv",
                },
            )
            self.assertTrue(all(caminho.is_file() for caminho in caminhos))

            somente_a = [
                registro
                for registro in registros
                if registro["experimento"] == "A"
            ]
            pasta_somente_a = Path(diretorio) / "somente_a"
            caminhos_somente_a = gerar_tabelas(somente_a, pasta_somente_a)

            self.assertEqual(
                {caminho.name for caminho in caminhos_somente_a},
                {"experimento_a.csv", "secao17_experimento_a.csv"},
            )
            self.assertFalse((pasta_somente_a / "experimento_b.csv").exists())


if __name__ == "__main__":
    unittest.main()
