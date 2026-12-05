"""Coordena a execução de uma simulação PRM."""

from time import perf_counter

from backend.prm import construir_prm
from experimentos.experimentos import gerar_ambientes


_PERFIS_VALIDOS = {"original", "experimental"}


def executar_simulacao(perfil, seed_mapa, n, k, seed_prm, buscas):
    """Gera ambiente e PRM, então executa as buscas no mesmo grafo."""
    if perfil not in _PERFIS_VALIDOS:
        raise ValueError(
            "Perfil inválido: use 'original' ou 'experimental'."
        )
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("n deve ser um inteiro maior ou igual a 1.")
    if not isinstance(k, int) or isinstance(k, bool) or k < 1:
        raise ValueError("k deve ser um inteiro maior ou igual a 1.")
    if not isinstance(buscas, dict):
        raise ValueError("buscas deve ser um dicionário de funções.")
    if not buscas:
        raise ValueError("buscas não pode ser vazio.")
    if any(not callable(funcao) for funcao in buscas.values()):
        raise ValueError("Cada valor de buscas deve ser uma função.")

    ambiente = gerar_ambientes(
        perfis=(perfil,),
        seeds=(seed_mapa,),
    )[0]
    mapa = ambiente["mapa"]

    inicio = perf_counter()
    grafo = construir_prm(mapa, n, k, seed_prm)
    tempo_construcao = perf_counter() - inicio

    resultados = {
        nome: funcao(grafo, origem=0, destino=1)
        for nome, funcao in buscas.items()
    }

    return {
        "mapa": mapa,
        "grafo": grafo,
        "resultados": resultados,
        "tempo_construcao": tempo_construcao,
        "vertices": grafo.quantidade_vertices(),
        "arestas": grafo.quantidade_arestas(),
        "grau_medio": grafo.grau_medio(),
    }


def linhas_resumo(simulacao):
    """Formata as métricas das buscas, com tempo em milissegundos."""
    linhas = []
    for algoritmo, resultado in simulacao["resultados"].items():
        encontrou = resultado["encontrou_caminho"]
        linhas.append(
            {
                "algoritmo": algoritmo,
                "encontrou_caminho": encontrou,
                "vertices_visitados": resultado["vertices_visitados"],
                "vertices_no_caminho": (
                    resultado["vertices_no_caminho"]
                    if encontrou
                    else None
                ),
                "arestas_no_caminho": (
                    resultado["arestas_no_caminho"]
                    if encontrou
                    else None
                ),
                "distancia_total": (
                    resultado["distancia_total"]
                    if encontrou
                    else None
                ),
                "tempo_busca": resultado["tempo_execucao"] * 1000,
            }
        )
    return linhas
