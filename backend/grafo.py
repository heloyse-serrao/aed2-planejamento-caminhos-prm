"""Estrutura de grafo ponderado e não direcionado."""

import math

class Grafo:
    """Representa um grafo utilizando listas de adjacência."""

    def __init__(self):
        self.vertices = {}
        self.adjacencias = {}

    def adicionar_vertice(self, id_vertice, ponto):
        """Adiciona um vértice ao grafo."""

        if id_vertice in self.vertices:
            raise ValueError(
                f"O vértice {id_vertice} já existe."
            )

        self.vertices[id_vertice] = ponto
        self.adjacencias[id_vertice] = []

    def adicionar_aresta(self, origem, destino, peso):
        """Adiciona uma aresta ponderada e não direcionada.

        Não permite laços, vértices inexistentes ou pesos
        que não sejam positivos e finitos.

        Se a aresta já existir, preserva o peso original
        e não cria uma nova conexão.
        """

        if origem not in self.vertices:
            raise ValueError(
                f"O vértice {origem} não existe."
            )

        if destino not in self.vertices:
            raise ValueError(
                f"O vértice {destino} não existe."
            )

        if origem == destino:
            raise ValueError(
                "Não são permitidos laços."
            )

        if not math.isfinite(peso) or peso <= 0:
            raise ValueError(
                "O peso deve ser positivo e finito."
            )

        for vizinho, _ in self.adjacencias[origem]:
            if vizinho == destino:
                return

        self.adjacencias[origem].append((destino, peso))
        self.adjacencias[destino].append((origem, peso))

    def obter_vizinhos(self, id_vertice):
        """Retorna os vizinhos e pesos das arestas de um vértice."""

        if id_vertice not in self.vertices:
            raise ValueError(
                f"O vértice {id_vertice} não existe."
            )

        return self.adjacencias[id_vertice].copy()

    def obter_peso(self, origem, destino):
        """Retorna o peso da aresta entre dois vértices."""

        if origem not in self.vertices:
            raise ValueError(
                f"O vértice {origem} não existe."
            )

        if destino not in self.vertices:
            raise ValueError(
                f"O vértice {destino} não existe."
            )

        for vizinho, peso in self.adjacencias[origem]:
            if vizinho == destino:
                return peso

        raise ValueError(
            f"Não existe aresta entre {origem} e {destino}."
        )

    def quantidade_vertices(self):
        """Retorna a quantidade de vértices do grafo."""

        return len(self.vertices)

    def quantidade_arestas(self):
        """Retorna a quantidade de arestas não direcionadas."""

        total = sum(
            len(vizinhos)
            for vizinhos in self.adjacencias.values()
        )

        return total // 2

    def grau_medio(self):
        """Retorna o grau médio dos vértices do grafo."""

        quantidade = self.quantidade_vertices()

        if quantidade == 0:
            return 0.0

        return (
            2 * self.quantidade_arestas()
        ) / quantidade