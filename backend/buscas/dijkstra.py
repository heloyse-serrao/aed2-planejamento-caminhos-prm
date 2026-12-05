"""Algoritmo de Dijkstra """

import heapq
import time
from itertools import count

from .utilidades import montar_resultado, peso_aresta, vizinhos_de


class _GrafoCompatibilidade:
    """Adapta o Grafo do projeto e grafos de teste à interface das utilidades."""

    def __init__(self, grafo):
        self._grafo = grafo

    def vizinhos(self, vertice):
        if hasattr(self._grafo, "obter_vizinhos"):
            return [id_vizinho for id_vizinho, _ in self._grafo.obter_vizinhos(vertice)]
        return self._grafo.vizinhos(vertice)

    def peso(self, origem, destino):
        if hasattr(self._grafo, "obter_peso"):
            return self._grafo.obter_peso(origem, destino)
        return self._grafo.peso(origem, destino)


def dijkstra(grafo, inicio=0, objetivo=1):
    """Executa o Dijkstra de `inicio` a `objetivo`.

    Encontra o caminho de MENOR DISTÂNCIA TOTAL (soma dos pesos), que não é
    necessariamente o de menor número de arestas. Exige pesos não negativos,
    o que vale para distâncias euclidianas.
    """
    inicio_busca = time.perf_counter()
    grafo_busca = _GrafoCompatibilidade(grafo)

    distancias = {inicio: 0.0}     # melhor distância conhecida até cada vértice
    predecessores = {}
    finalizados = set()            # vértices com distância definitiva
    ordem_visita = []

    desempate = count()            # evita comparar ids diferentes quando as distâncias empatam
    fila = [(0.0, next(desempate), inicio)]   # fila de prioridade (heap)

    while fila:
        dist_atual, _, atual = heapq.heappop(fila)

        if atual in finalizados:
            continue               # entrada antiga: já saiu com uma distância melhor
        finalizados.add(atual)
        ordem_visita.append(atual)

        if atual == objetivo:
            break

        for vizinho in vizinhos_de(grafo_busca, atual):
            if vizinho in finalizados:
                continue
            peso = peso_aresta(grafo_busca, atual, vizinho)
            if peso < 0:
                raise ValueError("Dijkstra exige pesos de aresta não negativos.")
            nova_dist = dist_atual + peso
            # relaxamento: achou um caminho melhor até o vizinho?
            if nova_dist < distancias.get(vizinho, float("inf")):
                distancias[vizinho] = nova_dist
                predecessores[vizinho] = atual
                heapq.heappush(fila, (nova_dist, next(desempate), vizinho))

    resultado = montar_resultado(
        grafo_busca, inicio, objetivo, ordem_visita, predecessores, inicio_busca
    )
    resultado.update(
        algoritmo="Dijkstra",
        encontrou_caminho=resultado["encontrou"],
        tempo_execucao=resultado["tempo"],
    )
    return resultado
