"""Gráficos experimentais por perfil e ambiente."""

from pathlib import Path
from math import isclose
from statistics import mean

import matplotlib.pyplot as plt

from visualizacao.visualizacao import CORES_ALGORITMOS


_ORDEM_ALGORITMOS = tuple(CORES_ALGORITMOS)
_ORDEM_PERFIS = {"original": 0, "experimental": 1}
_METRICAS_COMPARAVEIS_GRAFO = {
    "vertices",
    "arestas",
    "grau_medio",
}


def _salvar_grafico(fig, pasta, nome):
    """Cria a pasta, salva a figura em PNG e a fecha."""
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    caminho = pasta / nome
    try:
        fig.savefig(caminho, format="png", bbox_inches="tight")
    finally:
        plt.close(fig)
    return caminho


def _contexto(perfil, seed_mapa):
    """Devolve o rótulo e o sufixo do arquivo para o nível selecionado."""
    titulo = f"Perfil {perfil}"
    sufixo = f"_{perfil}"
    if seed_mapa is not None:
        titulo += f", seed {seed_mapa}"
        sufixo += f"_seed{seed_mapa}"
    return titulo, sufixo


def _selecionar_linhas(linhas, experimento, perfil, seed_mapa):
    """Filtra por experimento, perfil e nível de agregação."""
    linhas = list(linhas)
    if not any(linha.get("perfil") == perfil for linha in linhas):
        raise ValueError(f"Perfil {perfil!r} não encontrado nas linhas.")

    return [
        linha
        for linha in linhas
        if linha["experimento"] == experimento
        and linha["perfil"] == perfil
        and linha.get("seed_mapa") == seed_mapa
    ]


def _validar_configuracoes(linhas, eixo, outro_parametro):
    """Rejeita duplicatas e configurações diferentes no mesmo valor do eixo."""
    vistos = set()
    parametros_por_eixo = {}
    for linha in linhas:
        valor = linha[eixo]
        algoritmo = linha["algoritmo"]
        chave = (valor, algoritmo)
        if chave in vistos:
            raise ValueError(
                f"Mais de uma linha para {eixo}={valor} e "
                f"algoritmo={algoritmo}."
            )
        vistos.add(chave)
        parametros_por_eixo.setdefault(valor, set()).add(
            linha[outro_parametro]
        )

    if any(len(parametros) > 1 for parametros in parametros_por_eixo.values()):
        raise ValueError(
            f"Há configurações diferentes para o mesmo valor de {eixo}."
        )


def _ordenar_linhas(linhas, eixo):
    ordem = {
        algoritmo: indice
        for indice, algoritmo in enumerate(_ORDEM_ALGORITMOS)
    }
    return sorted(
        linhas,
        key=lambda linha: (
            linha[eixo],
            ordem.get(linha["algoritmo"], len(ordem)),
            linha["algoritmo"],
        ),
    )


def _metricas_grafo(linhas, eixo, metrica):
    """Obtém uma métrica compartilhada do grafo para cada valor do eixo."""
    valores = {}
    for linha in linhas:
        valores.setdefault(linha[eixo], []).append(linha[metrica])

    resultado = {}
    for valor, itens in valores.items():
        if (
            metrica in _METRICAS_COMPARAVEIS_GRAFO
            and any(not isclose(item, itens[0]) for item in itens[1:])
        ):
            raise ValueError(
                f"A métrica {metrica!r} diverge entre algoritmos "
                f"para {eixo}={valor}."
            )
        resultado[valor] = (
            mean(itens) if metrica == "tempo_construcao" else itens[0]
        )
    return resultado


def _configurar_eixo(ax, titulo, rotulo_x, rotulo_y, valores):
    ax.set_title(titulo)
    ax.set_xlabel(rotulo_x)
    ax.set_ylabel(rotulo_y)
    ax.set_xticks(valores)
    ax.grid(True, linestyle="--", linewidth=0.5, alpha=0.4)


def _plotar_linhas_algoritmos(ax, linhas, eixo, metrica, converter=None):
    por_algoritmo = {algoritmo: {} for algoritmo in _ORDEM_ALGORITMOS}
    for linha in _ordenar_linhas(linhas, eixo):
        algoritmo = linha["algoritmo"]
        if algoritmo not in por_algoritmo:
            continue
        valor = linha[metrica]
        if converter is not None:
            valor = converter(valor)
        por_algoritmo[algoritmo][linha[eixo]] = valor

    desenhadas = 0
    for algoritmo, dados in por_algoritmo.items():
        if not dados:
            continue
        desenhadas += 1
        valores = sorted(dados)
        ax.plot(
            valores,
            [dados[valor] for valor in valores],
            marker="o",
            color=CORES_ALGORITMOS[algoritmo],
            label=algoritmo,
        )
    if desenhadas > 1:
        ax.legend()


def _grafico_metrica_grafo(
    linhas,
    perfil,
    seed_mapa,
    pasta,
    metrica,
    titulo,
    rotulo_y,
    nome,
):
    selecionadas = _selecionar_linhas(linhas, "A", perfil, seed_mapa)
    _validar_configuracoes(selecionadas, "n", "k")
    dados = _metricas_grafo(selecionadas, "n", metrica)
    valores_n = sorted(dados)
    fig, ax = plt.subplots()
    ax.plot(
        valores_n,
        [dados[n] for n in valores_n],
        marker="o",
    )
    rotulo_perfil, sufixo = _contexto(perfil, seed_mapa)
    _configurar_eixo(
        ax,
        f"{titulo} — {rotulo_perfil}",
        "Número de amostras (N)",
        rotulo_y,
        valores_n,
    )
    return _salvar_grafico(fig, pasta, f"{nome}{sufixo}.png")


def grafico_amostras_arestas(
    linhas,
    perfil,
    seed_mapa=None,
    pasta="resultados/graficos",
):
    """Plota a média de arestas por N."""
    return _grafico_metrica_grafo(
        linhas,
        perfil,
        seed_mapa,
        pasta,
        "arestas",
        "Número de arestas por amostras",
        "Média de arestas",
        "amostras_arestas",
    )


def grafico_amostras_grau_medio(
    linhas,
    perfil,
    seed_mapa=None,
    pasta="resultados/graficos",
):
    """Plota o grau médio por N."""
    return _grafico_metrica_grafo(
        linhas,
        perfil,
        seed_mapa,
        pasta,
        "grau_medio",
        "Grau médio por amostras",
        "Grau médio",
        "amostras_grau_medio",
    )


def grafico_amostras_visitados(
    linhas,
    perfil,
    seed_mapa=None,
    pasta="resultados/graficos",
):
    """Plota vértices visitados por N e algoritmo."""
    selecionadas = _selecionar_linhas(linhas, "A", perfil, seed_mapa)
    _validar_configuracoes(selecionadas, "n", "k")
    valores_n = sorted({linha["n"] for linha in selecionadas})
    fig, ax = plt.subplots()
    _plotar_linhas_algoritmos(
        ax,
        selecionadas,
        "n",
        "vertices_visitados",
    )
    rotulo_perfil, sufixo = _contexto(perfil, seed_mapa)
    _configurar_eixo(
        ax,
        f"Vértices visitados por algoritmo e amostras — {rotulo_perfil}",
        "Número de amostras (N)",
        "Média de vértices visitados",
        valores_n,
    )
    return _salvar_grafico(
        fig,
        pasta,
        f"amostras_visitados{sufixo}.png",
    )


def grafico_amostras_distancia(
    linhas,
    perfil,
    seed_mapa=None,
    pasta="resultados/graficos",
):
    """Plota distâncias válidas por N e algoritmo."""
    selecionadas = _selecionar_linhas(linhas, "A", perfil, seed_mapa)
    _validar_configuracoes(selecionadas, "n", "k")
    validas = [
        linha
        for linha in selecionadas
        if linha["distancia_total"] is not None
    ]
    valores_n = sorted({linha["n"] for linha in selecionadas})
    fig, ax = plt.subplots()
    _plotar_linhas_algoritmos(
        ax,
        validas,
        "n",
        "distancia_total",
    )
    if not validas:
        ax.text(
            0.5,
            0.5,
            "Nenhum caminho encontrado",
            transform=ax.transAxes,
            ha="center",
            va="center",
        )
    rotulo_perfil, sufixo = _contexto(perfil, seed_mapa)
    _configurar_eixo(
        ax,
        f"Distância dos caminhos por amostras — {rotulo_perfil}",
        "Número de amostras (N)",
        "Distância média",
        valores_n,
    )
    return _salvar_grafico(
        fig,
        pasta,
        f"amostras_distancia{sufixo}.png",
    )


def grafico_amostras_tempo_construcao(
    linhas,
    perfil,
    seed_mapa=None,
    pasta="resultados/graficos",
):
    """Plota o tempo de construção em milissegundos por N."""
    selecionadas = _selecionar_linhas(linhas, "A", perfil, seed_mapa)
    _validar_configuracoes(selecionadas, "n", "k")
    dados = _metricas_grafo(selecionadas, "n", "tempo_construcao")
    valores_n = sorted(dados)
    fig, ax = plt.subplots()
    ax.plot(
        valores_n,
        [dados[n] * 1000 for n in valores_n],
        marker="o",
    )
    rotulo_perfil, sufixo = _contexto(perfil, seed_mapa)
    _configurar_eixo(
        ax,
        f"Tempo de construção por amostras — {rotulo_perfil}",
        "Número de amostras (N)",
        "Tempo de construção (ms)",
        valores_n,
    )
    return _salvar_grafico(
        fig,
        pasta,
        f"amostras_tempo_construcao{sufixo}.png",
    )


def grafico_amostras_tempo_busca(
    linhas,
    perfil,
    seed_mapa=None,
    pasta="resultados/graficos",
):
    """Plota tempos de busca em milissegundos por algoritmo e N."""
    selecionadas = _selecionar_linhas(linhas, "A", perfil, seed_mapa)
    _validar_configuracoes(selecionadas, "n", "k")
    valores_n = sorted({linha["n"] for linha in selecionadas})
    fig, ax = plt.subplots()
    _plotar_linhas_algoritmos(
        ax,
        selecionadas,
        "n",
        "tempo_busca",
        converter=lambda tempo: tempo * 1000,
    )
    rotulo_perfil, sufixo = _contexto(perfil, seed_mapa)
    _configurar_eixo(
        ax,
        f"Tempo de busca por algoritmo e amostras — {rotulo_perfil}",
        "Número de amostras (N)",
        "Tempo de busca (ms)",
        valores_n,
    )
    return _salvar_grafico(
        fig,
        pasta,
        f"amostras_tempo_busca{sufixo}.png",
    )


def grafico_k_conectividade(
    linhas,
    perfil,
    seed_mapa=None,
    pasta="resultados/graficos",
):
    """Compara conectividade e métricas do grafo em função de k."""
    selecionadas = _selecionar_linhas(linhas, "B", perfil, seed_mapa)
    _validar_configuracoes(selecionadas, "k", "n")
    valores_k = sorted({linha["k"] for linha in selecionadas})
    taxas = {}
    for linha in selecionadas:
        taxas.setdefault(linha["k"], []).append(linha["taxa_sucesso"])
    taxas_medias = {
        k: mean(valores) for k, valores in taxas.items()
    }
    graus = _metricas_grafo(selecionadas, "k", "grau_medio")
    arestas = _metricas_grafo(selecionadas, "k", "arestas")

    fig, eixos = plt.subplots(1, 3, figsize=(15, 5))
    eixos[0].plot(
        valores_k,
        [taxas_medias[k] for k in valores_k],
        marker="o",
    )
    eixos[0].set_title("Taxa de sucesso")
    eixos[0].set_ylabel("Taxa de sucesso")
    eixos[0].set_ylim(0, 1.05)

    eixos[1].plot(
        valores_k,
        [graus[k] for k in valores_k],
        marker="o",
    )
    eixos[1].set_title("Grau médio")
    eixos[1].set_ylabel("Grau médio")

    eixos[2].plot(
        valores_k,
        [arestas[k] for k in valores_k],
        marker="o",
    )
    eixos[2].set_title("Arestas")
    eixos[2].set_ylabel("Média de arestas")

    rotulo_perfil, sufixo = _contexto(perfil, seed_mapa)
    for ax in eixos:
        ax.set_xlabel("Número de vizinhos (k)")
        ax.set_xticks(valores_k)
        ax.grid(True, linestyle="--", linewidth=0.5, alpha=0.4)
    fig.suptitle(f"Influência de k na conectividade — {rotulo_perfil}")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    return _salvar_grafico(
        fig,
        pasta,
        f"k_conectividade{sufixo}.png",
    )


def gerar_graficos_n(
    linhas,
    perfil,
    seed_mapa=None,
    pasta="resultados/graficos",
):
    """Gera os três primeiros gráficos do experimento A."""
    linhas = list(linhas)
    selecionadas = _selecionar_linhas(linhas, "A", perfil, seed_mapa)
    if not selecionadas:
        return []
    return [
        grafico_amostras_arestas(linhas, perfil, seed_mapa, pasta),
        grafico_amostras_grau_medio(linhas, perfil, seed_mapa, pasta),
        grafico_amostras_visitados(linhas, perfil, seed_mapa, pasta),
    ]


def gerar_graficos_restantes(
    linhas,
    perfil,
    seed_mapa=None,
    pasta="resultados/graficos",
):
    """Gera os gráficos restantes dos experimentos disponíveis."""
    linhas = list(linhas)
    caminhos = []
    if _selecionar_linhas(linhas, "A", perfil, seed_mapa):
        caminhos.extend(
            [
                grafico_amostras_distancia(
                    linhas, perfil, seed_mapa, pasta
                ),
                grafico_amostras_tempo_construcao(
                    linhas, perfil, seed_mapa, pasta
                ),
                grafico_amostras_tempo_busca(
                    linhas, perfil, seed_mapa, pasta
                ),
            ]
        )
    if _selecionar_linhas(linhas, "B", perfil, seed_mapa):
        caminhos.append(
            grafico_k_conectividade(linhas, perfil, seed_mapa, pasta)
        )
    return caminhos


def _perfis_ordenados(perfis):
    return sorted(
        perfis,
        key=lambda perfil: (
            _ORDEM_PERFIS.get(perfil, len(_ORDEM_PERFIS)),
            perfil,
        ),
    )


def _dados_comparacao(linhas, experimento, eixo, outro_parametro):
    por_perfil = {}
    for perfil in _perfis_ordenados(
        {linha["perfil"] for linha in linhas}
    ):
        selecionadas = [
            linha
            for linha in linhas
            if linha["perfil"] == perfil
            and linha["experimento"] == experimento
            and linha.get("seed_mapa") is None
        ]
        if not selecionadas:
            continue
        _validar_configuracoes(selecionadas, eixo, outro_parametro)
        por_perfil[perfil] = selecionadas
    return por_perfil


def _grafico_comparacao(
    dados_por_perfil,
    eixo,
    rotulo_x,
    titulo,
    nome,
    pasta,
):
    perfis = list(dados_por_perfil)
    if len(perfis) < 2:
        return None

    valores = sorted(
        {
            linha[eixo]
            for linhas in dados_por_perfil.values()
            for linha in linhas
        }
    )
    fig, eixos = plt.subplots(1, 2, figsize=(12, 5))
    for perfil, linhas in dados_por_perfil.items():
        taxas = {}
        for linha in linhas:
            taxas.setdefault(linha[eixo], []).append(
                linha["taxa_sucesso"]
            )
        taxas_medias = {
            valor: mean(itens) for valor, itens in taxas.items()
        }
        arestas = _metricas_grafo(linhas, eixo, "arestas")
        x_taxas = sorted(taxas_medias)
        x_arestas = sorted(arestas)
        eixos[0].plot(
            x_taxas,
            [taxas_medias[valor] for valor in x_taxas],
            marker="o",
            label=perfil,
        )
        eixos[1].plot(
            x_arestas,
            [arestas[valor] for valor in x_arestas],
            marker="o",
            label=perfil,
        )

    eixos[0].set_title("Taxa de sucesso")
    eixos[0].set_ylabel("Taxa de sucesso")
    eixos[0].set_ylim(0, 1.05)
    eixos[1].set_title("Arestas")
    eixos[1].set_ylabel("Média de arestas")
    for ax in eixos:
        ax.set_xlabel(rotulo_x)
        ax.set_xticks(valores)
        ax.grid(True, linestyle="--", linewidth=0.5, alpha=0.4)
        ax.legend()
    fig.suptitle(titulo)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    return _salvar_grafico(fig, pasta, nome)


def grafico_comparacao_perfis(linhas_perfil, pasta):
    """Gera comparações N e k quando há dados de dois ou mais perfis."""
    linhas_perfil = [
        linha
        for linha in linhas_perfil
        if linha.get("seed_mapa") is None
    ]
    caminhos = []
    dados_n = _dados_comparacao(linhas_perfil, "A", "n", "k")
    caminho_n = _grafico_comparacao(
        dados_n,
        "n",
        "Número de amostras (N)",
        "Comparação entre perfis por amostras",
        "comparacao_perfis_n.png",
        pasta,
    )
    if caminho_n is not None:
        caminhos.append(caminho_n)

    dados_k = _dados_comparacao(linhas_perfil, "B", "k", "n")
    caminho_k = _grafico_comparacao(
        dados_k,
        "k",
        "Número de vizinhos (k)",
        "Comparação entre perfis por k",
        "comparacao_perfis_k.png",
        pasta,
    )
    if caminho_k is not None:
        caminhos.append(caminho_k)
    return caminhos


def gerar_todos_graficos(
    linhas_perfil,
    linhas_ambiente=None,
    pasta="resultados/graficos",
):
    """Gera gráficos por perfil, ambiente e comparação entre perfis."""
    linhas_perfil = list(linhas_perfil)
    pasta = Path(pasta)
    caminhos = []

    perfis = _perfis_ordenados(
        {
            linha["perfil"]
            for linha in linhas_perfil
            if linha.get("seed_mapa") is None
        }
    )
    for perfil in perfis:
        dados = [
            linha
            for linha in linhas_perfil
            if linha["perfil"] == perfil
            and linha.get("seed_mapa") is None
        ]
        destino = pasta / "perfis" / perfil
        caminhos.extend(gerar_graficos_n(dados, perfil, pasta=destino))
        caminhos.extend(
            gerar_graficos_restantes(dados, perfil, pasta=destino)
        )

    if linhas_ambiente is not None:
        linhas_ambiente = list(linhas_ambiente)
        ambientes = sorted(
            {
                (linha["perfil"], linha["seed_mapa"])
                for linha in linhas_ambiente
                if linha.get("seed_mapa") is not None
            },
            key=lambda ambiente: (
                _ORDEM_PERFIS.get(
                    ambiente[0], len(_ORDEM_PERFIS)
                ),
                ambiente[0],
                ambiente[1],
            ),
        )
        for perfil, seed_mapa in ambientes:
            dados = [
                linha
                for linha in linhas_ambiente
                if linha["perfil"] == perfil
                and linha.get("seed_mapa") == seed_mapa
            ]
            destino = (
                pasta
                / "ambientes"
                / f"{perfil}_seed{seed_mapa}"
            )
            caminhos.extend(
                gerar_graficos_n(
                    dados,
                    perfil,
                    seed_mapa,
                    destino,
                )
            )
            caminhos.extend(
                gerar_graficos_restantes(
                    dados,
                    perfil,
                    seed_mapa,
                    destino,
                )
            )

    caminhos.extend(grafico_comparacao_perfis(linhas_perfil, pasta))
    return caminhos
