"""Interface desktop para executar e inspecionar simulações PRM."""

import queue
import random
import threading
import time
import traceback

from interface.buscas_demo import busca_bfs, busca_dfs, busca_dijkstra
from interface.controlador import executar_simulacao, linhas_resumo
from interface.entradas import ler_parametros, validar_campos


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

    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    root = ctk.CTk()
    root.title("Planejador de caminhos PRM")
    root.geometry("1440x920")
    root.minsize(1080, 720)

    root.grid_columnconfigure(0, weight=1)
    root.grid_rowconfigure(0, weight=1)

    layout = ctk.CTkFrame(root, corner_radius=0)
    layout.grid(row=0, column=0, sticky="nsew")
    layout.grid_columnconfigure(0, weight=0)
    layout.grid_columnconfigure(1, weight=1)
    layout.grid_rowconfigure(0, weight=1)

    sidebar = ctk.CTkScrollableFrame(
        layout,
        width=310,
        corner_radius=0,
        label_text="Simulação PRM",
        label_font=("Segoe UI", 19, "bold"),
    )
    sidebar.grid(row=0, column=0, sticky="nsew", padx=(14, 8), pady=14)

    conteudo = ctk.CTkFrame(layout, corner_radius=12)
    conteudo.grid(row=0, column=1, sticky="nsew", padx=(8, 14), pady=14)
    conteudo.grid_columnconfigure(0, weight=1)
    conteudo.grid_rowconfigure(0, weight=3)
    conteudo.grid_rowconfigure(1, weight=2)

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
    estado_execucao = {"ocupado": False, "fechando": False}
    fila_resultados = queue.Queue()
    ultima_simulacao = {"valor": None}
    algoritmo_selecionado = {"valor": None}

    def atualizar_estado(mensagem, tipo="info"):
        icones = {
            "info": ("●", "#2563EB"),
            "busy": ("…", "#B45309"),
            "success": ("✓", "#15803D"),
            "error": ("!", "#B91C1C"),
        }
        icone, cor = icones[tipo]
        icone_estado.configure(text=icone, text_color=cor)
        texto_estado.configure(text=mensagem)

    barra_estado = ctk.CTkFrame(root, corner_radius=0, height=42)
    barra_estado.grid(row=1, column=0, sticky="ew")
    barra_estado.grid_columnconfigure(1, weight=1)
    icone_estado = ctk.CTkLabel(
        barra_estado,
        text="●",
        width=28,
        font=("Segoe UI", 14, "bold"),
        text_color="#2563EB",
    )
    icone_estado.grid(row=0, column=0, padx=(14, 4), pady=8)
    texto_estado = ctk.CTkLabel(
        barra_estado,
        text="Pronto. Defina os parâmetros e clique em Executar.",
        anchor="w",
        font=("Segoe UI", 12),
    )
    texto_estado.grid(row=0, column=1, sticky="ew", padx=(0, 14), pady=8)

    def nova_secao(parent, titulo):
        moldura = ctk.CTkFrame(parent, corner_radius=10)
        moldura.pack(fill="x", padx=8, pady=(8, 4))
        ctk.CTkLabel(
            moldura,
            text=titulo,
            anchor="w",
            font=("Segoe UI", 14, "bold"),
        ).pack(fill="x", padx=12, pady=(10, 4))
        return moldura

    secao_parametros = nova_secao(sidebar, "Parâmetros")
    definicoes_campos = (
        (
            "perfil",
            "Perfil",
            "Escolhe a configuração de obstáculos do ambiente.",
        ),
        (
            "seed_mapa",
            "Seed do mapa",
            "Reproduz o mesmo ambiente.",
        ),
        (
            "n",
            "Quantidade de amostras (N)",
            "Quantos pontos aleatórios o PRM sorteia.",
        ),
        (
            "k",
            "Vizinhos por vértice (k)",
            "Quantos vizinhos candidatos cada ponto considera.",
        ),
        (
            "seed_prm",
            "Seed do PRM",
            "Reproduz as amostras e conexões do PRM.",
        ),
    )

    for campo, rotulo, ajuda in definicoes_campos:
        bloco = ctk.CTkFrame(secao_parametros, fg_color="transparent")
        bloco.pack(fill="x", padx=10, pady=(5, 2))
        ctk.CTkLabel(
            bloco,
            text=rotulo,
            anchor="w",
            font=("Segoe UI", 11, "bold"),
        ).pack(fill="x", padx=2, pady=(0, 3))

        linha_controle = ctk.CTkFrame(bloco, fg_color="transparent")
        linha_controle.pack(fill="x")
        if campo == "perfil":
            controle = ctk.CTkComboBox(
                linha_controle,
                values=("original", "experimental"),
                variable=variaveis[campo],
                state="readonly",
                height=34,
                border_color="#AAB4C0",
            )
            controle.pack(fill="x")
        elif campo == "seed_prm":
            controle = ctk.CTkEntry(
                linha_controle,
                textvariable=variaveis[campo],
                height=34,
                border_color="#AAB4C0",
            )
            controle.pack(side="left", fill="x", expand=True)
            ctk.CTkButton(
                linha_controle,
                text="Sortear",
                width=76,
                height=34,
                command=lambda var=variaveis[campo]: var.set(
                    str(random.SystemRandom().randint(0, 999999))
                ),
            ).pack(side="left", padx=(6, 0))
        else:
            controle = ctk.CTkEntry(
                linha_controle,
                textvariable=variaveis[campo],
                height=34,
                border_color="#AAB4C0",
            )
            controle.pack(fill="x")

        label_erro = ctk.CTkLabel(
            bloco,
            text="",
            anchor="w",
            justify="left",
            wraplength=270,
            font=("Segoe UI", 10),
            text_color="#B91C1C",
        )
        label_erro.pack(fill="x", padx=2, pady=(2, 0))
        ctk.CTkLabel(
            bloco,
            text=ajuda,
            anchor="w",
            justify="left",
            wraplength=270,
            font=("Segoe UI", 10),
            text_color="#667085",
        ).pack(fill="x", padx=2, pady=(2, 3))
        controles[campo] = controle
        erros_campos[campo] = label_erro

    botoes_parametros = ctk.CTkFrame(
        secao_parametros,
        fg_color="transparent",
    )
    botoes_parametros.pack(fill="x", padx=10, pady=(8, 12))
    botao_executar = ctk.CTkButton(
        botoes_parametros,
        text="Executar",
        height=38,
        font=("Segoe UI", 12, "bold"),
    )
    botao_executar.pack(fill="x", pady=(0, 6))
    botao_restaurar = ctk.CTkButton(
        botoes_parametros,
        text="Restaurar padrões",
        height=34,
        fg_color="transparent",
        border_width=1,
        text_color=("#1F2937", "#F9FAFB"),
    )
    botao_restaurar.pack(fill="x")

    secao_exibir = nova_secao(sidebar, "Exibir")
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

    for algoritmo, cor in CORES_ALGORITMOS.items():
        ctk.CTkCheckBox(
            secao_exibir,
            text=algoritmo,
            variable=variaveis_exibicao[algoritmo],
            text_color=cor,
            fg_color=cor,
            hover_color=cor,
            command=lambda: redesenhar_atual(),
        ).pack(anchor="w", padx=14, pady=4)

    ctk.CTkCheckBox(
        secao_exibir,
        text="Arestas do PRM",
        variable=variaveis_exibicao["arestas"],
        command=lambda: redesenhar_atual(),
    ).pack(anchor="w", padx=14, pady=(10, 4))
    ctk.CTkCheckBox(
        secao_exibir,
        text="Vértices do PRM",
        variable=variaveis_exibicao["vertices"],
        command=lambda: redesenhar_atual(),
    ).pack(anchor="w", padx=14, pady=(4, 12))

    botoes_apoio = ctk.CTkFrame(sidebar, fg_color="transparent")
    botoes_apoio.pack(fill="x", padx=8, pady=(8, 14))

    def mostrar_ajuda():
        janela_ajuda = ctk.CTkToplevel(root)
        janela_ajuda.title("Ajuda — Simulador PRM")
        janela_ajuda.geometry("560x390")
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
            "• Use as caixas em Exibir para ocultar caminhos, arestas ou vértices.\n"
            "• Selecione uma linha da tabela para destacar aquele caminho.\n"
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
        botoes_apoio,
        text="Exportar PNG...",
        command=exportar_png,
        height=34,
    ).pack(fill="x", pady=(0, 6))
    ctk.CTkButton(
        botoes_apoio,
        text="Ajuda",
        command=mostrar_ajuda,
        height=34,
        fg_color="transparent",
        border_width=1,
        text_color=("#1F2937", "#F9FAFB"),
    ).pack(fill="x")

    quadro_mapa = ctk.CTkFrame(conteudo, corner_radius=10)
    quadro_mapa.grid(row=0, column=0, sticky="nsew", padx=10, pady=(10, 6))
    quadro_mapa.grid_columnconfigure(0, weight=1)
    quadro_mapa.grid_rowconfigure(0, weight=1)
    figura = Figure(figsize=(10, 6), dpi=100)
    ax = figura.add_subplot(111)
    canvas = FigureCanvasTkAgg(figura, master=quadro_mapa)
    canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")

    quadro_toolbar = ctk.CTkFrame(quadro_mapa, corner_radius=0)
    quadro_toolbar.grid(row=1, column=0, sticky="ew")
    toolbar = NavigationToolbar2Tk(
        canvas,
        quadro_toolbar,
        pack_toolbar=False,
    )
    toolbar.update()
    toolbar.pack(side="left", fill="x")

    quadro_tabela = ctk.CTkFrame(conteudo, corner_radius=10)
    quadro_tabela.grid(row=1, column=0, sticky="nsew", padx=10, pady=(6, 10))
    quadro_tabela.grid_columnconfigure(0, weight=1)
    quadro_tabela.grid_rowconfigure(1, weight=1)
    ctk.CTkLabel(
        quadro_tabela,
        text="Resultados das buscas",
        anchor="w",
        font=("Segoe UI", 14, "bold"),
    ).grid(row=0, column=0, sticky="ew", padx=12, pady=(10, 4))

    estilo = ttk.Style(root)
    estilo.theme_use("clam")
    estilo.configure(
        "Treeview",
        rowheight=30,
        font=("Segoe UI", 10),
        background="#FFFFFF",
        fieldbackground="#FFFFFF",
    )
    estilo.configure(
        "Treeview.Heading",
        font=("Segoe UI", 10, "bold"),
    )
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
        height=4,
        selectmode="browse",
    )
    for coluna, rotulo in zip(colunas, rotulos_colunas):
        tabela.heading(coluna, text=rotulo)
        tabela.column(coluna, anchor="center", width=135, minwidth=95)
    for algoritmo, cor in CORES_ALGORITMOS.items():
        tabela.tag_configure(algoritmo, foreground=cor)
    tabela.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
    barra_horizontal = ttk.Scrollbar(
        quadro_tabela,
        orient="horizontal",
        command=tabela.xview,
    )
    barra_horizontal.grid(row=2, column=0, sticky="ew", padx=8, pady=(0, 8))
    tabela.configure(xscrollcommand=barra_horizontal.set)

    def desenhar_simulacao():
        simulacao = ultima_simulacao["valor"]
        ax.clear()
        if simulacao is None:
            ax.set_axis_off()
            ax.text(
                0.5,
                0.5,
                "Execute uma simulação para visualizar o mapa.",
                transform=ax.transAxes,
                ha="center",
                va="center",
                color="#667085",
            )
            canvas.draw_idle()
            return

        ax.set_axis_on()
        desenhar_ambiente(simulacao["mapa"], ax)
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
                        colors="#B8B8B8",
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
                color="#555555",
                s=12,
                label="Vértices do PRM",
                zorder=2,
            )

        algoritmo_em_destaque = algoritmo_selecionado["valor"]
        for algoritmo, resultado in simulacao["resultados"].items():
            if not variaveis_exibicao[algoritmo].get():
                continue
            if not resultado["encontrou_caminho"]:
                continue
            quantidade_linhas = len(ax.lines)
            desenhar_caminho(
                grafo,
                resultado["caminho"],
                CORES_ALGORITMOS[algoritmo],
                algoritmo,
                ax,
            )
            for linha in ax.lines[quantidade_linhas:]:
                if algoritmo_em_destaque is None:
                    linha.set_linewidth(2.8)
                    linha.set_alpha(1.0)
                elif algoritmo == algoritmo_em_destaque:
                    linha.set_linewidth(4.2)
                    linha.set_alpha(1.0)
                else:
                    linha.set_linewidth(1.4)
                    linha.set_alpha(0.18)

        legenda_existente = ax.get_legend()
        if legenda_existente is not None:
            legenda_existente.remove()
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
            ax.legend(
                handles_visiveis,
                rotulos_visiveis,
                loc="upper center",
                bbox_to_anchor=(0.5, -0.08),
                ncol=min(5, len(rotulos_visiveis)),
                fontsize=9,
            )

        ax.set_title("Ambiente, PRM e caminhos")
        figura.tight_layout(rect=(0, 0.08, 1, 1))
        canvas.draw_idle()

    def redesenhar_atual():
        if ultima_simulacao["valor"] is not None:
            desenhar_simulacao()

    def atualizar_validacao(*_):
        erros = validar_campos(
            variaveis["perfil"].get(),
            variaveis["seed_mapa"].get(),
            variaveis["n"].get(),
            variaveis["k"].get(),
            variaveis["seed_prm"].get(),
        )
        for campo, controle in controles.items():
            invalido = campo in erros
            controle.configure(
                border_color="#D14343" if invalido else "#AAB4C0"
            )
            erros_campos[campo].configure(
                text=erros.get(campo, ""),
            )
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
            desenhar_simulacao()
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
            desenhar_simulacao()
            toolbar.update()
            atualizar_estado(
                "Padrões restaurados; último resultado mantido.",
                "info",
            )
        atualizar_validacao()

    def ao_selecionar(_evento):
        selecao = tabela.selection()
        algoritmo_selecionado["valor"] = (
            tabela.item(selecao[0], "values")[0] if selecao else None
        )
        redesenhar_atual()

    botao_executar.configure(command=executar)
    botao_restaurar.configure(command=restaurar_padroes)
    tabela.bind("<<TreeviewSelect>>", ao_selecionar)
    for variavel in variaveis.values():
        variavel.trace_add("write", atualizar_validacao)

    def executar_atalho(_evento=None):
        if botao_executar.cget("state") != "disabled":
            executar()
        return "break"

    def fechar():
        estado_execucao["fechando"] = True
        plt.close("all")
        root.destroy()

    root.bind("<Return>", executar_atalho)
    root.bind("<Control-s>", lambda _evento: (exportar_png(), "break")[1])
    root.bind("<F1>", lambda _evento: (mostrar_ajuda(), "break")[1])
    root.protocol("WM_DELETE_WINDOW", fechar)
    atualizar_validacao()
    desenhar_simulacao()
    root.after(80, receber_resultados)
    root.mainloop()


if __name__ == "__main__":
    main()
