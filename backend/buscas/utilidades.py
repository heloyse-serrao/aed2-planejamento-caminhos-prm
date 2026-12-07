"""Funções auxiliares compartilhadas por BFS, DFS e Dijkstra."""

import time


# ---------------------------------------------------------------------------
# ÚNICO ponto que conhece a interface da classe Grafo (docs/contratos.md).
# Se os nomes dos métodos do contrato forem diferentes, ajuste só aqui.
# ---------------------------------------------------------------------------
def vizinhos_de(grafo, vertice):
    """Retorna os ids dos vizinhos de `vertice`."""
    return grafo.vizinhos(vertice)


def peso_aresta(grafo, u, v):
    """Retorna o peso (distância euclidiana) da aresta entre u e v."""
    return grafo.peso(u, v)


# ---------------------------------------------------------------------------
# Reconstrução de caminho e custo
# ---------------------------------------------------------------------------
def reconstruir_caminho(predecessores, inicio, objetivo):
    """Reconstrói o caminho de `inicio` a `objetivo` pelos predecessores.

    `predecessores` é um dict {vertice: vertice_anterior}.
    Retorna [] quando não existe caminho.
    """
    if inicio == objetivo:
        return [inicio]
    if objetivo not in predecessores:
        return []

    caminho = [objetivo]
    while caminho[-1] != inicio:
        caminho.append(predecessores[caminho[-1]])
    caminho.reverse()
    return caminho


def calcular_custo_caminho(grafo, caminho):
    """Soma os pesos do caminho; retorna None quando o caminho não existe."""
    if not caminho:
        return None

    total = 0.0
    for u, v in zip(caminho, caminho[1:]):
        total += peso_aresta(grafo, u, v)
    return total


def distancia_total(grafo, caminho):
    """Alias legado de `calcular_custo_caminho`."""
    return calcular_custo_caminho(grafo, caminho)


# ---------------------------------------------------------------------------
# Resultado padronizado (mesmo formato para BFS, DFS e Dijkstra)
# ---------------------------------------------------------------------------
def montar_resultado(grafo, inicio, objetivo, ordem_visita, predecessores, inicio_busca):
    """Monta o dicionário de resultado e mede o tempo total da busca.

    `inicio_busca` é o valor de time.perf_counter() tomado antes da busca.
    O tempo inclui a reconstrução do caminho, mas não a construção do grafo.
    """
    caminho = reconstruir_caminho(predecessores, inicio, objetivo)
    encontrou = len(caminho) > 0

    return {
        "encontrou": encontrou,
        "caminho": caminho,
        "ordem_visita": ordem_visita,
        "vertices_visitados": len(ordem_visita),
        "vertices_no_caminho": len(caminho),
        "arestas_no_caminho": max(len(caminho) - 1, 0),
        "distancia_total": calcular_custo_caminho(grafo, caminho),
        "tempo": time.perf_counter() - inicio_busca,
    }
