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


def agregar_registros(registros):
    """Agrupa repetições e calcula médias e taxa de sucesso."""
    grupos = {}
    for registro in registros:
        chave = (
            registro["experimento"],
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
            "n": chave[1],
            "k": chave[2],
            "algoritmo": chave[3],
            "repeticoes": len(grupo),
            "taxa_sucesso": len(sucessos) / len(grupo),
        }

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
    linhas.sort(
        key=lambda linha: (
            linha["experimento"],
            linha["n"],
            linha["k"],
            ordem.get(linha["algoritmo"], len(ordem)),
            linha["algoritmo"],
        )
    )
    return linhas


def tabela_secao17(linhas_agregadas, experimento="A"):
    """Cria a tabela larga de comparação dos algoritmos por N."""
    grupos_por_n = {}
    for linha in linhas_agregadas:
        if linha["experimento"] != experimento:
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
    """Gera os CSVs agregados dos experimentos A e B disponíveis."""
    pasta = Path(pasta)
    caminhos = []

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

        agregados = agregar_registros(registros_experimento)
        caminhos.append(
            exportar_csv(
                agregados,
                pasta / nome_arquivo,
            )
        )

        if experimento == "A":
            caminhos.append(
                exportar_csv(
                    tabela_secao17(agregados),
                    pasta / "secao17_experimento_a.csv",
                )
            )

    return caminhos
