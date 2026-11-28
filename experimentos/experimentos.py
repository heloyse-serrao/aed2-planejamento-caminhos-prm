"""Execução de uma configuração de experimento.

Cada registro retornado contém: experimento, n, k, repeticao, seed,
algoritmo, vertices, arestas, grau_medio, tempo_construcao,
encontrou_caminho, vertices_visitados, vertices_no_caminho,
arestas_no_caminho, distancia_total e tempo_busca. Quando não há caminho,
encontrou_caminho é False, as contagens do caminho são zero e
distancia_total é None.
"""

from time import perf_counter

import config


def executar_configuracao(
    experimento,
    n,
    k,
    repeticao,
    mapa,
    construir_prm,
    buscas,
):
    """Constrói um PRM e executa as buscas sobre o mesmo grafo."""
    seed = config.SEED + repeticao

    inicio_construcao = perf_counter()
    grafo = construir_prm(mapa, n, k, seed)
    tempo_construcao = perf_counter() - inicio_construcao

    registros = []
    for algoritmo, busca in buscas.items():
        resultado = busca(grafo)
        encontrou_caminho = resultado["encontrou_caminho"]

        registros.append(
            {
                "experimento": experimento,
                "n": n,
                "k": k,
                "repeticao": repeticao,
                "seed": seed,
                "algoritmo": algoritmo,
                "vertices": grafo.quantidade_vertices(),
                "arestas": grafo.quantidade_arestas(),
                "grau_medio": grafo.grau_medio(),
                "tempo_construcao": tempo_construcao,
                "encontrou_caminho": encontrou_caminho,
                "vertices_visitados": resultado["vertices_visitados"],
                "vertices_no_caminho": (
                    resultado["vertices_no_caminho"]
                    if encontrou_caminho
                    else 0
                ),
                "arestas_no_caminho": (
                    resultado["arestas_no_caminho"]
                    if encontrou_caminho
                    else 0
                ),
                "distancia_total": (
                    resultado["distancia_total"]
                    if encontrou_caminho
                    else None
                ),
                "tempo_busca": resultado["tempo_execucao"],
            }
        )

    return registros


def executar_experimento_a(mapa, construir_prm, buscas):
    """Executa as configurações de amostras previstas para o experimento A."""
    registros = []
    for n in config.AMOSTRAS_EXPERIMENTOS:
        for repeticao in range(config.REPETICOES_EXPERIMENTOS):
            registros.extend(
                executar_configuracao(
                    "A",
                    n,
                    config.K_VIZINHOS,
                    repeticao,
                    mapa,
                    construir_prm,
                    buscas,
                )
            )

    return registros


def executar_experimento_b(mapa, construir_prm, buscas):
    """Executa as configurações de vizinhos previstas para o experimento B."""
    registros = []
    for k in config.K_EXPERIMENTOS:
        for repeticao in range(config.REPETICOES_EXPERIMENTOS):
            registros.extend(
                executar_configuracao(
                    "B",
                    config.NUMERO_AMOSTRAS,
                    k,
                    repeticao,
                    mapa,
                    construir_prm,
                    buscas,
                )
            )

    return registros
