"""Busca em Largura (BFS)"""

import time
from collections import deque

from .utilidades import montar_resultado, vizinhos_de


class _GrafoCompatibilidade:
    """Adapta o Grafo do projeto e grafos de teste à interface das utilidades."""

    def __init__(self, grafo):
        self._grafo = grafo

    def vizinhos(self, vertice):
        if hasattr(self._grafo, "obter_vizinhos"):
            # O Grafo do projeto retorna (id_vizinho, peso).
            return [id_vizinho for id_vizinho, _ in self._grafo.obter_vizinhos(vertice)]
        return self._grafo.vizinhos(vertice)

    def peso(self, origem, destino):
        if hasattr(self._grafo, "obter_peso"):
            return self._grafo.obter_peso(origem, destino)
        return self._grafo.peso(origem, destino)


def bfs(grafo, inicio=0, objetivo=1):
    """Executa a BFS do `inicio` ao `objetivo`.

    Encontra um caminho com o MENOR NÚMERO DE ARESTAS (não necessariamente
    o de menor distância total).
    """
    inicio_busca = time.perf_counter()
    grafo_busca = _GrafoCompatibilidade(grafo)

    fila = deque([inicio])
    visitados = {inicio}      # marcado ao ENTRAR na fila, evita duplicatas
    predecessores = {}
    ordem_visita = []

    while fila:
        atual = fila.popleft()
        ordem_visita.append(atual)

        if atual == objetivo:
            break

        for vizinho in vizinhos_de(grafo_busca, atual):
            if vizinho not in visitados:
                visitados.add(vizinho)
                predecessores[vizinho] = atual
                fila.append(vizinho)

    resultado = montar_resultado(
        grafo_busca, inicio, objetivo, ordem_visita, predecessores, inicio_busca
    )
    resultado.update(
        algoritmo="BFS",
        encontrou_caminho=resultado["encontrou"],
        tempo_execucao=resultado["tempo"],
    )
    return resultado
