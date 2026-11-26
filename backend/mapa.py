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
):
    """Gera obstáculos retangulares aleatórios usando o gerador rng recebido."""
    obstaculos = []

    while len(obstaculos) < quantidade:
        largura = rng.randint(largura_min, largura_max)
        altura = rng.randint(altura_min, altura_max)
        x = rng.randint(0, largura_mapa - largura)
        y = rng.randint(0, altura_mapa - altura)

        candidato = {"x": x, "y": y, "largura": largura, "altura": altura}

        if _obstaculo_cobre_ponto(candidato, inicio):
            continue
        if _obstaculo_cobre_ponto(candidato, objetivo):
            continue

        obstaculos.append(candidato)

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
):
    """Gera um mapa válido. A mesma seed sempre produz o mesmo mapa.

    Se o mapa sorteado não tiver caminho entre início e objetivo, ele é
    descartado e outro é gerado, até o limite de tentativas.
    """
    # O gerador é criado UMA vez, fora do laço. Assim cada nova tentativa
    # continua a sequência de números, em vez de repetir o mesmo mapa.
    rng = random.Random(seed)

    for _ in range(max_tentativas):
        obstaculos = gerar_obstaculos(
            rng,
            quantidade=quantidade,
            largura_mapa=largura,
            altura_mapa=altura,
            inicio=inicio,
            objetivo=objetivo,
        )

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
        f"Não foi possível gerar um mapa válido em {max_tentativas} "
        f"tentativas (seed={seed})."
    )