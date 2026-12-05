"""Agregação de resultados e exportação de tabelas comparativas."""

import csv
from pathlib import Path
from statistics import mean


ORDEM_ALGORITMOS = ("BFS", "DFS", "Dijkstra")
METRICAS_GERAIS = (
    "vertices",
    "arestas",
    "grau_medio",
    "tempo_construcao",
    "vertices_visitados",
    "tempo_busca",
)
METRICAS_CAMINHO = (
    "vertices_no_caminho",
    "arestas_no_caminho",
    "distancia_total",
)
CAMPOS_TABELA_SECAO17 = (
    "N",
    "Vertices",
    "Arestas",
    "BFS visit.",
    "DFS visit.",
    "Dijkstra visit.",
    "Caminho BFS",
    "Caminho DFS",
    "Caminho Dijkstra",
)


def agregar_registros(registros, nivel="ambiente"):
    """Agrupa resultados por ambiente ou perfil e calcula estatísticas."""
    if nivel not in ("ambiente", "perfil"):
        raise ValueError("O nível deve ser 'ambiente' ou 'perfil'.")

    grupos = {}
    for registro in registros:
        chave_comum = (
            registro["experimento"],
            registro["perfil"],
        )
        if nivel == "ambiente":
            chave_comum += (registro["seed_mapa"],)
        chave = chave_comum + (
            registro["n"],
            registro["k"],
            registro["algoritmo"],
        )
        grupos.setdefault(chave, []).append(registro)

    linhas = []
    for chave, grupo in grupos.items():
        sucessos = [
            registro
            for registro in grupo
            if registro["encontrou_caminho"]
        ]
        linha = {
            "experimento": chave[0],
            "perfil": chave[1],
            "seed_mapa": chave[2] if nivel == "ambiente" else None,
            "quantidade_obstaculos": grupo[0]["quantidade_obstaculos"],
            "n": chave[3] if nivel == "ambiente" else chave[2],
            "k": chave[4] if nivel == "ambiente" else chave[3],
            "algoritmo": chave[5] if nivel == "ambiente" else chave[4],
            "repeticoes": len(grupo),
            "taxa_sucesso": len(sucessos) / len(grupo),
        }
        if nivel == "perfil":
            linha["ambientes"] = len(
                {registro["seed_mapa"] for registro in grupo}
            )

        for metrica in METRICAS_GERAIS:
            linha[metrica] = mean(
                registro[metrica] for registro in grupo
            )

        for metrica in METRICAS_CAMINHO:
            linha[metrica] = (
                mean(registro[metrica] for registro in sucessos)
                if sucessos
                else None
            )

        linhas.append(linha)

    ordem = {algoritmo: indice for indice, algoritmo in
             enumerate(ORDEM_ALGORITMOS)}
    ordem_perfis = {"original": 0, "experimental": 1}
    linhas.sort(
        key=lambda linha: (
            linha["experimento"],
            ordem_perfis.get(linha["perfil"], len(ordem_perfis)),
            linha["perfil"],
            linha["seed_mapa"] is None,
            linha["seed_mapa"] if linha["seed_mapa"] is not None else -1,
            linha["n"],
            linha["k"],
            ordem.get(linha["algoritmo"], len(ordem)),
            linha["algoritmo"],
        )
    )
    return linhas


def tabela_secao17(
    linhas_agregadas,
    experimento="A",
    perfil=None,
    seed_mapa=None,
):
    """Cria a tabela larga de comparação dos algoritmos por N."""
    if perfil is None:
        raise ValueError("Informe o perfil para gerar a tabela da seção 17.")

    grupos_por_n = {}
    for linha in linhas_agregadas:
        if (
            linha["experimento"] != experimento
            or linha["perfil"] != perfil
            or (
                seed_mapa is not None
                and linha["seed_mapa"] != seed_mapa
            )
        ):
            continue
        grupo = grupos_por_n.setdefault(
            linha["n"],
            {"algoritmos": {}, "referencia": None},
        )
        grupo["algoritmos"].setdefault(linha["algoritmo"], linha)
        if grupo["referencia"] is None:
            grupo["referencia"] = linha

    tabela = []
    for n in sorted(grupos_por_n):
        grupo = grupos_por_n[n]
        referencia = grupo["referencia"]
        linha_tabela = {
            "N": n,
            "Vertices": referencia["vertices"],
            "Arestas": referencia["arestas"],
        }

        for algoritmo in ORDEM_ALGORITMOS:
            resultado = grupo["algoritmos"].get(algoritmo)
            linha_tabela[f"{algoritmo} visit."] = (
                resultado["vertices_visitados"]
                if resultado is not None
                else None
            )
            linha_tabela[f"Caminho {algoritmo}"] = (
                resultado["vertices_no_caminho"]
                if resultado is not None
                else None
            )

        tabela.append(
            {
                campo: linha_tabela[campo]
                for campo in CAMPOS_TABELA_SECAO17
            }
        )

    return tabela


def exportar_csv(linhas, caminho):
    """Escreve linhas em CSV UTF-8 e devolve o caminho como Path."""
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)

    if not linhas:
        caminho.write_text("", encoding="utf-8")
        return caminho

    campos = list(linhas[0].keys())
    with caminho.open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=campos)
        escritor.writeheader()
        for linha in linhas:
            valores = {
                campo: (
                    ""
                    if valor is None
                    else round(valor, 6)
                    if isinstance(valor, float)
                    else valor
                )
                for campo, valor in linha.items()
            }
            escritor.writerow(valores)

    return caminho


def gerar_tabelas(registros, pasta="resultados/tabelas"):
    """Exporta registros brutos e tabelas por ambiente e perfil."""
    pasta = Path(pasta)
    caminhos = []

    if not registros:
        return caminhos

    caminhos.append(
        exportar_csv(
            registros,
            pasta / "registros_experimentos.csv",
        )
    )

    for experimento, nome_arquivo in (
        ("A", "experimento_a.csv"),
        ("B", "experimento_b.csv"),
    ):
        registros_experimento = [
            registro
            for registro in registros
            if registro["experimento"] == experimento
        ]
        if not registros_experimento:
            continue

        perfis = sorted(
            {registro["perfil"] for registro in registros_experimento},
            key=lambda perfil: (
                perfil not in ("original", "experimental"),
                ("original", "experimental").index(perfil)
                if perfil in ("original", "experimental")
                else perfil,
            ),
        )
        agregados_perfil = agregar_registros(
            registros_experimento,
            nivel="perfil",
        )

        for perfil in perfis:
            registros_perfil = [
                registro
                for registro in registros_experimento
                if registro["perfil"] == perfil
            ]
            agregados_ambiente = agregar_registros(
                registros_perfil,
                nivel="ambiente",
            )
            seeds_mapa = sorted(
                {registro["seed_mapa"] for registro in registros_perfil}
            )

            for seed in seeds_mapa:
                linhas_ambiente = [
                    linha
                    for linha in agregados_ambiente
                    if linha["seed_mapa"] == seed
                ]
                caminhos.append(
                    exportar_csv(
                        linhas_ambiente,
                        pasta
                        / "ambientes"
                        / f"experimento_{experimento.lower()}_{perfil}_seed{seed}.csv",
                    )
                )
                if experimento == "A":
                    caminhos.append(
                        exportar_csv(
                            tabela_secao17(
                                linhas_ambiente,
                                perfil=perfil,
                                seed_mapa=seed,
                            ),
                            pasta
                            / "secao17"
                            / f"secao17_experimento_a_{perfil}_seed{seed}.csv",
                        )
                    )

            linhas_perfil = [
                linha
                for linha in agregados_perfil
                if linha["perfil"] == perfil
            ]
            caminhos.append(
                exportar_csv(
                    linhas_perfil,
                    pasta
                    / "perfis"
                    / f"experimento_{experimento.lower()}_{perfil}.csv",
                )
            )
            if experimento == "A":
                caminhos.append(
                    exportar_csv(
                        tabela_secao17(
                            linhas_perfil,
                            perfil=perfil,
                        ),
                        pasta
                        / "secao17"
                        / f"secao17_experimento_a_{perfil}.csv",
                    )
                )

    return caminhos
