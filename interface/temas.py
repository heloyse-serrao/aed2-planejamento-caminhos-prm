"""Paletas e utilitários de cor da interface."""


PALETAS = {
    "claro": {
        "fundo": "#F4F6F8",
        "superficie": "#FFFFFF",
        "texto": "#1F2937",
        "texto_secundario": "#545E6D",
        "borda": "#CBD2DA",
        "destaque": "#2563EB",
        "erro": "#B42318",
        "fundo_figura": "#F4F6F8",
        "fundo_eixos": "#FFFFFF",
        "texto_figura": "#1F2937",
        "grade": "#D6DCE3",
        "aresta_prm": "#A7B0BA",
        "vertice_prm": "#525B66",
    },
    "escuro": {
        "fundo": "#252A31",
        "superficie": "#303741",
        "texto": "#F3F4F6",
        "texto_secundario": "#BEC6D0",
        "borda": "#58616D",
        "destaque": "#60A5FA",
        "erro": "#FCA5A5",
        "fundo_figura": "#252A31",
        "fundo_eixos": "#303741",
        "texto_figura": "#F3F4F6",
        "grade": "#56616E",
        "aresta_prm": "#A4ADB8",
        "vertice_prm": "#D5DCE5",
    },
}


def obter_paleta(modo):
    """Retorna a paleta clara ou escura."""
    try:
        return PALETAS[modo]
    except KeyError:
        raise ValueError(
            "Modo inválido: use 'claro' ou 'escuro'."
        ) from None


def _rgb(cor_hex):
    if not isinstance(cor_hex, str):
        raise ValueError("A cor deve estar no formato hexadecimal #RRGGBB.")
    valor = cor_hex.removeprefix("#")
    if len(valor) != 6:
        raise ValueError("A cor deve estar no formato hexadecimal #RRGGBB.")
    try:
        return tuple(
            int(valor[indice:indice + 2], 16)
            for indice in (0, 2, 4)
        )
    except ValueError:
        raise ValueError(
            "A cor deve estar no formato hexadecimal #RRGGBB."
        ) from None


def razao_contraste(cor1, cor2):
    """Calcula a razão de contraste WCAG entre duas cores hexadecimais."""
    def luminancia(cor_hex):
        canais = _rgb(cor_hex)
        linearizados = []
        for canal in canais:
            valor = canal / 255
            linearizados.append(
                valor / 12.92
                if valor <= 0.04045
                else ((valor + 0.055) / 1.055) ** 2.4
            )
        return (
            0.2126 * linearizados[0]
            + 0.7152 * linearizados[1]
            + 0.0722 * linearizados[2]
        )

    luminancia1 = luminancia(cor1)
    luminancia2 = luminancia(cor2)
    clara, escura = sorted(
        (luminancia1, luminancia2),
        reverse=True,
    )
    return (clara + 0.05) / (escura + 0.05)


def clarear(cor_hex, fator):
    """Mistura uma cor com branco, com fator entre zero e um."""
    if not isinstance(fator, (int, float)) or not 0 <= fator <= 1:
        raise ValueError("O fator deve estar entre 0 e 1.")
    canais = _rgb(cor_hex)
    if fator == 0:
        return cor_hex
    clareados = [
        round(canal + (255 - canal) * fator)
        for canal in canais
    ]
    return "#{:02X}{:02X}{:02X}".format(*clareados)


def escurecer(cor_hex, fator):
    """Mistura uma cor com preto, com fator entre zero e um."""
    if not isinstance(fator, (int, float)) or not 0 <= fator <= 1:
        raise ValueError("O fator deve estar entre 0 e 1.")
    canais = _rgb(cor_hex)
    if fator == 0:
        return cor_hex
    escurecidos = [round(canal * (1 - fator)) for canal in canais]
    return "#{:02X}{:02X}{:02X}".format(*escurecidos)
