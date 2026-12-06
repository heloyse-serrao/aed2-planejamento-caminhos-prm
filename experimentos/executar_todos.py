"""Executa os experimentos A e B e exporta tabelas e gráficos."""

import math
from collections import defaultdict
from pathlib import Path
from time import perf_counter

import config
from backend.buscas.bfs import bfs
from backend.buscas.dfs import dfs
from backend.buscas.dijkstra import dijkstra
from backend.prm import construir_prm
from experimentos.experimentos import (
    executar_experimento_a,
    executar_experimento_b,
    gerar_ambientes,
)
from experimentos.graficos import gerar_todos_graficos
from experimentos.tabela_comparativa import (
    agregar_registros,
    gerar_tabelas,
)


def _verificar_registros(registros, nomes_algoritmos):
    grupos = defaultdict(list)
    chaves_configuracao = (
        "experimento",
        "perfil",
        "seed_mapa",
        "n",
        "k",
        "repeticao",
    )
    for registro in registros:
        chave = tuple(registro[campo] for campo in chaves_configuracao)
        grupos[chave].append(registro)

    alertas = []
    for chave, linhas in grupos.items():
        por_algoritmo = {
            linha["algoritmo"]: linha
            for linha in linhas
        }
        contexto = (
            f"configuração={chave}"
        )
        ausentes = set(nomes_algoritmos) - set(por_algoritmo)
        if ausentes or len(linhas) != len(nomes_algoritmos):
            alertas.append(
                f"{contexto}: resultados ausentes ou duplicados "
                f"({sorted(ausentes)})"
            )
            continue

        encontrou = {
            nome: por_algoritmo[nome]["encontrou_caminho"]
            for nome in nomes_algoritmos
        }
        if len(set(encontrou.values())) != 1:
            alertas.append(
                f"{contexto}: encontrou_caminho diverge: {encontrou}"
            )

        arestas = {
            nome: por_algoritmo[nome]["arestas_no_caminho"]
            for nome in nomes_algoritmos
        }
        if any(valor is None for valor in arestas.values()):
            alertas.append(
                f"{contexto}: arestas_no_caminho ausente: {arestas}"
            )
        elif any(
            arestas["BFS"] > arestas[nome]
            for nome in ("DFS", "Dijkstra")
        ):
            alertas.append(
                f"{contexto}: BFS usa mais arestas: {arestas}"
            )

        if all(encontrou.values()):
            distancias = {
                nome: por_algoritmo[nome]["distancia_total"]
                for nome in nomes_algoritmos
            }
            if any(valor is None for valor in distancias.values()):
                alertas.append(
                    f"{contexto}: distância ausente com caminho encontrado: "
                    f"{distancias}"
                )
            else:
                for nome in ("BFS", "DFS"):
                    if (
                        distancias["Dijkstra"]
                        > distancias[nome] + 1e-9
                        and not math.isclose(
                            distancias["Dijkstra"],
                            distancias[nome],
                            rel_tol=0.0,
                            abs_tol=1e-9,
                        )
                    ):
                        alertas.append(
                            f"{contexto}: Dijkstra excede {nome}: "
                            f"{distancias}"
                        )

    return alertas


def principal(pasta_saida="resultados", ambientes=None, repeticoes=None):
    """Executa A e B, exporta seus resultados e imprime um resumo."""
    inicio_total = perf_counter()
    ambientes = (
        gerar_ambientes()
        if ambientes is None
        else list(ambientes)
    )
    repeticoes_ativas = (
        config.REPETICOES_EXPERIMENTOS
        if repeticoes is None
        else repeticoes
    )
    if (
        isinstance(repeticoes_ativas, bool)
        or not isinstance(repeticoes_ativas, int)
        or repeticoes_ativas < 1
    ):
        raise ValueError("repeticoes deve ser um inteiro positivo.")

    buscas = {
        "BFS": bfs,
        "DFS": dfs,
        "Dijkstra": dijkstra,
    }
    repeticoes_originais = config.REPETICOES_EXPERIMENTOS
    config.REPETICOES_EXPERIMENTOS = repeticoes_ativas
    try:
        registros = executar_experimento_a(
            ambientes,
            construir_prm,
            buscas,
        )
        registros.extend(
            executar_experimento_b(
                ambientes,
                construir_prm,
                buscas,
            )
        )
    finally:
        config.REPETICOES_EXPERIMENTOS = repeticoes_originais

    linhas_ambiente = agregar_registros(registros, nivel="ambiente")
    linhas_perfil = agregar_registros(registros, nivel="perfil")

    pasta_saida = Path(pasta_saida)
    pasta_tabelas = pasta_saida / "tabelas"
    pasta_graficos = pasta_saida / "graficos"
    pasta_tabelas.mkdir(parents=True, exist_ok=True)
    pasta_graficos.mkdir(parents=True, exist_ok=True)
    gerar_tabelas(registros, pasta=pasta_tabelas)
    gerar_todos_graficos(
        linhas_perfil,
        linhas_ambiente=linhas_ambiente,
        pasta=pasta_graficos,
    )

    numero_configuracoes = (
        len(config.AMOSTRAS_EXPERIMENTOS)
        + len(config.K_EXPERIMENTOS)
    )
    total_esperado = (
        len(ambientes)
        * numero_configuracoes
        * repeticoes_ativas
        * len(buscas)
    )
    alertas = _verificar_registros(registros, tuple(buscas))

    sucessos_por_perfil_n = defaultdict(lambda: [0, 0])
    for registro in registros:
        if registro["experimento"] != "A":
            continue
        chave = (registro["perfil"], registro["n"])
        sucessos_por_perfil_n[chave][0] += 1
        sucessos_por_perfil_n[chave][1] += int(
            registro["encontrou_caminho"]
        )

    print("RESUMO DOS EXPERIMENTOS")
    print(
        f"Total de registros: {len(registros)} "
        f"(esperado {total_esperado})"
    )
    print(f"Ambientes: {len(ambientes)}")
    print(f"Linhas agregadas por ambiente: {len(linhas_ambiente)}")
    print(f"Linhas agregadas por perfil: {len(linhas_perfil)}")
    print("Taxa de sucesso por perfil e N (experimento A):")
    for (perfil, n), (total, sucessos) in sorted(
        sucessos_por_perfil_n.items()
    ):
        taxa = sucessos / total if total else 0.0
        print(
            f"  {perfil}, N={n}: {taxa:.3f} "
            f"({sucessos}/{total})"
        )
    if alertas:
        for alerta in alertas:
            print(f"ALERTA: {alerta}")
    else:
        print("ALERTAS: nenhuma")
    print(f"Tempo total: {perf_counter() - inicio_total:.2f} s")

    return {
        "registros": registros,
        "linhas_ambiente": linhas_ambiente,
        "linhas_perfil": linhas_perfil,
        "alertas": alertas,
    }


if __name__ == "__main__":
    principal()
