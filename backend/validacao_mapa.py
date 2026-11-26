"""Validação do mapa: verifica se existe caminho físico entre S e G."""

from collections import deque

from backend.colisao import ponto_livre
from config import RESOLUCAO_GRADE


def criar_grade(mapa, resolucao):
    """Cria a grade auxiliar do ambiente.

    grade[i][j] é True se a célula está livre e False se está ocupada.
    A célula (i, j) fica na posição (i * resolucao, j * resolucao).
    """
    colunas = int(mapa["largura"] / resolucao) + 1
    linhas = int(mapa["altura"] / resolucao) + 1
    grade = []
    for i in range(colunas):
        coluna = []
        for j in range(linhas):
            coluna.append(ponto_livre((i * resolucao, j * resolucao), mapa))
        grade.append(coluna)
    return grade


def existe_caminho_grade(grade, origem, destino):
    """Busca em largura (BFS) na grade, andando nas 4 direções."""
    colunas = len(grade)
    linhas = len(grade[0])
    for i, j in (origem, destino):
        if not (0 <= i < colunas and 0 <= j < linhas) or not grade[i][j]:
            return False

    visitadas = {origem}
    fila = deque([origem])
    while fila:
        i, j = fila.popleft()
        if (i, j) == destino:
            return True
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ni, nj = i + di, j + dj
            if (
                0 <= ni < colunas
                and 0 <= nj < linhas
                and grade[ni][nj]
                and (ni, nj) not in visitadas
            ):
                visitadas.add((ni, nj))
                fila.append((ni, nj))
    return False


def validar_mapa(mapa, resolucao=RESOLUCAO_GRADE):
    """Retorna True se existe caminho livre entre o início e o objetivo."""
    if resolucao <= 0:
        raise ValueError("A resolução da grade deve ser maior que zero.")
    grade = criar_grade(mapa, resolucao)
    origem = (round(mapa["inicio"][0] / resolucao), round(mapa["inicio"][1] / resolucao))
    destino = (round(mapa["objetivo"][0] / resolucao), round(mapa["objetivo"][1] / resolucao))
    return existe_caminho_grade(grade, origem, destino)