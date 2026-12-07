"""Execução de uma configuração de experimento.

Cada registro retornado contém: experimento, n, k, repeticao, seed,
algoritmo, vertices, arestas, grau_medio, tempo_construcao,
encontrou_caminho, vertices_visitados, vertices_no_caminho,
arestas_no_caminho, distancia_total, tempo_busca, perfil, seed_mapa,
seed_prm e quantidade_obstaculos. Quando não há caminho,
encontrou_caminho é False, as contagens do caminho são zero e
distancia_total é None.
"""

from time import perf_counter

import config
from backend.mapa import gerar_mapa


def parametros_perfil(perfil):
    """Retorna os parâmetros de obstáculos definidos para um perfil."""
    if perfil == "original":
        sufixo = ""
    elif perfil == "experimental":
        sufixo = "_EXPERIMENTAL"
    else:
        raise ValueError(f"Perfil desconhecido: {perfil}")

    return {
        "quantidade": getattr(config, f"QUANTIDADE_OBSTACULOS{sufixo}"),
        "largura_min": getattr(config, f"LARGURA_MIN_OBSTACULO{sufixo}"),
        "largura_max": getattr(config, f"LARGURA_MAX_OBSTACULO{sufixo}"),
        "altura_min": getattr(config, f"ALTURA_MIN_OBSTACULO{sufixo}"),
        "altura_max": getattr(config, f"ALTURA_MAX_OBSTACULO{sufixo}"),
    }


def gerar_ambientes(
    perfis=("original", "experimental"),
    seeds=config.SEEDS_MAPAS_EXPERIMENTOS,
):
    """Gera um mapa para cada combinação de perfil e seed."""
    return [
        {
            "perfil": perfil,
            "seed_mapa": seed,
            "mapa": gerar_mapa(
                seed=seed,
                **parametros_perfil(perfil),
            ),
        }
        for perfil in perfis
        for seed in seeds
    ]


def executar_configuracao(
    experimento,
    perfil,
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
                "perfil": perfil,
                "seed_mapa": mapa["seed"],
                "seed_prm": seed,
                "quantidade_obstaculos": len(mapa["obstaculos"]),
                "n": n,
                "k": k,
                "repeticao": repeticao,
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


def executar_experimento_a(ambientes, construir_prm, buscas):
    """Executa as configurações de amostras em todos os ambientes."""
    registros = []
    for ambiente in ambientes:
        for n in config.AMOSTRAS_EXPERIMENTOS:
            for repeticao in range(config.REPETICOES_EXPERIMENTOS):
                registros.extend(
                    executar_configuracao(
                        "A",
                        ambiente["perfil"],
                        n,
                        config.K_VIZINHOS,
                        repeticao,
                        ambiente["mapa"],
                        construir_prm,
                        buscas,
                    )
                )

    return registros


def executar_experimento_b(ambientes, construir_prm, buscas):
    """Executa as configurações de vizinhos em todos os ambientes."""
    registros = []
    for ambiente in ambientes:
        for k in config.K_EXPERIMENTOS:
            for repeticao in range(config.REPETICOES_EXPERIMENTOS):
                registros.extend(
                    executar_configuracao(
                        "B",
                        ambiente["perfil"],
                        config.NUMERO_AMOSTRAS,
                        k,
                        repeticao,
                        ambiente["mapa"],
                        construir_prm,
                        buscas,
                    )
                )

    return registros
