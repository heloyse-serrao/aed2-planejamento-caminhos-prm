"""Implementação do PRM (Probabilistic Roadmap) simplificado."""

import math
import random
import config
from backend.grafo import Grafo
from backend.colisao import ponto_livre, segmento_livre

def distancia_euclidiana(a, b):
    """Calcula a distância euclidiana entre dois pontos."""
    return math.dist(a, b)

def gerar_amostras(mapa, n, rng):
    """Gera n pontos livres e distintos no ambiente."""

    if n < 0:
        raise ValueError("A quantidade de amostras não pode ser negativa.")

    amostras = []

    pontos_utilizados = {
        mapa["inicio"],
        mapa["objetivo"]
    }

    tentativas = 0
    max_tentativas = max(1000, n * 100)

    while len(amostras) < n:

        if tentativas >= max_tentativas:
            raise RuntimeError(
                "Não foi possível gerar a quantidade de amostras solicitada."
            )

        tentativas += 1

        x = rng.uniform(0, mapa["largura"])
        y = rng.uniform(0, mapa["altura"])

        ponto = (x, y)

        if ponto in pontos_utilizados:
            continue

        if not ponto_livre(ponto, mapa):
            continue

        amostras.append(ponto)
        pontos_utilizados.add(ponto)

    return amostras

def encontrar_vizinhos(grafo, id_vertice, k):
    """Retorna os identificadores dos k vértices mais próximos."""

    if id_vertice not in grafo.vertices:
        raise ValueError("O vértice informado não existe.")

    if k <= 0:
        raise ValueError("A quantidade de vizinhos deve ser positiva.")

    ponto_origem = grafo.vertices[id_vertice]

    distancias = []

    for id_vizinho, ponto_vizinho in grafo.vertices.items():

        if id_vizinho == id_vertice:
            continue

        distancia = distancia_euclidiana(
            ponto_origem,
            ponto_vizinho
        )

        distancias.append((distancia, id_vizinho))

    distancias.sort()

    return [
        id_vizinho
        for _, id_vizinho in distancias[:k]
    ]

def construir_prm(
    mapa,
    n=config.NUMERO_AMOSTRAS,
    k=config.K_VIZINHOS,
    seed=config.SEED
):
    """Constrói um grafo PRM ponderado e não direcionado."""

    if n < 0:
        raise ValueError("A quantidade de amostras não pode ser negativa.")

    if k <= 0:
        raise ValueError("A quantidade de vizinhos deve ser positiva.")

    inicio = mapa["inicio"]
    objetivo = mapa["objetivo"]

    if inicio == objetivo:
        raise ValueError("O início e o objetivo devem ser distintos.")

    if not ponto_livre(inicio, mapa):
        raise ValueError("A posição inicial não é livre.")

    if not ponto_livre(objetivo, mapa):
        raise ValueError("A posição objetivo não é livre.")

    rng = random.Random(seed)

    grafo = Grafo()

    # Adiciona os vértices inicial e objetivo.
    grafo.adicionar_vertice(0, inicio)
    grafo.adicionar_vertice(1, objetivo)

    # Gera e adiciona as amostras aleatórias.
    amostras = gerar_amostras(mapa, n, rng)

    for id_vertice, ponto in enumerate(amostras, start=2):
        grafo.adicionar_vertice(id_vertice, ponto)

    # Controla os pares de vértices já analisados.
    pares_verificados = set()

    # Conecta os vértices aos seus vizinhos mais próximos.
    for id_vertice, ponto_origem in grafo.vertices.items():

        vizinhos = encontrar_vizinhos(grafo, id_vertice, k)

        for id_vizinho in vizinhos:

            par = (
                min(id_vertice, id_vizinho),
                max(id_vertice, id_vizinho)
            )

            if par in pares_verificados:
                continue

            pares_verificados.add(par)

            ponto_destino = grafo.vertices[id_vizinho]

            # Descarta conexões que apresentam colisões.
            if not segmento_livre(
                ponto_origem,
                ponto_destino,
                mapa
            ):
                continue

            peso = distancia_euclidiana(
                ponto_origem,
                ponto_destino
            )

            grafo.adicionar_aresta(
                id_vertice,
                id_vizinho,
                peso
            )

    return grafo