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
        def registro(
            experimento="A",
            perfil="original",
            seed_mapa=101,
            n=50,
            k=5,
            algoritmo="BFS",
            repeticao=0,
            encontrou_caminho=True,
            vertices=10,
            arestas=4,
            grau_medio=0.8,
            tempo_construcao=0.1,
            vertices_visitados=4,
            vertices_no_caminho=4,
            arestas_no_caminho=3,
            distancia_total=10.0,
            tempo_busca=0.01,
            quantidade_obstaculos=None,
        ):
            if quantidade_obstaculos is None:
                quantidade_obstaculos = (
                    10 if perfil == "original" else 30
                )
            if not encontrou_caminho:
                vertices_no_caminho = 0
                arestas_no_caminho = 0
                distancia_total = None

            return {
                "experimento": experimento,
                "perfil": perfil,
                "seed_mapa": seed_mapa,
                "seed_prm": 101 + repeticao,
                "quantidade_obstaculos": quantidade_obstaculos,
                "n": n,
                "k": k,
                "repeticao": repeticao,
                "algoritmo": algoritmo,
                "vertices": vertices,
                "arestas": arestas,
                "grau_medio": grau_medio,
                "tempo_construcao": tempo_construcao,
                "encontrou_caminho": encontrou_caminho,
                "vertices_visitados": vertices_visitados,
                "vertices_no_caminho": vertices_no_caminho,
                "arestas_no_caminho": arestas_no_caminho,
                "distancia_total": distancia_total,
                "tempo_busca": tempo_busca,
            }

        self.registros = [
            registro(),
            registro(
                seed_mapa=101,
                repeticao=1,
                encontrou_caminho=False,
                vertices=12,
                arestas=6,
                grau_medio=1.0,
                tempo_construcao=0.3,
                vertices_visitados=6,
                tempo_busca=0.03,
            ),
            registro(
                seed_mapa=202,
                vertices=20,
                arestas=10,
                grau_medio=1.0,
                tempo_construcao=0.5,
                vertices_visitados=8,
                vertices_no_caminho=6,
                arestas_no_caminho=5,
                distancia_total=20.0,
                tempo_busca=0.05,
            ),
            registro(
                seed_mapa=101,
                algoritmo="DFS",
                encontrou_caminho=False,
                vertices_visitados=5,
            ),
            registro(
                perfil="experimental",
                seed_mapa=303,
                vertices=30,
                arestas=16,
                grau_medio=16 / 15,
                vertices_visitados=12,
                vertices_no_caminho=7,
                arestas_no_caminho=6,
                distancia_total=15.0,
            ),
            registro(
                experimento="B",
                seed_mapa=101,
                n=100,
                k=2,
                vertices=102,
                arestas=70,
                grau_medio=70 / 51,
            ),
            registro(
                experimento="B",
                perfil="experimental",
                seed_mapa=303,
                n=100,
                k=2,
                vertices=102,
                arestas=50,
                grau_medio=50 / 51,
                encontrou_caminho=False,
            ),
        ]

    def test_nivel_ambiente_separa_seeds_de_mapa(self):
        agregados = agregar_registros(self.registros, nivel="ambiente")
        bfs = [
            linha
            for linha in agregados
            if linha["experimento"] == "A"
            and linha["perfil"] == "original"
            and linha["n"] == 50
            and linha["algoritmo"] == "BFS"
        ]

        self.assertEqual(len(bfs), 2)
        por_seed = {linha["seed_mapa"]: linha for linha in bfs}
        self.assertEqual(set(por_seed), {101, 202})
        self.assertEqual(por_seed[101]["repeticoes"], 2)
        self.assertEqual(por_seed[101]["taxa_sucesso"], 0.5)
        self.assertEqual(por_seed[202]["repeticoes"], 1)
        self.assertEqual(por_seed[202]["taxa_sucesso"], 1.0)
        self.assertNotIn("ambientes", por_seed[101])

    def test_nivel_perfil_agrega_seeds_sem_misturar_perfis(self):
        agregados = agregar_registros(self.registros, nivel="perfil")
        bfs_por_perfil = {
            linha["perfil"]: linha
            for linha in agregados
            if linha["experimento"] == "A"
            and linha["n"] == 50
            and linha["algoritmo"] == "BFS"
        }

        original = bfs_por_perfil["original"]
        experimental = bfs_por_perfil["experimental"]
        self.assertEqual(len(bfs_por_perfil), 2)
        self.assertIsNone(original["seed_mapa"])
        self.assertEqual(original["ambientes"], 2)
        self.assertEqual(original["repeticoes"], 3)
        self.assertAlmostEqual(original["taxa_sucesso"], 2 / 3)
        self.assertEqual(original["vertices"], 14)
        self.assertAlmostEqual(original["arestas"], 20 / 3)
        self.assertEqual(original["vertices_no_caminho"], 5)
        self.assertEqual(original["arestas_no_caminho"], 4)
        self.assertEqual(original["distancia_total"], 15)
        self.assertEqual(experimental["ambientes"], 1)
        self.assertEqual(experimental["repeticoes"], 1)
        self.assertEqual(experimental["vertices"], 30)

    def test_medias_de_caminho_ignoram_falhas_e_sem_sucesso_sao_none(self):
        agregados = agregar_registros(self.registros, nivel="perfil")
        bfs = next(
            linha for linha in agregados
            if linha["experimento"] == "A"
            and linha["perfil"] == "original"
            and linha["algoritmo"] == "BFS"
        )
        dfs = next(
            linha for linha in agregados
            if linha["experimento"] == "A"
            and linha["perfil"] == "original"
            and linha["algoritmo"] == "DFS"
        )

        self.assertEqual(bfs["vertices_no_caminho"], 5)
        self.assertEqual(bfs["arestas_no_caminho"], 4)
        self.assertEqual(bfs["distancia_total"], 15)
        self.assertEqual(dfs["taxa_sucesso"], 0)
        self.assertIsNone(dfs["vertices_no_caminho"])
        self.assertIsNone(dfs["arestas_no_caminho"])
        self.assertIsNone(dfs["distancia_total"])

    def test_agregados_sao_ordenados_por_experimento_perfil_seed_config(self):
        agregados = agregar_registros(self.registros, nivel="ambiente")

        self.assertEqual(
            [
                (
                    linha["experimento"],
                    linha["perfil"],
                    linha["seed_mapa"],
                    linha["n"],
                    linha["k"],
                    linha["algoritmo"],
                )
                for linha in agregados
            ],
            [
                ("A", "original", 101, 50, 5, "BFS"),
                ("A", "original", 101, 50, 5, "DFS"),
                ("A", "original", 202, 50, 5, "BFS"),
                ("A", "experimental", 303, 50, 5, "BFS"),
                ("B", "original", 101, 100, 2, "BFS"),
                ("B", "experimental", 303, 100, 2, "BFS"),
            ],
        )

    def test_tabela_secao17_exige_perfil_e_filtra_seed(self):
        agregados = agregar_registros(self.registros, nivel="ambiente")

        with self.assertRaises(ValueError):
            tabela_secao17(agregados)

        tabela_seed = tabela_secao17(
            agregados,
            perfil="original",
            seed_mapa=101,
        )
        self.assertEqual(
            list(tabela_seed[0].keys()),
            list(CAMPOS_TABELA_SECAO17),
        )
        self.assertEqual(len(tabela_seed), 1)
        self.assertEqual(tabela_seed[0]["N"], 50)
        self.assertEqual(tabela_seed[0]["Vertices"], 11)
        self.assertEqual(tabela_seed[0]["BFS visit."], 5)

        agregados_perfil = agregar_registros(
            self.registros,
            nivel="perfil",
        )
        tabela_perfil = tabela_secao17(
            agregados_perfil,
            perfil="original",
        )
        self.assertEqual(len(tabela_perfil), 1)
        self.assertEqual(tabela_perfil[0]["Vertices"], 14)

    def test_exportar_csv_mantem_cabecalho_none_vazio_e_arredonda_float(self):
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

    def test_gerar_tabelas_exporta_nomes_hierarquicos_e_csv_bruto_completo(self):
        with tempfile.TemporaryDirectory() as diretorio:
            pasta = Path(diretorio) / "tabelas"
            caminhos = gerar_tabelas(self.registros, pasta)
            caminhos_relativos = {
                caminho.relative_to(pasta).as_posix()
                for caminho in caminhos
            }

            self.assertEqual(
                caminhos_relativos,
                {
                    "registros_experimentos.csv",
                    "ambientes/experimento_a_original_seed101.csv",
                    "ambientes/experimento_a_original_seed202.csv",
                    "ambientes/experimento_a_experimental_seed303.csv",
                    "ambientes/experimento_b_original_seed101.csv",
                    "ambientes/experimento_b_experimental_seed303.csv",
                    "perfis/experimento_a_original.csv",
                    "perfis/experimento_a_experimental.csv",
                    "perfis/experimento_b_original.csv",
                    "perfis/experimento_b_experimental.csv",
                    "secao17/secao17_experimento_a_original_seed101.csv",
                    "secao17/secao17_experimento_a_original_seed202.csv",
                    "secao17/secao17_experimento_a_experimental_seed303.csv",
                    "secao17/secao17_experimento_a_original.csv",
                    "secao17/secao17_experimento_a_experimental.csv",
                },
            )

            caminho_bruto = pasta / "registros_experimentos.csv"
            with caminho_bruto.open(encoding="utf-8", newline="") as arquivo:
                leitor = csv.DictReader(arquivo)
                linhas = list(leitor)

            self.assertEqual(
                leitor.fieldnames,
                list(self.registros[0].keys()),
            )
            self.assertEqual(len(linhas), len(self.registros))
            self.assertEqual(
                linhas[1]["distancia_total"],
                "",
            )
            for campo, valor in self.registros[0].items():
                self.assertEqual(linhas[0][campo], str(valor))

    def test_gerar_tabelas_ignora_experimento_ausente_e_lista_vazia(self):
        somente_a = [
            registro
            for registro in self.registros
            if registro["experimento"] == "A"
        ]
        with tempfile.TemporaryDirectory() as diretorio:
            pasta = Path(diretorio) / "somente_a"
            caminhos = gerar_tabelas(somente_a, pasta)
            self.assertFalse(
                any(
                    caminho.as_posix().startswith(
                        (pasta / "ambientes" / "experimento_b").as_posix()
                    )
                    for caminho in caminhos
                )
            )
            self.assertFalse(
                (pasta / "perfis" / "experimento_b_original.csv").exists()
            )
            self.assertEqual(
                gerar_tabelas([], Path(diretorio) / "vazio"),
                [],
            )


if __name__ == "__main__":
    unittest.main()
