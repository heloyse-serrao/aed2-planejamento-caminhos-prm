"""Janela desktop para executar uma simulação PRM."""

from interface.buscas_demo import busca_bfs, busca_dfs, busca_dijkstra
from interface.controlador import executar_simulacao, linhas_resumo
from interface.entradas import ler_parametros


def obter_buscas():
    """Retorna as buscas temporárias para a demonstração da interface."""
    # Substituir pelas buscas reais do Guilherme quando estiverem disponíveis.
    return {
        "BFS": busca_bfs,
        "DFS": busca_dfs,
        "Dijkstra": busca_dijkstra,
    }


def main():
    import matplotlib

    matplotlib.use("TkAgg")

    import tkinter as tk
    from tkinter import ttk

    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
    from visualizacao.visualizacao import (
        CORES_ALGORITMOS,
        desenhar_ambiente,
        desenhar_caminho,
        desenhar_prm,
    )

    root = tk.Tk()
    root.title("Simulador PRM")
    root.geometry("1180x850")

    variaveis = {
        "perfil": tk.StringVar(value="original"),
        "seed_mapa": tk.StringVar(value="101"),
        "n": tk.StringVar(value="100"),
        "k": tk.StringVar(value="5"),
        "seed_prm": tk.StringVar(value="101"),
    }

    quadro_entradas = ttk.Frame(root, padding=8)
    quadro_entradas.pack(fill="x")

    ttk.Label(quadro_entradas, text="Perfil").grid(
        row=0, column=0, padx=4, sticky="w"
    )
    ttk.Combobox(
        quadro_entradas,
        textvariable=variaveis["perfil"],
        values=("original", "experimental"),
        state="readonly",
        width=16,
    ).grid(row=1, column=0, padx=4, sticky="ew")

    rotulos = (
        ("seed_mapa", "Seed do mapa"),
        ("n", "N"),
        ("k", "k"),
        ("seed_prm", "Seed do PRM"),
    )
    for coluna, (chave, rotulo) in enumerate(rotulos, start=1):
        ttk.Label(quadro_entradas, text=rotulo).grid(
            row=0, column=coluna, padx=4, sticky="w"
        )
        ttk.Entry(
            quadro_entradas,
            textvariable=variaveis[chave],
            width=14,
        ).grid(row=1, column=coluna, padx=4, sticky="ew")

    botao_executar = ttk.Button(quadro_entradas, text="Executar")
    botao_executar.grid(row=1, column=5, padx=8)

    estado = tk.StringVar(value="Preencha os parâmetros e execute.")
    ttk.Label(root, textvariable=estado, padding=(8, 2)).pack(
        fill="x"
    )

    figura = Figure(figsize=(11, 4), dpi=100)
    quadro_figura = ttk.Frame(root)
    quadro_figura.pack(fill="both", expand=True, padx=8, pady=4)
    canvas = FigureCanvasTkAgg(figura, master=quadro_figura)
    canvas.get_tk_widget().pack(fill="both", expand=True)

    colunas = (
        "algoritmo",
        "encontrou_caminho",
        "vertices_visitados",
        "vertices_no_caminho",
        "arestas_no_caminho",
        "distancia_total",
        "tempo_busca",
    )
    rotulos_tabela = (
        "Algoritmo",
        "Encontrou caminho",
        "Vértices visitados",
        "Vértices no caminho",
        "Arestas no caminho",
        "Distância total",
        "Tempo de busca (ms)",
    )
    quadro_tabela = ttk.Frame(root, padding=8)
    quadro_tabela.pack(fill="x")
    tabela = ttk.Treeview(
        quadro_tabela,
        columns=colunas,
        show="headings",
        height=4,
    )
    for coluna, rotulo in zip(colunas, rotulos_tabela):
        tabela.heading(coluna, text=rotulo)
        tabela.column(coluna, anchor="center", width=140)
    tabela.pack(fill="x")

    def desenhar_simulacao(simulacao, parametros):
        figura.clear()
        eixos = figura.subplots(1, 3)
        for ax, (algoritmo, resultado) in zip(
            eixos,
            simulacao["resultados"].items(),
        ):
            desenhar_ambiente(simulacao["mapa"], ax)
            desenhar_prm(simulacao["grafo"], ax)
            if resultado["encontrou_caminho"]:
                desenhar_caminho(
                    simulacao["grafo"],
                    resultado["caminho"],
                    CORES_ALGORITMOS[algoritmo],
                    algoritmo,
                    ax,
                )
            else:
                ax.text(
                    0.5,
                    0.5,
                    "Nenhum caminho encontrado",
                    transform=ax.transAxes,
                    ha="center",
                    va="center",
                )
            ax.set_title(algoritmo)
        figura.suptitle(
            f"Perfil {parametros[0]} | mapa seed {parametros[1]} | "
            f"N={parametros[2]} | k={parametros[3]} | "
            f"PRM seed={parametros[4]}"
        )
        figura.tight_layout(rect=(0, 0, 1, 0.93))
        canvas.draw()

    def executar():
        try:
            parametros = ler_parametros(
                variaveis["perfil"].get(),
                variaveis["seed_mapa"].get(),
                variaveis["n"].get(),
                variaveis["k"].get(),
                variaveis["seed_prm"].get(),
            )
            simulacao = executar_simulacao(
                *parametros,
                obter_buscas(),
            )
        except ValueError as erro:
            estado.set(str(erro))
            return

        for item in tabela.get_children():
            tabela.delete(item)
        for linha in linhas_resumo(simulacao):
            valores = [
                linha["algoritmo"],
                "Sim" if linha["encontrou_caminho"] else "Não",
                linha["vertices_visitados"],
                (
                    linha["vertices_no_caminho"]
                    if linha["vertices_no_caminho"] is not None
                    else "-"
                ),
                (
                    linha["arestas_no_caminho"]
                    if linha["arestas_no_caminho"] is not None
                    else "-"
                ),
                (
                    f'{linha["distancia_total"]:.3f}'
                    if linha["distancia_total"] is not None
                    else "-"
                ),
                f'{linha["tempo_busca"]:.3f}',
            ]
            tabela.insert("", "end", values=valores)

        desenhar_simulacao(simulacao, parametros)
        if not any(
            resultado["encontrou_caminho"]
            for resultado in simulacao["resultados"].values()
        ):
            estado.set("Nenhum caminho encontrado.")
        else:
            estado.set("Simulação executada.")

    botao_executar.configure(command=executar)

    def fechar():
        plt.close("all")
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", fechar)
    root.mainloop()


if __name__ == "__main__":
    main()
