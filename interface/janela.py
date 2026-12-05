"""Interface desktop para executar e inspecionar simulações PRM."""

import queue
import random
import threading
import time
import traceback

from interface.buscas_demo import busca_bfs, busca_dfs, busca_dijkstra
from interface.controlador import executar_simulacao, linhas_resumo
from interface.entradas import ler_parametros, validar_campos
from interface.temas import clarear, obter_paleta


def obter_buscas():
    """Retorna as buscas temporárias para a demonstração da interface."""
    # Substituir pelas buscas reais do Guilherme quando estiverem disponíveis.
    return {
        "BFS": busca_bfs,
        "DFS": busca_dfs,
        "Dijkstra": busca_dijkstra,
    }


def main():
    import customtkinter as ctk
    import matplotlib

    matplotlib.use("TkAgg")

    import tkinter as tk
    from pathlib import Path
    from tkinter import filedialog, ttk

    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import (
        FigureCanvasTkAgg,
        NavigationToolbar2Tk,
    )
    from matplotlib.collections import LineCollection
    from matplotlib.figure import Figure
    from visualizacao.visualizacao import (
        CORES_ALGORITMOS,
        desenhar_ambiente,
        desenhar_caminho,
    )

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    root = ctk.CTk()
    root.title("Planejador de caminhos PRM")
    root.geometry("1440x920")
    root.minsize(1120, 760)
    root.grid_columnconfigure(0, weight=1)
    root.grid_rowconfigure(0, weight=1)

    escuro = tk.BooleanVar(value=True)
    paleta_atual = {"valor": obter_paleta("escuro")}
    estado_atual = {
        "mensagem": "Pronto. Defina os parâmetros e clique em Executar.",
        "tipo": "info",
    }
    estado_execucao = {"ocupado": False, "fechando": False}
    fila_resultados = queue.Queue()
    ultima_simulacao = {"valor": None}
    algoritmo_selecionado = {"valor": None}

    layout = ctk.CTkFrame(root, corner_radius=0)
    layout.grid(row=0, column=0, sticky="nsew")
    layout.grid_columnconfigure(1, weight=1)
    layout.grid_rowconfigure(0, weight=1)

    sidebar = ctk.CTkFrame(layout, width=292, corner_radius=10)
    sidebar.grid(row=0, column=0, sticky="nsew", padx=(12, 7), pady=12)
    sidebar.grid_propagate(False)
    sidebar.grid_columnconfigure(0, weight=1)
    sidebar.grid_rowconfigure(1, weight=1)

    ctk.CTkLabel(
        sidebar,
        text="Parâmetros",
        anchor="w",
        font=("Segoe UI", 18, "bold"),
    ).grid(row=0, column=0, sticky="ew", padx=14, pady=(13, 5))

    valores_padrao = {
        "perfil": "original",
        "seed_mapa": "101",
        "n": "100",
        "k": "5",
        "seed_prm": "101",
    }
    variaveis = {
        campo: tk.StringVar(value=valor)
        for campo, valor in valores_padrao.items()
    }
    controles = {}
    erros_campos = {}
    ajudas_campos = {}

    formulario = ctk.CTkFrame(sidebar, fg_color="transparent")
    formulario.grid(row=1, column=0, sticky="new", padx=8, pady=2)
    formulario.grid_columnconfigure(0, weight=1)
    definicoes_campos = (
        ("perfil", "Perfil", "Seleciona o cenário do mapa."),
        ("seed_mapa", "Seed do mapa", "Reproduz o mesmo ambiente."),
        ("n", "Quantidade de amostras (N)", "Quantos pontos o PRM sorteia."),
        ("k", "Vizinhos por vértice (k)", "Vizinhos candidatos por ponto."),
        ("seed_prm", "Seed do PRM", "Reproduz amostras e conexões."),
    )

    for indice, (campo, rotulo, ajuda) in enumerate(definicoes_campos):
        bloco = ctk.CTkFrame(formulario, fg_color="transparent")
        bloco.grid(row=indice, column=0, sticky="ew", padx=4, pady=2)
        bloco.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            bloco,
            text=rotulo,
            anchor="w",
            font=("Segoe UI", 12, "bold"),
        ).grid(row=0, column=0, columnspan=2, sticky="ew", pady=(1, 2))

        if campo == "perfil":
            controle = ctk.CTkComboBox(
                bloco,
                values=("original", "experimental"),
                variable=variaveis[campo],
                state="readonly",
                height=32,
                border_color="#AAB4C0",
            )
            controle.grid(row=1, column=0, columnspan=2, sticky="ew")
        elif campo == "seed_prm":
            controle = ctk.CTkEntry(
                bloco,
                textvariable=variaveis[campo],
                height=32,
                border_color="#AAB4C0",
            )
            controle.grid(row=1, column=0, sticky="ew")
            ctk.CTkButton(
                bloco,
                text="Sortear",
                width=72,
                height=32,
                command=lambda var=variaveis[campo]: var.set(
                    str(random.SystemRandom().randint(0, 999999))
                ),
            ).grid(row=1, column=1, padx=(5, 0))
        else:
            controle = ctk.CTkEntry(
                bloco,
                textvariable=variaveis[campo],
                height=32,
                border_color="#AAB4C0",
            )
            controle.grid(row=1, column=0, columnspan=2, sticky="ew")

        label_erro = ctk.CTkLabel(
            bloco,
            text="",
            anchor="w",
            justify="left",
            wraplength=258,
            font=("Segoe UI", 10),
        )
        label_erro.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(2, 0))
        label_erro.grid_remove()
        label_ajuda = ctk.CTkLabel(
            bloco,
            text=ajuda,
            anchor="w",
            font=("Segoe UI", 12),
        )
        label_ajuda.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(2, 0))
        controles[campo] = controle
        erros_campos[campo] = label_erro
        ajudas_campos[campo] = label_ajuda

    botoes_parametros = ctk.CTkFrame(sidebar, fg_color="transparent")
    botoes_parametros.grid(
        row=2,
        column=0,
        sticky="sew",
        padx=12,
        pady=(5, 12),
    )
    botoes_parametros.grid_columnconfigure(0, weight=1)
    botao_executar = ctk.CTkButton(
        botoes_parametros,
        text="Executar",
        height=38,
        font=("Segoe UI", 12, "bold"),
    )
    botao_executar.grid(row=0, column=0, sticky="ew", pady=(0, 6))
    botao_restaurar = ctk.CTkButton(
        botoes_parametros,
        text="Restaurar padrões",
        height=34,
        fg_color="transparent",
        border_width=1,
    )
    botao_restaurar.grid(row=1, column=0, sticky="ew")

    conteudo = ctk.CTkFrame(layout, corner_radius=10)
    conteudo.grid(row=0, column=1, sticky="nsew", padx=(7, 12), pady=12)
    conteudo.grid_columnconfigure(0, weight=1)
    conteudo.grid_rowconfigure(1, weight=3)
    conteudo.grid_rowconfigure(2, weight=2)

    faixa_visual = ctk.CTkFrame(conteudo, corner_radius=9)
    faixa_visual.grid(row=0, column=0, sticky="ew", padx=8, pady=(8, 5))
    faixa_visual.grid_columnconfigure(6, weight=1)
    ctk.CTkLabel(
        faixa_visual,
        text="Exibir",
        font=("Segoe UI", 12, "bold"),
    ).grid(row=0, column=0, padx=(10, 4), pady=8)

    variaveis_exibicao = {
        algoritmo: tk.BooleanVar(value=True)
        for algoritmo in CORES_ALGORITMOS
    }
    variaveis_exibicao.update(
        {
            "arestas": tk.BooleanVar(value=True),
            "vertices": tk.BooleanVar(value=True),
        }
    )
    caixas_algoritmos = {}
    for coluna, (algoritmo, cor) in enumerate(
        CORES_ALGORITMOS.items(),
        start=1,
    ):
        caixa = ctk.CTkCheckBox(
            faixa_visual,
            text=algoritmo,
            variable=variaveis_exibicao[algoritmo],
            checkbox_width=18,
            checkbox_height=18,
            command=lambda: redesenhar_atual(),
        )
        caixa.grid(row=0, column=coluna, padx=4, pady=8)
        caixas_algoritmos[algoritmo] = caixa

    ctk.CTkCheckBox(
        faixa_visual,
        text="Arestas do PRM",
        variable=variaveis_exibicao["arestas"],
        checkbox_width=18,
        checkbox_height=18,
        command=lambda: redesenhar_atual(),
    ).grid(row=0, column=4, padx=4, pady=8)
    ctk.CTkCheckBox(
        faixa_visual,
        text="Vértices do PRM",
        variable=variaveis_exibicao["vertices"],
        checkbox_width=18,
        checkbox_height=18,
        command=lambda: redesenhar_atual(),
    ).grid(row=0, column=5, padx=4, pady=8)

    def mostrar_ajuda():
        janela_ajuda = ctk.CTkToplevel(root)
        janela_ajuda.title("Ajuda — Simulador PRM")
        janela_ajuda.geometry("560x400")
        janela_ajuda.transient(root)
        janela_ajuda.grab_set()
        ctk.CTkLabel(
            janela_ajuda,
            text="Como usar o simulador",
            font=("Segoe UI", 17, "bold"),
        ).pack(anchor="w", padx=18, pady=(18, 8))
        texto = (
            "• N é a quantidade de amostras aleatórias do PRM.\n"
            "• k define quantos vizinhos candidatos cada vértice considera.\n"
            "• O perfil original ou experimental escolhe os obstáculos do mapa.\n"
            "• Seed do mapa reproduz o ambiente; seed do PRM reproduz a rede.\n"
            "• BFS usa azul, DFS usa laranja e Dijkstra usa rosa.\n"
            "• Ative o modo escuro no interruptor ao lado dos controles de exibição.\n"
            "• Selecione uma linha para destacar o caminho daquele algoritmo.\n"
            "• Enter executa; Ctrl+S exporta PNG; F1 abre esta ajuda."
        )
        ctk.CTkLabel(
            janela_ajuda,
            text=texto,
            justify="left",
            anchor="w",
            wraplength=510,
            font=("Segoe UI", 12),
        ).pack(fill="both", expand=True, padx=18, pady=8)
        ctk.CTkButton(
            janela_ajuda,
            text="Fechar",
            command=janela_ajuda.destroy,
        ).pack(anchor="e", padx=18, pady=(4, 16))

    def exportar_png():
        if ultima_simulacao["valor"] is None:
            atualizar_estado(
                "Execute uma simulação antes de exportar o mapa.",
                "error",
            )
            return
        caminho = filedialog.asksaveasfilename(
            parent=root,
            title="Exportar mapa como PNG",
            initialdir=str(Path.home()),
            defaultextension=".png",
            filetypes=(("Imagem PNG", "*.png"),),
        )
        if not caminho:
            return
        try:
            figura.savefig(caminho, format="png", bbox_inches="tight")
        except (OSError, ValueError) as erro:
            atualizar_estado(f"Falha ao exportar PNG: {erro}", "error")
            return
        atualizar_estado(f"PNG exportado: {caminho}", "success")

    ctk.CTkButton(
        faixa_visual,
        text="Exportar PNG...",
        command=exportar_png,
        height=30,
        width=118,
    ).grid(row=0, column=7, padx=4, pady=6)
    ctk.CTkButton(
        faixa_visual,
        text="Ajuda",
        command=mostrar_ajuda,
        height=30,
        width=72,
        fg_color="transparent",
        border_width=1,
    ).grid(row=0, column=8, padx=4, pady=6)

    ctk.CTkSwitch(
        faixa_visual,
        text="Modo escuro",
        variable=escuro,
        onvalue=True,
        offvalue=False,
        command=lambda: aplicar_modo(),
        width=105,
    ).grid(row=0, column=9, padx=(6, 10), pady=6)

    quadro_mapa = ctk.CTkFrame(conteudo, corner_radius=9)
    quadro_mapa.grid(row=1, column=0, sticky="nsew", padx=8, pady=5)
    quadro_mapa.grid_columnconfigure(0, weight=1)
    quadro_mapa.grid_rowconfigure(0, weight=1)
    figura = Figure(figsize=(10, 6), dpi=100)
    ax = figura.add_subplot(111)
    canvas = FigureCanvasTkAgg(figura, master=quadro_mapa)
    canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")

    quadro_toolbar = ctk.CTkFrame(
        quadro_mapa,
        corner_radius=0,
        fg_color="#ececec",
    )
    quadro_toolbar.grid(row=1, column=0, sticky="ew")
    toolbar = NavigationToolbar2Tk(
        canvas,
        quadro_toolbar,
        pack_toolbar=False,
    )
    toolbar.configure(background="#ececec")
    toolbar.update()
    toolbar.pack(side="top", fill="x")

    quadro_tabela = ctk.CTkFrame(conteudo, corner_radius=9)
    quadro_tabela.grid(row=2, column=0, sticky="nsew", padx=8, pady=(5, 8))
    quadro_tabela.grid_columnconfigure(0, weight=1)
    quadro_tabela.grid_rowconfigure(1, weight=1)
    ctk.CTkLabel(
        quadro_tabela,
        text="Resultados das buscas",
        anchor="w",
        font=("Segoe UI", 14, "bold"),
    ).grid(row=0, column=0, sticky="ew", padx=12, pady=(9, 4))

    estilo = ttk.Style(root)
    estilo.theme_use("clam")
    colunas = (
        "algoritmo",
        "encontrou_caminho",
        "vertices_visitados",
        "vertices_no_caminho",
        "arestas_no_caminho",
        "distancia_total",
        "tempo_busca",
    )
    rotulos_colunas = (
        "Algoritmo",
        "Encontrou caminho",
        "Vértices visitados",
        "Vértices no caminho",
        "Arestas no caminho",
        "Distância total",
        "Tempo (ms)",
    )
    tabela = ttk.Treeview(
        quadro_tabela,
        columns=colunas,
        show="headings",
        height=3,
        selectmode="browse",
    )
    for coluna, rotulo in zip(colunas, rotulos_colunas):
        tabela.heading(coluna, text=rotulo)
        tabela.column(
            coluna,
            anchor="center",
            width=135,
            minwidth=80,
            stretch=True,
        )
    tabela.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))

    status_frame = ctk.CTkFrame(root, corner_radius=0, height=40)
    status_frame.grid(row=1, column=0, sticky="ew")
    status_frame.grid_columnconfigure(1, weight=1)
    icone_estado = ctk.CTkLabel(
        status_frame,
        text="●",
        width=28,
        font=("Segoe UI", 14, "bold"),
    )
    icone_estado.grid(row=0, column=0, padx=(14, 4), pady=7)
    texto_estado = ctk.CTkLabel(
        status_frame,
        text="",
        anchor="w",
        font=("Segoe UI", 12),
    )
    texto_estado.grid(row=0, column=1, sticky="ew", padx=(0, 14), pady=7)

    def cor_algoritmo(algoritmo):
        cor = CORES_ALGORITMOS[algoritmo]
        return clarear(cor, 0.48) if escuro.get() else cor

    def atualizar_estado(mensagem, tipo="info"):
        estado_atual["mensagem"] = mensagem
        estado_atual["tipo"] = tipo
        cores = {
            "info": paleta_atual["valor"]["texto_secundario"],
            "busy": paleta_atual["valor"]["destaque"],
            "success": paleta_atual["valor"]["destaque"],
            "error": paleta_atual["valor"]["erro"],
        }
        icones = {
            "info": "●",
            "busy": "…",
            "success": "✓",
            "error": "!",
        }
        icone_estado.configure(
            text=icones[tipo],
            text_color=cores[tipo],
        )
        texto_estado.configure(
            text=mensagem,
            text_color=paleta_atual["valor"]["texto"],
        )

    def aplicar_estilo_figura():
        paleta = paleta_atual["valor"]
        figura.set_facecolor(paleta["fundo_figura"])
        ax.set_facecolor(paleta["fundo_eixos"])
        ax.tick_params(colors=paleta["texto_figura"])
        ax.xaxis.label.set_color(paleta["texto_figura"])
        ax.yaxis.label.set_color(paleta["texto_figura"])
        ax.title.set_color(paleta["texto_figura"])
        for spine in ax.spines.values():
            spine.set_color(paleta["borda"])
        ax.grid(
            True,
            color=paleta["grade"],
            linestyle="--",
            linewidth=0.5,
            alpha=0.55,
        )
        legenda = ax.get_legend()
        if legenda is not None:
            legenda.get_frame().set_facecolor(paleta["superficie"])
            legenda.get_frame().set_edgecolor(paleta["borda"])
            for texto in legenda.get_texts():
                texto.set_color(paleta["texto"])

    def desenhar_simulacao(reset_zoom=False):
        simulacao = ultima_simulacao["valor"]
        limites_x = ax.get_xlim()
        limites_y = ax.get_ylim()
        tinha_simulacao = simulacao is not None
        ax.clear()
        paleta = paleta_atual["valor"]
        figura.set_facecolor(paleta["fundo_figura"])
        ax.set_facecolor(paleta["fundo_eixos"])

        if simulacao is None:
            ax.set_axis_off()
            ax.text(
                0.5,
                0.5,
                "Execute uma simulação para visualizar o mapa.",
                transform=ax.transAxes,
                ha="center",
                va="center",
                color=paleta["texto_secundario"],
            )
            canvas.draw_idle()
            return

        ax.set_axis_on()
        desenhar_ambiente(simulacao["mapa"], ax)
        for obstaculo in ax.patches:
            obstaculo.set_facecolor(paleta["superficie"])
            obstaculo.set_edgecolor(paleta["borda"])

        if len(ax.collections) >= 2:
            ax.collections[0].set_facecolor(paleta["destaque"])
            ax.collections[0].set_edgecolor(paleta["destaque"])
            ax.collections[1].set_facecolor(paleta["erro"])
            ax.collections[1].set_edgecolor(paleta["erro"])
        for anotacao in ax.texts:
            if anotacao.get_text() == "S":
                anotacao.set_color(paleta["destaque"])
            elif anotacao.get_text() == "G":
                anotacao.set_color(paleta["erro"])

        grafo = simulacao["grafo"]
        if variaveis_exibicao["arestas"].get():
            segmentos = [
                (grafo.vertices[origem], grafo.vertices[destino])
                for origem, vizinhos in grafo.adjacencias.items()
                for destino, _ in vizinhos
                if origem < destino
            ]
            if segmentos:
                ax.add_collection(
                    LineCollection(
                        segmentos,
                        colors=paleta["aresta_prm"],
                        linewidths=0.7,
                        label="Arestas do PRM",
                        zorder=1,
                    )
                )

        if variaveis_exibicao["vertices"].get():
            coordenadas = list(grafo.vertices.values())
            ax.scatter(
                [ponto[0] for ponto in coordenadas],
                [ponto[1] for ponto in coordenadas],
                color=paleta["vertice_prm"],
                s=12,
                label="Vértices do PRM",
                zorder=2,
            )

        selecionado = algoritmo_selecionado["valor"]
        for algoritmo, resultado in simulacao["resultados"].items():
            if not variaveis_exibicao[algoritmo].get():
                continue
            if not resultado["encontrou_caminho"]:
                continue
            antes = len(ax.lines)
            desenhar_caminho(
                grafo,
                resultado["caminho"],
                cor_algoritmo(algoritmo),
                algoritmo,
                ax,
            )
            for linha in ax.lines[antes:]:
                if selecionado is None:
                    linha.set_linewidth(2.8)
                    linha.set_alpha(1.0)
                elif algoritmo == selecionado:
                    linha.set_linewidth(4.2)
                    linha.set_alpha(1.0)
                else:
                    linha.set_linewidth(1.4)
                    linha.set_alpha(0.18)

        legenda = ax.get_legend()
        if legenda is not None:
            legenda.remove()
        handles, rotulos = ax.get_legend_handles_labels()
        handles_visiveis = []
        rotulos_visiveis = []
        vistos = set()
        for handle, rotulo in zip(handles, rotulos):
            if not rotulo or rotulo.startswith("_") or rotulo in vistos:
                continue
            vistos.add(rotulo)
            handles_visiveis.append(handle)
            rotulos_visiveis.append(rotulo)
        if handles_visiveis:
            legenda = ax.legend(
                handles_visiveis,
                rotulos_visiveis,
                loc="upper center",
                bbox_to_anchor=(0.5, -0.08),
                ncol=min(5, len(rotulos_visiveis)),
                fontsize=9,
            )
            legenda.get_frame().set_facecolor(paleta["superficie"])
            legenda.get_frame().set_edgecolor(paleta["borda"])
            for texto in legenda.get_texts():
                texto.set_color(paleta["texto"])

        ax.set_title("Ambiente, PRM e caminhos")
        ax.set_xlim(-3, simulacao["mapa"]["largura"] + 3)
        ax.set_ylim(-3, simulacao["mapa"]["altura"] + 3)
        ax.set_aspect("equal", adjustable="box")
        if tinha_simulacao and not reset_zoom:
            ax.set_xlim(limites_x)
            ax.set_ylim(limites_y)
        aplicar_estilo_figura()
        figura.tight_layout(rect=(0, 0.08, 1, 1))
        canvas.draw_idle()

    def aplicar_estilo_tabela():
        paleta = paleta_atual["valor"]
        estilo.configure(
            "Treeview",
            rowheight=32,
            font=("Segoe UI", 10),
            background=paleta["superficie"],
            fieldbackground=paleta["superficie"],
            foreground=paleta["texto"],
            bordercolor=paleta["borda"],
        )
        estilo.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            background=paleta["fundo"],
            foreground=paleta["texto"],
        )
        estilo.map(
            "Treeview",
            background=[("selected", paleta["destaque"])],
            foreground=[("selected", paleta["fundo"])],
        )
        for algoritmo in CORES_ALGORITMOS:
            tabela.tag_configure(
                algoritmo,
                foreground=cor_algoritmo(algoritmo),
            )

    def aplicar_modo():
        modo = "escuro" if escuro.get() else "claro"
        ctk.set_appearance_mode(modo)
        paleta_atual["valor"] = obter_paleta(modo)
        for ajuda in ajudas_campos.values():
            ajuda.configure(
                text_color=paleta_atual["valor"]["texto_secundario"]
            )
        for campo, label in erros_campos.items():
            label.configure(text_color=paleta_atual["valor"]["erro"])
        for algoritmo, caixa in caixas_algoritmos.items():
            cor = cor_algoritmo(algoritmo)
            caixa.configure(
                text_color=cor,
                fg_color=cor,
                hover_color=cor,
            )
        aplicar_estilo_tabela()
        atualizar_estado(
            estado_atual["mensagem"],
            estado_atual["tipo"],
        )
        desenhar_simulacao()

    def atualizar_validacao(*_):
        erros = validar_campos(
            variaveis["perfil"].get(),
            variaveis["seed_mapa"].get(),
            variaveis["n"].get(),
            variaveis["k"].get(),
            variaveis["seed_prm"].get(),
        )
        paleta = paleta_atual["valor"]
        for campo, controle in controles.items():
            mensagem = erros.get(campo)
            controle.configure(
                border_color=paleta["erro"] if mensagem else paleta["borda"]
            )
            if mensagem:
                erros_campos[campo].configure(text=mensagem)
                erros_campos[campo].grid()
            else:
                erros_campos[campo].configure(text="")
                erros_campos[campo].grid_remove()
        botao_executar.configure(
            state=(
                "disabled"
                if erros or estado_execucao["ocupado"]
                else "normal"
            )
        )

    def preencher_tabela(linhas):
        for item in tabela.get_children():
            tabela.delete(item)
        for linha in linhas:
            valores = (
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
            )
            tabela.insert(
                "",
                "end",
                iid=linha["algoritmo"],
                values=valores,
                tags=(linha["algoritmo"],),
            )

    def receber_resultados():
        if estado_execucao["fechando"]:
            return
        try:
            tipo, dados = fila_resultados.get_nowait()
        except queue.Empty:
            root.after(80, receber_resultados)
            return

        estado_execucao["ocupado"] = False
        root.configure(cursor="")
        atualizar_validacao()
        if tipo == "erro":
            erro, pilha = dados
            print(pilha)
            atualizar_estado(f"Erro durante a simulação: {erro}", "error")
        else:
            simulacao, linhas, duracao_ms = dados
            ultima_simulacao["valor"] = simulacao
            preencher_tabela(linhas)
            algoritmo_selecionado["valor"] = None
            desenhar_simulacao(reset_zoom=True)
            encontrou = any(
                resultado["encontrou_caminho"]
                for resultado in simulacao["resultados"].values()
            )
            if not encontrou:
                atualizar_estado(
                    "Nenhum caminho encontrado entre S e G. "
                    "Tente aumentar N ou k.",
                    "info",
                )
            else:
                atualizar_estado(
                    f"Concluído em {duracao_ms:.1f} ms: "
                    f'{simulacao["vertices"]} vértices, '
                    f'{simulacao["arestas"]} arestas.',
                    "success",
                )
        root.after(80, receber_resultados)

    def executar():
        if estado_execucao["ocupado"]:
            return
        valores = tuple(variavel.get() for variavel in variaveis.values())
        erros = validar_campos(*valores)
        if erros:
            atualizar_validacao()
            atualizar_estado("Corrija os campos destacados.", "error")
            return
        parametros = ler_parametros(*valores)
        buscas = obter_buscas()
        estado_execucao["ocupado"] = True
        botao_executar.configure(state="disabled")
        root.configure(cursor="watch")
        atualizar_estado("Executando…", "busy")

        def calcular():
            inicio = time.perf_counter()
            try:
                simulacao = executar_simulacao(*parametros, buscas)
                linhas = linhas_resumo(simulacao)
                duracao_ms = (time.perf_counter() - inicio) * 1000
                fila_resultados.put(
                    ("sucesso", (simulacao, linhas, duracao_ms))
                )
            except Exception as erro:
                fila_resultados.put(
                    ("erro", (erro, traceback.format_exc()))
                )

        threading.Thread(
            target=calcular,
            name="simulacao-prm",
            daemon=True,
        ).start()

    def restaurar_padroes():
        for campo, valor in valores_padrao.items():
            variaveis[campo].set(valor)
        for variavel in variaveis_exibicao.values():
            variavel.set(True)
        algoritmo_selecionado["valor"] = None
        selecao = tabela.selection()
        if selecao:
            tabela.selection_remove(*selecao)
        if ultima_simulacao["valor"] is not None:
            toolbar.home()
            desenhar_simulacao(reset_zoom=True)
            atualizar_estado(
                "Padrões restaurados; último resultado mantido.",
                "info",
            )
        atualizar_validacao()

    def redesenhar_atual():
        if ultima_simulacao["valor"] is not None:
            desenhar_simulacao()

    def ao_selecionar(_evento):
        selecao = tabela.selection()
        algoritmo_selecionado["valor"] = (
            tabela.item(selecao[0], "values")[0] if selecao else None
        )
        redesenhar_atual()

    def executar_atalho(_evento=None):
        if botao_executar.cget("state") != "disabled":
            executar()
        return "break"

    def fechar():
        estado_execucao["fechando"] = True
        plt.close("all")
        root.destroy()

    for variavel in variaveis.values():
        variavel.trace_add("write", atualizar_validacao)
    botao_executar.configure(command=executar)
    botao_restaurar.configure(command=restaurar_padroes)
    tabela.bind("<<TreeviewSelect>>", ao_selecionar)
    root.bind("<Return>", executar_atalho)
    root.bind("<Control-s>", lambda _evento: (exportar_png(), "break")[1])
    root.bind("<F1>", lambda _evento: (mostrar_ajuda(), "break")[1])
    root.protocol("WM_DELETE_WINDOW", fechar)

    aplicar_estilo_tabela()
    atualizar_validacao()
    atualizar_estado(estado_atual["mensagem"], estado_atual["tipo"])
    desenhar_simulacao(reset_zoom=True)
    root.after(80, receber_resultados)
    root.mainloop()


if __name__ == "__main__":
    main()
