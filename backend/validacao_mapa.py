"""Validação do mapa: verifica se existe caminho físico entre S e G."""

from collections import deque

from backend.colisao import ponto_livre, segmento_livre
from config import RESOLUCAO_GRADE


def _posicao_da_celula(celula, resolucao):
    """Converte a célula (i, j) da grade na coordenada real (x, y)."""
    return (celula[0] * resolucao, celula[1] * resolucao)


def _celula_mais_proxima(ponto, resolucao):
    """Arredonda uma coordenada real para a célula mais próxima da grade."""
    return (round(ponto[0] / resolucao), round(ponto[1] / resolucao))


def criar_grade(mapa, resolucao):
    """Cria a grade auxiliar do ambiente.

    grade[i][j] é True se a célula está livre e False se está ocupada.
    A célula (i, j) fica na posição (i * resolucao, j * resolucao).
    """
    if resolucao <= 0:
        raise ValueError(
            "A resolução da grade deve ser maior que zero."
        )

    colunas = int(mapa["largura"] / resolucao) + 1
    linhas = int(mapa["altura"] / resolucao) + 1

    grade = []

    for i in range(colunas):
        coluna = []

        for j in range(linhas):
            coluna.append(
                ponto_livre(
                    (i * resolucao, j * resolucao),
                    mapa
                )
            )

        grade.append(coluna)

    return grade


def existe_caminho_grade(
    grade,
    origem,
    destino,
    mapa=None,
    resolucao=1
):
    """Busca em largura (BFS) na grade, andando nas quatro direções.

    Se o mapa for informado, cada passo entre duas células vizinhas
    também precisa ter o segmento livre de colisões.
    """
    if not grade or not grade[0]:
        return False

    colunas = len(grade)
    linhas = len(grade[0])

    for i, j in (origem, destino):
        if not (
            0 <= i < colunas
            and 0 <= j < linhas
        ) or not grade[i][j]:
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
                if mapa is not None and not segmento_livre(
                    _posicao_da_celula((i, j), resolucao),
                    _posicao_da_celula((ni, nj), resolucao),
                    mapa,
                ):
                    continue

                visitadas.add((ni, nj))
                fila.append((ni, nj))

    return False


def validar_mapa(mapa, resolucao=RESOLUCAO_GRADE):
    """Retorna True se a grade permite confirmar um caminho livre
    entre o início e o objetivo.
    """
    if resolucao <= 0:
        raise ValueError(
            "A resolução da grade deve ser maior que zero."
        )

    inicio = mapa["inicio"]
    objetivo = mapa["objetivo"]

    # Verifica se as posições reais estão livres de colisões.
    if not ponto_livre(inicio, mapa) or not ponto_livre(objetivo, mapa):
        return False

    grade = criar_grade(mapa, resolucao)

    celula_inicio = _celula_mais_proxima(inicio, resolucao)
    celula_objetivo = _celula_mais_proxima(objetivo, resolucao)

    # Verifica a conexão entre as posições reais e os pontos da grade.
    if not segmento_livre(
        inicio,
        _posicao_da_celula(celula_inicio, resolucao),
        mapa
    ):
        return False

    if not segmento_livre(
        objetivo,
        _posicao_da_celula(celula_objetivo, resolucao),
        mapa
    ):
        return False

    return existe_caminho_grade(
        grade,
        celula_inicio,
        celula_objetivo,
        mapa,
        resolucao
    )