"""Busca em Profundidade (DFS) """

import time

from .utilidades import montar_resultado, vizinhos_de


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


def dfs(grafo, inicio=0, objetivo=1):
    """Executa a DFS de `inicio` a `objetivo`, usando uma pilha explícita.

    Devolve o primeiro caminho que a busca encontra. Ele NÃO tem garantia de
    ser o de menos arestas (como na BFS) nem o de menor distância (como no Dijkstra).
    Usa pilha em vez de recursão para não estourar o limite de recursão do
    Python em grafos grandes (ex.: N = 500).
    """
    inicio_busca = time.perf_counter()
    grafo_busca = _GrafoCompatibilidade(grafo)

    pilha = [(inicio, None)]   # (vértice, quem o empilhou)
    visitados = set()          # marcado ao SAIR da pilha (momento da visita)
    predecessores = {}
    ordem_visita = []

    while pilha:
        atual, pai = pilha.pop()
        if atual in visitados:
            continue           # já visitado por outro ramo

        visitados.add(atual)
        if pai is not None:
            predecessores[atual] = pai
        ordem_visita.append(atual)

        if atual == objetivo:
            break

        # reversed: o 1º vizinho da lista é o último a entrar e o primeiro a sair,
        # igual à versão recursiva.
        for vizinho in reversed(list(vizinhos_de(grafo_busca, atual))):
            if vizinho not in visitados:
                pilha.append((vizinho, atual))

    resultado = montar_resultado(
        grafo_busca, inicio, objetivo, ordem_visita, predecessores, inicio_busca
    )
    resultado.update(
        algoritmo="DFS",
        encontrou_caminho=resultado["encontrou"],
        tempo_execucao=resultado["tempo"],
    )
    return resultado
