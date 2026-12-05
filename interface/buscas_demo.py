"""Buscas simples de demonstração para a interface."""

import heapq
from itertools import count
from time import perf_counter


def _caminho(origem, destino, pais):
    if origem == destino:
        return [origem]
    if destino not in pais:
        return []

    caminho = [destino]
    while caminho[-1] != origem:
        caminho.append(pais[caminho[-1]])
    caminho.reverse()
    return caminho


def _resultado(algoritmo, grafo, origem, destino, ordem, pais, inicio):
    caminho = _caminho(origem, destino, pais)
    encontrou = bool(caminho)
    distancia = (
        sum(
            grafo.obter_peso(a, b)
            for a, b in zip(caminho, caminho[1:])
        )
        if encontrou
        else None
    )
    return {
        "algoritmo": algoritmo,
        "encontrou_caminho": encontrou,
        "ordem_visita": ordem,
        "vertices_visitados": len(ordem),
        "caminho": caminho,
        "vertices_no_caminho": len(caminho) if encontrou else 0,
        "arestas_no_caminho": len(caminho) - 1 if encontrou else 0,
        "distancia_total": distancia,
        "tempo_execucao": perf_counter() - inicio,
    }


def busca_bfs(grafo, origem=0, destino=1):
    """Busca em largura usando uma fila."""
    inicio = perf_counter()
    fila = [origem]
    inicio_fila = 0
    descobertos = {origem}
    pais = {}
    ordem = []

    while inicio_fila < len(fila):
        atual = fila[inicio_fila]
        inicio_fila += 1
        ordem.append(atual)
        if atual == destino:
            break
        for vizinho, _ in grafo.obter_vizinhos(atual):
            if vizinho not in descobertos:
                descobertos.add(vizinho)
                pais[vizinho] = atual
                fila.append(vizinho)

    return _resultado(
        "BFS", grafo, origem, destino, ordem, pais, inicio
    )


def busca_dfs(grafo, origem=0, destino=1):
    """Busca em profundidade iterativa usando uma pilha."""
    inicio = perf_counter()
    pilha = [origem]
    descobertos = {origem}
    pais = {}
    ordem = []

    while pilha:
        atual = pilha.pop()
        ordem.append(atual)
        if atual == destino:
            break
        for vizinho, _ in reversed(grafo.obter_vizinhos(atual)):
            if vizinho not in descobertos:
                descobertos.add(vizinho)
                pais[vizinho] = atual
                pilha.append(vizinho)

    return _resultado(
        "DFS", grafo, origem, destino, ordem, pais, inicio
    )


def busca_dijkstra(grafo, origem=0, destino=1):
    """Busca o caminho de menor peso usando heapq."""
    inicio = perf_counter()
    distancias = {origem: 0.0}
    pais = {}
    ordem = []
    sequencia = count()
    fila = [(0.0, next(sequencia), origem)]

    while fila:
        distancia_atual, _, atual = heapq.heappop(fila)
        if distancia_atual != distancias.get(atual):
            continue
        ordem.append(atual)
        if atual == destino:
            break
        for vizinho, peso in grafo.obter_vizinhos(atual):
            distancia = distancia_atual + peso
            if distancia < distancias.get(vizinho, float("inf")):
                distancias[vizinho] = distancia
                pais[vizinho] = atual
                heapq.heappush(
                    fila,
                    (distancia, next(sequencia), vizinho),
                )

    return _resultado(
        "Dijkstra", grafo, origem, destino, ordem, pais, inicio
    )
