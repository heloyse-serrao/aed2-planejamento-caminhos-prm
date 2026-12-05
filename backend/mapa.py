"""Geração do ambiente: mapa 2D com obstáculos retangulares."""

import random

import config
from backend.validacao_mapa import validar_mapa

def _obstaculo_cobre_ponto(obstaculo, ponto):
    """Diz se o ponto está dentro do obstáculo (bordas contam como ocupadas)."""
    x, y = ponto
    dentro_em_x = obstaculo["x"] <= x <= obstaculo["x"] + obstaculo["largura"]
    dentro_em_y = obstaculo["y"] <= y <= obstaculo["y"] + obstaculo["altura"]
    return dentro_em_x and dentro_em_y

class FalhaGeracaoObstaculos(RuntimeError):
    """Indica que o posicionamento dos obstáculos falhou."""

def _obstaculos_em_conflito(
    obstaculo_a,
    obstaculo_b,
    espacamento
):
    """Verifica sobreposição ou espaçamento insuficiente."""

    a_x_min = obstaculo_a["x"]
    a_x_max = a_x_min + obstaculo_a["largura"]

    a_y_min = obstaculo_a["y"]
    a_y_max = a_y_min + obstaculo_a["altura"]

    b_x_min = obstaculo_b["x"]
    b_x_max = b_x_min + obstaculo_b["largura"]

    b_y_min = obstaculo_b["y"]
    b_y_max = b_y_min + obstaculo_b["altura"]

    return not (
        a_x_max + espacamento <= b_x_min
        or b_x_max + espacamento <= a_x_min
        or a_y_max + espacamento <= b_y_min
        or b_y_max + espacamento <= a_y_min
    )

def gerar_obstaculos(
    rng,
    quantidade=config.QUANTIDADE_OBSTACULOS,
    largura_min=config.LARGURA_MIN_OBSTACULO,
    largura_max=config.LARGURA_MAX_OBSTACULO,
    altura_min=config.ALTURA_MIN_OBSTACULO,
    altura_max=config.ALTURA_MAX_OBSTACULO,
    largura_mapa=config.LARGURA_MAPA,
    altura_mapa=config.ALTURA_MAPA,
    inicio=config.POSICAO_INICIAL,
    objetivo=config.POSICAO_OBJETIVO,
    espacamento=config.ESPACAMENTO_MIN_OBSTACULOS,
    max_tentativas=config.MAX_TENTATIVAS_OBSTACULO
):
    """Gera obstáculos aleatórios sem sobreposição."""

    if quantidade < 0:
        raise ValueError(
            "A quantidade de obstáculos não pode ser negativa."
        )

    if largura_mapa <= 0 or altura_mapa <= 0:
        raise ValueError(
            "As dimensões do mapa devem ser positivas."
        )

    if not 0 < largura_min <= largura_max <= largura_mapa:
        raise ValueError(
            "Os limites de largura dos obstáculos são inválidos."
        )

    if not 0 < altura_min <= altura_max <= altura_mapa:
        raise ValueError(
            "Os limites de altura dos obstáculos são inválidos."
        )

    if espacamento < 0:
        raise ValueError(
            "O espaçamento não pode ser negativo."
        )

    if max_tentativas <= 0:
        raise ValueError(
            "O limite de tentativas deve ser positivo."
        )

    obstaculos = []

    for _ in range(quantidade):

        for _ in range(max_tentativas):

            largura = rng.randint(largura_min, largura_max)
            altura = rng.randint(altura_min, altura_max)

            x = rng.randint(0, largura_mapa - largura)
            y = rng.randint(0, altura_mapa - altura)

            candidato = {
                "x": x,
                "y": y,
                "largura": largura,
                "altura": altura
            }

            # Protege as posições inicial e objetivo.
            if _obstaculo_cobre_ponto(candidato, inicio):
                continue

            if _obstaculo_cobre_ponto(candidato, objetivo):
                continue

            # Verifica conflitos com obstáculos existentes.
            if any(
                _obstaculos_em_conflito(
                    candidato,
                    obstaculo,
                    espacamento
                )
                for obstaculo in obstaculos
            ):
                continue

            obstaculos.append(candidato)
            break

        else:
            raise FalhaGeracaoObstaculos(
                "Não foi possível posicionar todos os obstáculos "
                "dentro do limite de tentativas."
            )

    return obstaculos

def gerar_mapa(
    seed=config.SEED,
    largura=config.LARGURA_MAPA,
    altura=config.ALTURA_MAPA,
    inicio=config.POSICAO_INICIAL,
    objetivo=config.POSICAO_OBJETIVO,
    quantidade=config.QUANTIDADE_OBSTACULOS,
    resolucao=config.RESOLUCAO_GRADE,
    max_tentativas=config.MAX_TENTATIVAS_MAPA,
    largura_min=config.LARGURA_MIN_OBSTACULO,
    largura_max=config.LARGURA_MAX_OBSTACULO,
    altura_min=config.ALTURA_MIN_OBSTACULO,
    altura_max=config.ALTURA_MAX_OBSTACULO,
    espacamento=config.ESPACAMENTO_MIN_OBSTACULOS,
    max_tentativas_obstaculo=config.MAX_TENTATIVAS_OBSTACULO,
):
    """Gera um mapa válido e reprodutível.

    Permite configurar a quantidade, as dimensões e o
    espaçamento dos obstáculos.

    Caso o posicionamento falhe ou não exista um caminho
    físico entre início e objetivo, o mapa é regenerado
    até o limite de tentativas.
    """

    # Mantém a sequência aleatória durante as novas tentativas.
    rng = random.Random(seed)

    for _ in range(max_tentativas):
        try:
            obstaculos = gerar_obstaculos(
                rng,
                quantidade=quantidade,
                largura_min=largura_min,
                largura_max=largura_max,
                altura_min=altura_min,
                altura_max=altura_max,
                largura_mapa=largura,
                altura_mapa=altura,
                inicio=inicio,
                objetivo=objetivo,
                espacamento=espacamento,
                max_tentativas=max_tentativas_obstaculo,
            )

        except FalhaGeracaoObstaculos:
            continue

        mapa = {
            "largura": largura,
            "altura": altura,
            "inicio": inicio,
            "objetivo": objetivo,
            "seed": seed,
            "obstaculos": obstaculos,
        }

        if validar_mapa(mapa, resolucao):
            return mapa

    raise RuntimeError(
        f"Não foi possível gerar um mapa válido em "
        f"{max_tentativas} tentativas (seed={seed})."
    )