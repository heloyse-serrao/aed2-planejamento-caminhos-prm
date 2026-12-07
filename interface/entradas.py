"""Validação dos campos de entrada da interface."""


_PERFIS_VALIDOS = {"original", "experimental"}


def _mensagem_inteiro(campo, texto, minimo=None):
    requisito = "um número inteiro"
    if minimo is not None:
        requisito += f" maior ou igual a {minimo}"
    return (
        f"{campo} deve ser {requisito}. "
        f"Você digitou {str(texto)!r}."
    )


def validar_campos(
    texto_perfil,
    texto_seed_mapa,
    texto_n,
    texto_k,
    texto_seed_prm,
):
    """Devolve mensagens para os campos inválidos."""
    valores = {
        "perfil": texto_perfil,
        "seed_mapa": texto_seed_mapa,
        "n": texto_n,
        "k": texto_k,
        "seed_prm": texto_seed_prm,
    }
    rotulos = {
        "perfil": "Perfil",
        "seed_mapa": "Seed do mapa",
        "n": "N",
        "k": "k",
        "seed_prm": "Seed do PRM",
    }
    erros = {}
    for campo, valor in valores.items():
        if valor is None or not str(valor).strip():
            erros[campo] = (
                f"{rotulos[campo]} não pode ficar vazio. "
                "Preencha este campo."
            )

    perfil = str(texto_perfil).strip().lower()
    if "perfil" not in erros and perfil not in _PERFIS_VALIDOS:
        erros["perfil"] = (
            f"Perfil inválido: {str(texto_perfil)!r}. "
            "Selecione 'original' ou 'experimental'."
        )

    inteiros = (
        ("seed_mapa", texto_seed_mapa, None),
        ("n", texto_n, 1),
        ("k", texto_k, 1),
        ("seed_prm", texto_seed_prm, None),
    )
    for campo, texto, minimo in inteiros:
        if campo in erros:
            continue
        try:
            valor = int(str(texto).strip())
        except (TypeError, ValueError):
            erros[campo] = _mensagem_inteiro(
                rotulos[campo],
                texto,
                minimo,
            )
            continue
        if minimo is not None and valor < minimo:
            erros[campo] = _mensagem_inteiro(
                rotulos[campo],
                texto,
                minimo,
            )

    return erros


def ler_parametros(
    texto_perfil,
    texto_seed_mapa,
    texto_n,
    texto_k,
    texto_seed_prm,
):
    """Converte os campos válidos em perfil, seeds, N e k."""
    valores = (
        texto_perfil,
        texto_seed_mapa,
        texto_n,
        texto_k,
        texto_seed_prm,
    )
    erros = validar_campos(*valores)
    if erros:
        raise ValueError(" ".join(erros.values()))

    perfil = str(texto_perfil).strip().lower()
    seed_mapa = int(str(texto_seed_mapa).strip())
    n = int(str(texto_n).strip())
    k = int(str(texto_k).strip())
    seed_prm = int(str(texto_seed_prm).strip())
    return perfil, seed_mapa, n, k, seed_prm
