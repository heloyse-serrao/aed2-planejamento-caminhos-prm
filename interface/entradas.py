"""Validação dos campos de entrada da interface."""


_PERFIS_VALIDOS = {"original", "experimental"}


def _ler_inteiro(texto, campo):
    try:
        return int(str(texto).strip())
    except (TypeError, ValueError):
        raise ValueError(f"{campo} deve ser um número inteiro.") from None


def ler_parametros(
    texto_perfil,
    texto_seed_mapa,
    texto_n,
    texto_k,
    texto_seed_prm,
):
    """Converte e valida os valores preenchidos na interface."""
    campos = (
        ("perfil", texto_perfil),
        ("seed do mapa", texto_seed_mapa),
        ("N", texto_n),
        ("k", texto_k),
        ("seed do PRM", texto_seed_prm),
    )
    for nome, texto in campos:
        if texto is None or not str(texto).strip():
            raise ValueError(f"O campo {nome} não pode ficar vazio.")

    perfil = str(texto_perfil).strip().lower()
    if perfil not in _PERFIS_VALIDOS:
        raise ValueError(
            "Perfil inválido: use 'original' ou 'experimental'."
        )

    seed_mapa = _ler_inteiro(texto_seed_mapa, "Seed do mapa")
    n = _ler_inteiro(texto_n, "N")
    k = _ler_inteiro(texto_k, "k")
    seed_prm = _ler_inteiro(texto_seed_prm, "Seed do PRM")

    if n < 1:
        raise ValueError("N deve ser maior ou igual a 1.")
    if k < 1:
        raise ValueError("k deve ser maior ou igual a 1.")

    return perfil, seed_mapa, n, k, seed_prm
