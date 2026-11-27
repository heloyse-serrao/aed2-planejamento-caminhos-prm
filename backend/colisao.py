"""Detecção de colisões entre pontos, segmentos e obstáculos."""


def dentro_limites(ponto, mapa):
    """Retorna True se o ponto está dentro do mapa (bordas incluídas)."""
    x, y = ponto
    return 0 <= x <= mapa["largura"] and 0 <= y <= mapa["altura"]


def ponto_dentro_obstaculo(ponto, obstaculo):
    """Retorna True se o ponto está dentro ou na borda do obstáculo."""
    x, y = ponto
    return (
        obstaculo["x"] <= x <= obstaculo["x"] + obstaculo["largura"]
        and obstaculo["y"] <= y <= obstaculo["y"] + obstaculo["altura"]
    )


def ponto_livre(ponto, mapa):
    """Retorna True se o ponto está no mapa e fora de todos os obstáculos."""
    if not dentro_limites(ponto, mapa):
        return False
    for obstaculo in mapa["obstaculos"]:
        if ponto_dentro_obstaculo(ponto, obstaculo):
            return False
    return True


def _segmento_toca_obstaculo(a, b, obstaculo):
    """Retorna True se o segmento a-b atravessa ou toca o retângulo.

    Usa a equação P(t) = A + t(B - A), com 0 <= t <= 1. Para cada eixo
    (x e y), calcula o intervalo de t em que o segmento está dentro da
    faixa do retângulo. Se os dois intervalos se sobrepõem, há colisão.
    """
    t_entrada = 0.0
    t_saida = 1.0
    eixos = (
        (a[0], b[0], obstaculo["x"], obstaculo["x"] + obstaculo["largura"]),
        (a[1], b[1], obstaculo["y"], obstaculo["y"] + obstaculo["altura"]),
    )
    for inicio, fim, minimo, maximo in eixos:
        delta = fim - inicio
        if delta == 0:
            # Segmento paralelo ao eixo: só colide se estiver dentro da faixa.
            if inicio < minimo or inicio > maximo:
                return False
        else:
            t1 = (minimo - inicio) / delta
            t2 = (maximo - inicio) / delta
            if t1 > t2:
                t1, t2 = t2, t1
            t_entrada = max(t_entrada, t1)
            t_saida = min(t_saida, t2)
            if t_entrada > t_saida:
                return False
    return True


def segmento_livre(a, b, mapa):
    """Retorna True se o segmento a-b não atravessa nem toca obstáculos."""
    if not dentro_limites(a, mapa) or not dentro_limites(b, mapa):
        return False
    for obstaculo in mapa["obstaculos"]:
        if _segmento_toca_obstaculo(a, b, obstaculo):
            return False
    return True