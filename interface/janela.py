"""Interface desktop para executar e inspecionar simulações PRM."""

import queue
import random
import threading
import time
import traceback

from backend.buscas.bfs import bfs
from backend.buscas.dfs import dfs
from backend.buscas.dijkstra import dijkstra
from interface.controlador import executar_simulacao, linhas_resumo
from interface.entradas import ler_parametros, validar_campos
from interface.animacao import (
    ControleAnimacao,
    decidir_indice_quadro,
    intervalo_ms,
)
from interface.layout import (
    ALTURA_BARRA_ANIMACAO,
    ALTURA_BARRA_STATUS,
    ALTURA_INICIAL_GRAFICO,
    ALTURA_JANELA_INICIAL,
    ALTURA_INICIAL_TABELA,
    ALTURA_JANELA_MINIMA,
    ALTURA_MINIMA_GRAFICO,
    ALTURA_MINIMA_TABELA,
    LARGURA_JANELA_INICIAL,
    LARGURA_JANELA_MINIMA,
    LARGURA_LATERAL,
    PROPORCAO_INICIAL_DIVISOR,
    TEMPO_DEBOUNCE_MS,
)
from interface.temas import clarear, escurecer, obter_paleta


def obter_buscas():
    """Retorna as buscas reais usadas pela interface."""
    return {
        "BFS": bfs,
        "DFS": dfs,
        "Dijkstra": dijkstra,
    }


def main():
    import customtkinter as ctk
    import matplotlib

    matplotlib.use("TkAgg")

    import tkinter as tk
    from pathlib import Path
    from tkinter import filedialog, ttk

    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.backends.backend_tkagg import (
        FigureCanvasTkAgg,
        NavigationToolbar2Tk,
    )
    from matplotlib.collections import LineCollection
    from matplotlib.figure import Figure
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    from visualizacao.visualizacao import (
        CORES_ALGORITMOS,
        desenhar_ambiente,
    )

    fator_clarear_algoritmo = 0.48
    fator_escurecer_algoritmo = 0.25
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    paleta_atual = {"valor": obter_paleta("escuro")}

    root = ctk.CTk()
    root.configure(fg_color=paleta_atual["valor"]["fundo"])
    root.title("Planejador de caminhos PRM")
    largura_tela = root.winfo_screenwidth()
    altura_tela = root.winfo_screenheight()
    largura_inicial = min(
        LARGURA_JANELA_INICIAL,
        max(LARGURA_JANELA_MINIMA, largura_tela - 80),
    )
    altura_inicial = min(
        ALTURA_JANELA_INICIAL,
        max(ALTURA_JANELA_MINIMA, altura_tela - 100),
    )
    pos_x = max(0, (largura_tela - largura_inicial) // 2)
    pos_y = max(0, (altura_tela - altura_inicial) // 2)
    root.geometry(
        f"{largura_inicial}x{altura_inicial}+{pos_x}+{pos_y}"
    )
    root.minsize(LARGURA_JANELA_MINIMA, ALTURA_JANELA_MINIMA)
    root.grid_columnconfigure(0, weight=1)
    root.grid_rowconfigure(0, weight=1)
    root.grid_rowconfigure(
        1,
        weight=0,
        minsize=ALTURA_BARRA_STATUS,
    )

    escuro = tk.BooleanVar(value=True)
    estado_atual = {
        "mensagem": (
            "Pronto. Defina os parâmetros e clique em Executar. "
            "Roda: zoom; arrastar: mover; duplo clique: reiniciar."
        ),
        "tipo": "info",
    }
    estado_sem_destaque = dict(estado_atual)
    estado_execucao = {
        "ocupado": False,
        "fechando": False,
        "after_resultado": None,
    }
    estado_layout = {
        "redesenho_id": None,
        "divisor_id": None,
        "divisor_inicializado": False,
        "modo_foco": False,
        "geometria_anterior": None,
        "divisor_anterior": None,
    }
    fila_resultados = queue.Queue()
    ultima_simulacao = {"valor": None}
    algoritmo_selecionado = {"valor": None}
    estado_arrasto = {
        "ativo": False,
        "movido": False,
        "x": None,
        "y": None,
        "limites_x": None,
        "limites_y": None,
    }
    animacao = {
        "controle": None,
        "algoritmo": None,
        "after_id": None,
        "tocando": False,
        "artistas": {},
        "linhas": {},
    }
    quadros_por_cor = {"fundo": [], "superficie": []}
    rotulos_texto = []
    rotulos_secundarios = []
    botoes_primarios = []
    botoes_neutros = []
    controles_campos = {}
    caixas_exibicao = []
    vista_base = {"x": None, "y": None}

    layout = ctk.CTkFrame(root, corner_radius=0)
    layout.grid(row=0, column=0, sticky="nsew")
    quadros_por_cor["fundo"].append(layout)
    layout.grid_columnconfigure(1, weight=1)
    layout.grid_rowconfigure(0, weight=1)

    sidebar = ctk.CTkFrame(
        layout,
        width=LARGURA_LATERAL,
        corner_radius=10,
    )
    sidebar.grid(row=0, column=0, sticky="nsew", padx=(12, 7), pady=12)
    quadros_por_cor["superficie"].append(sidebar)
    sidebar.grid_propagate(False)
    sidebar.grid_columnconfigure(0, weight=1)
    sidebar.grid_rowconfigure(1, weight=1)

    rotulo_parametros = ctk.CTkLabel(
        sidebar,
        text="Parâmetros",
        anchor="w",
        font=("Segoe UI", 18, "bold"),
    )
    rotulo_parametros.grid(row=0, column=0, sticky="ew", padx=14, pady=(13, 5))
    rotulos_texto.append(rotulo_parametros)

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
        rotulo_campo = ctk.CTkLabel(
            bloco,
            text=rotulo,
            anchor="w",
            font=("Segoe UI", 12, "bold"),
        )
        rotulo_campo.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(1, 2),
        )
        rotulos_texto.append(rotulo_campo)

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
            botao_sortear = ctk.CTkButton(
                bloco,
                text="Sortear",
                width=72,
                height=32,
                command=lambda var=variaveis[campo]: var.set(
                    str(random.SystemRandom().randint(0, 999999))
                ),
            )
            botao_sortear.grid(row=1, column=1, padx=(5, 0))
            botoes_primarios.append(botao_sortear)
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
        controles_campos[campo] = controle
        erros_campos[campo] = label_erro
        ajudas_campos[campo] = label_ajuda
        rotulos_secundarios.append(label_ajuda)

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
    botoes_primarios.append(botao_executar)
    botao_restaurar = ctk.CTkButton(
        botoes_parametros,
        text="Restaurar padrões",
        height=34,
        fg_color="transparent",
        border_width=1,
    )
    botao_restaurar.grid(row=1, column=0, sticky="ew")
    botoes_neutros.append(botao_restaurar)

    conteudo = ctk.CTkFrame(layout, corner_radius=10)
    conteudo.grid(row=0, column=1, sticky="nsew", padx=(7, 12), pady=12)
    quadros_por_cor["superficie"].append(conteudo)
    conteudo.grid_columnconfigure(0, weight=1)
    conteudo.grid_rowconfigure(
        1,
        weight=1,
        minsize=ALTURA_MINIMA_GRAFICO + ALTURA_MINIMA_TABELA + 8,
    )
    conteudo.grid_rowconfigure(
        2,
        weight=0,
        minsize=ALTURA_BARRA_ANIMACAO,
    )

    paned_grafico_tabela = tk.PanedWindow(
        conteudo,
        orient=tk.VERTICAL,
        sashwidth=8,
        sashrelief=tk.RAISED,
        sashpad=0,
        opaqueresize=True,
        background=paleta_atual["valor"]["borda"],
    )
    paned_grafico_tabela.grid(
        row=1,
        column=0,
        sticky="nsew",
        padx=8,
        pady=5,
    )

    faixa_visual = ctk.CTkFrame(conteudo, corner_radius=9)
    faixa_visual.grid(row=0, column=0, sticky="ew", padx=8, pady=(8, 5))
    quadros_por_cor["fundo"].append(faixa_visual)
    faixa_visual.grid_columnconfigure(6, weight=1)
    rotulo_exibir = ctk.CTkLabel(
        faixa_visual,
        text="Exibir",
        font=("Segoe UI", 12, "bold"),
    )
    rotulo_exibir.grid(row=0, column=0, padx=(10, 4), pady=8)
    rotulos_texto.append(rotulo_exibir)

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
    caixas_exibicao = []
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
        caixas_exibicao.append(caixa)

    caixa_arestas = ctk.CTkCheckBox(
        faixa_visual,
        text="Arestas do PRM",
        variable=variaveis_exibicao["arestas"],
        checkbox_width=18,
        checkbox_height=18,
        command=lambda: redesenhar_atual(),
    )
    caixa_arestas.grid(row=0, column=4, padx=4, pady=8)
    caixas_exibicao.append(caixa_arestas)
    caixa_vertices = ctk.CTkCheckBox(
        faixa_visual,
        text="Vértices do PRM",
        variable=variaveis_exibicao["vertices"],
        checkbox_width=18,
        checkbox_height=18,
        command=lambda: redesenhar_atual(),
    )
    caixa_vertices.grid(row=0, column=5, padx=4, pady=8)
    caixas_exibicao.append(caixa_vertices)

    def mostrar_ajuda():
        paleta = paleta_atual["valor"]
        janela_ajuda = ctk.CTkToplevel(root)
        janela_ajuda.configure(fg_color=paleta["superficie"])
        janela_ajuda.title("Ajuda — Simulador PRM")
        janela_ajuda.geometry("560x400")
        janela_ajuda.transient(root)
        janela_ajuda.grab_set()
        ctk.CTkLabel(
            janela_ajuda,
            text="Como usar o simulador",
            font=("Segoe UI", 17, "bold"),
            text_color=paleta["texto"],
        ).pack(anchor="w", padx=18, pady=(18, 8))
        texto = (
            "• N é a quantidade de amostras aleatórias do PRM.\n"
            "• k define quantos vizinhos candidatos cada vértice considera.\n"
            "• O perfil original ou experimental escolhe os obstáculos do mapa.\n"
            "• Seed do mapa reproduz o ambiente; seed do PRM reproduz a rede.\n"
            "• BFS usa azul, DFS usa laranja e Dijkstra usa rosa.\n"
            "• Ative o modo escuro no interruptor ao lado dos controles de exibição.\n"
            "• Selecione uma linha para destacar o caminho; clique de novo ou "
            "em área vazia, ou use Esc, para limpar.\n"
            "• No mapa: roda aproxima/afasta, arraste para mover e duplo "
            "clique reinicia a vista.\n"
            "• Espaço inicia/pausa fora dos campos de texto; ←/→ avançam "
            "ou voltam um passo.\n"
            "• Enter executa; Ctrl+S exporta PNG; F1 abre esta ajuda."
        )
        ctk.CTkLabel(
            janela_ajuda,
            text=texto,
            justify="left",
            anchor="w",
            wraplength=510,
            font=("Segoe UI", 12),
            text_color=paleta["texto_secundario"],
        ).pack(fill="both", expand=True, padx=18, pady=8)
        ctk.CTkButton(
            janela_ajuda,
            text="Fechar",
            command=janela_ajuda.destroy,
            fg_color=paleta["destaque"],
            hover_color=paleta["destaque"],
            text_color=paleta["fundo"],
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

    botao_exportar = ctk.CTkButton(
        faixa_visual,
        text="Exportar PNG...",
        command=exportar_png,
        height=30,
        width=118,
    )
    botao_exportar.grid(row=0, column=7, padx=4, pady=6)
    botoes_neutros.append(botao_exportar)
    botao_ajuda = ctk.CTkButton(
        faixa_visual,
        text="Ajuda",
        command=mostrar_ajuda,
        height=30,
        width=72,
        fg_color="transparent",
        border_width=1,
    )
    botao_ajuda.grid(row=0, column=8, padx=4, pady=6)
    botoes_neutros.append(botao_ajuda)

    interruptor_modo = ctk.CTkSwitch(
        faixa_visual,
        text="Modo escuro",
        variable=escuro,
        onvalue=True,
        offvalue=False,
        command=lambda: aplicar_modo(),
        width=105,
    )
    interruptor_modo.grid(row=0, column=9, padx=(6, 10), pady=6)

    quadro_mapa = ctk.CTkFrame(paned_grafico_tabela, corner_radius=9)
    quadros_por_cor["superficie"].append(quadro_mapa)
    quadro_mapa.grid_columnconfigure(0, weight=1)
    quadro_mapa.grid_rowconfigure(0, weight=1)
    figura = Figure(figsize=(10, 6), dpi=100)
    ax = figura.add_subplot(111)
    canvas = FigureCanvasTkAgg(figura, master=quadro_mapa)
    widget_figura = canvas.get_tk_widget()
    widget_figura.configure(width=1, height=1)
    widget_figura.grid(row=0, column=0, sticky="nsew")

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

    quadro_tabela = ctk.CTkFrame(paned_grafico_tabela, corner_radius=9)
    quadros_por_cor["superficie"].append(quadro_tabela)
    quadro_tabela.grid_columnconfigure(0, weight=1)
    quadro_tabela.grid_rowconfigure(1, weight=1)
    rotulo_tabela = ctk.CTkLabel(
        quadro_tabela,
        text="Resultados das buscas",
        anchor="w",
        font=("Segoe UI", 14, "bold"),
    )
    rotulo_tabela.grid(row=0, column=0, sticky="ew", padx=12, pady=(9, 4))
    rotulos_texto.append(rotulo_tabela)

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
        selectmode="none",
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

    paned_grafico_tabela.add(
        quadro_mapa,
        minsize=ALTURA_MINIMA_GRAFICO,
        height=ALTURA_INICIAL_GRAFICO,
        stretch="first",
    )
    paned_grafico_tabela.add(
        quadro_tabela,
        minsize=ALTURA_MINIMA_TABELA,
        height=ALTURA_INICIAL_TABELA,
        stretch="never",
    )

    quadro_animacao = ctk.CTkFrame(
        conteudo,
        corner_radius=9,
        height=ALTURA_BARRA_ANIMACAO,
    )
    quadro_animacao.grid(
        row=2,
        column=0,
        sticky="ew",
        padx=8,
        pady=(0, 8),
    )
    quadro_animacao.grid_propagate(False)
    quadros_por_cor["fundo"].append(quadro_animacao)
    for coluna in range(10):
        quadro_animacao.grid_columnconfigure(coluna, weight=0)
    quadro_animacao.grid_columnconfigure(8, weight=1)

    rotulo_animacao = ctk.CTkLabel(
        quadro_animacao,
        text="Animação",
        anchor="w",
        font=("Segoe UI", 13, "bold"),
    )
    rotulo_animacao.grid(
        row=0,
        column=0,
        columnspan=10,
        sticky="ew",
        padx=10,
        pady=(5, 0),
    )
    rotulos_texto.append(rotulo_animacao)
    rotulo_animar = ctk.CTkLabel(
        quadro_animacao,
        text="Animar:",
        font=("Segoe UI", 11),
    )
    rotulo_animar.grid(row=1, column=0, padx=(10, 4), pady=6)
    rotulos_texto.append(rotulo_animar)
    algoritmo_animacao = tk.StringVar(value="")
    seletor_animacao = ctk.CTkComboBox(
        quadro_animacao,
        values=(),
        variable=algoritmo_animacao,
        state="disabled",
        width=112,
        height=30,
        command=lambda valor: trocar_algoritmo_animacao(valor),
    )
    seletor_animacao.grid(row=1, column=1, padx=4, pady=6)

    botoes_animacao = []
    botao_animacao_reiniciar = ctk.CTkButton(
        quadro_animacao,
        text="Reiniciar",
        width=74,
        height=30,
        state="disabled",
        command=lambda: reiniciar_animacao(),
    )
    botao_animacao_reiniciar.grid(row=1, column=2, padx=2, pady=6)
    botoes_animacao.append(botao_animacao_reiniciar)
    botao_animacao_voltar = ctk.CTkButton(
        quadro_animacao,
        text="Passo −1",
        width=72,
        height=30,
        state="disabled",
        command=lambda: passo_animacao(-1),
    )
    botao_animacao_voltar.grid(row=1, column=3, padx=2, pady=6)
    botoes_animacao.append(botao_animacao_voltar)
    botao_animacao_play = ctk.CTkButton(
        quadro_animacao,
        text="Play",
        width=72,
        height=30,
        state="disabled",
        command=lambda: alternar_play(),
    )
    botao_animacao_play.grid(row=1, column=4, padx=2, pady=6)
    botoes_animacao.append(botao_animacao_play)
    botoes_primarios.append(botao_animacao_play)
    botao_animacao_avancar = ctk.CTkButton(
        quadro_animacao,
        text="Passo +1",
        width=72,
        height=30,
        state="disabled",
        command=lambda: passo_animacao(1),
    )
    botao_animacao_avancar.grid(row=1, column=5, padx=2, pady=6)
    botoes_animacao.append(botao_animacao_avancar)
    botoes_neutros.append(botao_animacao_avancar)
    botao_animacao_fim = ctk.CTkButton(
        quadro_animacao,
        text="Ir ao fim",
        width=72,
        height=30,
        state="disabled",
        command=lambda: fim_animacao(),
    )
    botao_animacao_fim.grid(row=1, column=6, padx=2, pady=6)
    botoes_animacao.append(botao_animacao_fim)
    botoes_neutros.extend(
        (
            botao_animacao_reiniciar,
            botao_animacao_voltar,
            botao_animacao_fim,
        )
    )
    rotulo_velocidade = ctk.CTkLabel(
        quadro_animacao,
        text="Velocidade",
        font=("Segoe UI", 11),
    )
    rotulo_velocidade.grid(row=1, column=7, padx=(8, 2), pady=6)
    rotulos_texto.append(rotulo_velocidade)
    rotulo_valor_velocidade = ctk.CTkLabel(
        quadro_animacao,
        text="5",
        width=22,
        font=("Segoe UI", 11),
    )
    rotulo_valor_velocidade.grid(row=1, column=9, padx=(2, 10), pady=6)
    rotulos_texto.append(rotulo_valor_velocidade)

    def atualizar_rotulo_velocidade(valor):
        rotulo_valor_velocidade.configure(text=str(round(float(valor))))

    slider_velocidade = ctk.CTkSlider(
        quadro_animacao,
        from_=1,
        to=10,
        number_of_steps=9,
        state="disabled",
        width=120,
        command=lambda valor: atualizar_rotulo_velocidade(valor),
    )
    slider_velocidade.set(5)
    slider_velocidade.grid(row=1, column=8, sticky="ew", padx=4, pady=6)

    status_frame = ctk.CTkFrame(
        root,
        corner_radius=0,
        height=ALTURA_BARRA_STATUS,
    )
    status_frame.grid(row=1, column=0, sticky="ew")
    status_frame.grid_propagate(False)
    quadros_por_cor["fundo"].append(status_frame)
    status_frame.grid_columnconfigure(1, weight=1)
    icone_estado = ctk.CTkLabel(
        status_frame,
        text="●",
        width=28,
        font=("Segoe UI", 14, "bold"),
    )
    icone_estado.grid(row=0, column=0, padx=(14, 4), pady=9)
    texto_estado = ctk.CTkLabel(
        status_frame,
        text="",
        anchor="w",
        font=("Segoe UI", 12),
    )
    texto_estado.grid(row=0, column=1, sticky="ew", padx=(0, 14), pady=9)
    rotulos_texto.append(texto_estado)

    def cor_algoritmo(algoritmo):
        cor = CORES_ALGORITMOS[algoritmo]
        if escuro.get():
            return clarear(cor, fator_clarear_algoritmo)
        return escurecer(cor, fator_escurecer_algoritmo)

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

    def definir_estado_sem_destaque(mensagem, tipo="info"):
        estado_sem_destaque["mensagem"] = mensagem
        estado_sem_destaque["tipo"] = tipo
        atualizar_estado(mensagem, tipo)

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

    def propriedades_linha(algoritmo):
        selecionado_tabela = algoritmo_selecionado["valor"]
        controle = animacao["controle"]
        animacao_ativa = (
            controle is not None
            and 0 < controle.indice < controle.total
        )
        selecionado_animacao = animacao["algoritmo"]
        atenuada = (
            selecionado_tabela is not None
            and selecionado_tabela != algoritmo
        ) or (
            animacao_ativa
            and selecionado_animacao != algoritmo
        )
        em_destaque = (
            selecionado_tabela == algoritmo
            if selecionado_tabela is not None
            else (
                controle is not None
                and selecionado_animacao == algoritmo
                and controle.mostrar_caminho()
            )
        )
        largura = 4.5 if em_destaque else 1.4 if atenuada else 2.8
        return largura, 0.18 if atenuada else 1.0

    def atualizar_artistas_animacao(desenhar=True):
        controle = animacao["controle"]
        simulacao = ultima_simulacao["valor"]
        artistas = animacao["artistas"]
        if controle is None or simulacao is None or not artistas:
            return

        vertices = simulacao["grafo"].vertices
        visitados = [
            vertices[vertice]
            for vertice in controle.vertices_visitados()
        ]
        artistas["visitados"].set_offsets(
            np.asarray(visitados, dtype=float).reshape((-1, 2))
        )
        ultimo = controle.ultimo_visitado()
        coordenadas_ultimo = (
            [vertices[ultimo]]
            if ultimo is not None
            else np.empty((0, 2))
        )
        artistas["ultimo"].set_offsets(
            np.asarray(coordenadas_ultimo, dtype=float).reshape((-1, 2))
        )
        for algoritmo, linha in animacao["linhas"].items():
            linha.set_visible(
                algoritmo != animacao["algoritmo"]
                or controle.mostrar_caminho()
            )
            largura, alpha = propriedades_linha(algoritmo)
            linha.set_linewidth(largura)
            linha.set_alpha(alpha)
        if desenhar:
            canvas.draw_idle()

    def desenhar_simulacao(reset_zoom=False):
        simulacao = ultima_simulacao["valor"]
        limites_x = ax.get_xlim()
        limites_y = ax.get_ylim()
        tinha_simulacao = simulacao is not None
        ax.clear()
        animacao["artistas"] = {}
        animacao["linhas"] = {}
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

        for algoritmo, resultado in simulacao["resultados"].items():
            if not variaveis_exibicao[algoritmo].get():
                continue
            if not resultado["encontrou_caminho"]:
                continue
            pontos = [
                grafo.vertices[vertice]
                for vertice in resultado["caminho"]
            ]
            if len(pontos) < 2:
                continue
            linha, = ax.plot(
                [ponto[0] for ponto in pontos],
                [ponto[1] for ponto in pontos],
                color=cor_algoritmo(algoritmo),
                linewidth=2.8,
                alpha=1.0,
                solid_capstyle="round",
                label="_nolegend_",
                zorder=4,
            )
            animacao["linhas"][algoritmo] = linha

        legenda = ax.get_legend()
        if legenda is not None:
            legenda.remove()
        handles_legenda = [
            Line2D(
                [],
                [],
                marker="o",
                linestyle="None",
                color=paleta["destaque"],
                label="S",
            ),
            Line2D(
                [],
                [],
                marker="o",
                linestyle="None",
                color=paleta["erro"],
                label="G",
            ),
            Patch(
                facecolor=paleta["superficie"],
                edgecolor=paleta["borda"],
                label="Obstáculos",
            ),
        ]
        if variaveis_exibicao["arestas"].get():
            handles_legenda.append(
                Line2D(
                    [],
                    [],
                    color=paleta["aresta_prm"],
                    linewidth=1,
                    label="Arestas PRM",
                )
            )
        if variaveis_exibicao["vertices"].get():
            handles_legenda.append(
                Line2D(
                    [],
                    [],
                    marker="o",
                    linestyle="None",
                    markersize=4,
                    color=paleta["vertice_prm"],
                    label="Vértices PRM",
                )
            )
        for algoritmo, resultado in simulacao["resultados"].items():
            if not variaveis_exibicao[algoritmo].get():
                continue
            if resultado["encontrou_caminho"]:
                rotulo = (
                    f'{algoritmo}: {resultado["arestas_no_caminho"]} '
                    f'arestas, distância '
                    f'{resultado["distancia_total"]:.3f}'
                )
            else:
                rotulo = f"{algoritmo}: sem caminho"
            handles_legenda.append(
                Line2D(
                    [],
                    [],
                    color=cor_algoritmo(algoritmo),
                    linewidth=2,
                    label=rotulo,
                )
            )
        handles_legenda.append(
            Line2D(
                [],
                [],
                linestyle="None",
                label=(
                    f'PRM: {simulacao["vertices"]} vértices, '
                    f'{simulacao["arestas"]} arestas'
                ),
            )
        )
        if handles_legenda:
            legenda = ax.legend(
                handles_legenda,
                [handle.get_label() for handle in handles_legenda],
                loc="center left",
                bbox_to_anchor=(1.02, 0.5),
                fontsize=9,
                handlelength=1.4,
                labelspacing=0.8,
            )
            legenda.get_frame().set_facecolor(paleta["superficie"])
            legenda.get_frame().set_edgecolor(paleta["borda"])
            for texto in legenda.get_texts():
                texto.set_color(paleta["texto"])

        ax.set_title("Ambiente, PRM e caminhos")
        limites_base_x = (-3, simulacao["mapa"]["largura"] + 3)
        limites_base_y = (-3, simulacao["mapa"]["altura"] + 3)
        ax.set_xlim(limites_base_x)
        ax.set_ylim(limites_base_y)
        ax.set_aspect("equal", adjustable="box")
        if tinha_simulacao and not reset_zoom:
            ax.set_xlim(limites_x)
            ax.set_ylim(limites_y)
        else:
            vista_base["x"] = limites_base_x
            vista_base["y"] = limites_base_y
        controle = animacao["controle"]
        algoritmo_animacao = animacao["algoritmo"]
        if controle is not None and algoritmo_animacao is not None:
            cor = cor_algoritmo(algoritmo_animacao)
            animacao["artistas"] = {
                "visitados": ax.scatter(
                    [],
                    [],
                    color=cor,
                    s=18,
                    zorder=6,
                    label="_nolegend_",
                ),
                "ultimo": ax.scatter(
                    [],
                    [],
                    color=cor,
                    edgecolors=paleta["texto_figura"],
                    linewidths=1.8,
                    s=68,
                    zorder=7,
                    label="_nolegend_",
                ),
            }
            atualizar_artistas_animacao(desenhar=False)
        aplicar_estilo_figura()
        figura.subplots_adjust(left=0.035, right=0.66, top=0.96, bottom=0.14)
        if reset_zoom:
            toolbar.update()
            toolbar.push_current()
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
        tabela.tag_configure(
            "destaque_selecao",
            background=paleta["destaque"],
            foreground=paleta["fundo"],
        )

    def aplicar_cores_componentes():
        paleta = paleta_atual["valor"]
        root.configure(fg_color=paleta["fundo"])
        paned_grafico_tabela.configure(background=paleta["borda"])
        for quadro in quadros_por_cor["fundo"]:
            quadro.configure(fg_color=paleta["fundo"])
        for quadro in quadros_por_cor["superficie"]:
            quadro.configure(fg_color=paleta["superficie"])
        for rotulo in rotulos_texto:
            rotulo.configure(text_color=paleta["texto"])
        for rotulo in rotulos_secundarios:
            rotulo.configure(text_color=paleta["texto_secundario"])
        for label in erros_campos.values():
            label.configure(text_color=paleta["erro"])
        for botao in botoes_primarios:
            botao.configure(
                fg_color=paleta["destaque"],
                hover_color=paleta["destaque"],
                text_color=paleta["fundo"],
                border_color=paleta["destaque"],
            )
        for botao in botoes_neutros:
            botao.configure(
                text_color=paleta["texto"],
                border_color=paleta["borda"],
                hover_color=paleta["borda"],
            )
        for campo, controle in controles_campos.items():
            opcoes = {
                "fg_color": paleta["superficie"],
                "text_color": paleta["texto"],
                "border_color": paleta["borda"],
            }
            if campo == "perfil":
                opcoes.update(
                    {
                        "button_color": paleta["borda"],
                        "button_hover_color": paleta["destaque"],
                        "dropdown_fg_color": paleta["superficie"],
                        "dropdown_text_color": paleta["texto"],
                        "dropdown_hover_color": paleta["fundo"],
                    }
                )
            controle.configure(**opcoes)
        seletor_animacao.configure(
            fg_color=paleta["superficie"],
            text_color=paleta["texto"],
            border_color=paleta["borda"],
            button_color=paleta["borda"],
            button_hover_color=paleta["destaque"],
            dropdown_fg_color=paleta["superficie"],
            dropdown_text_color=paleta["texto"],
            dropdown_hover_color=paleta["fundo"],
        )
        slider_velocidade.configure(
            fg_color=paleta["borda"],
            progress_color=paleta["destaque"],
            button_color=paleta["destaque"],
            button_hover_color=paleta["destaque"],
        )
        for algoritmo, caixa in caixas_algoritmos.items():
            cor = cor_algoritmo(algoritmo)
            caixa.configure(
                text_color=cor,
                fg_color=cor,
                hover_color=cor,
                border_color=cor,
                checkmark_color=paleta["fundo"],
            )
        for caixa in caixas_exibicao:
            if caixa not in caixas_algoritmos.values():
                caixa.configure(
                    text_color=paleta["texto"],
                    fg_color=paleta["destaque"],
                    hover_color=paleta["destaque"],
                    border_color=paleta["destaque"],
                    checkmark_color=paleta["fundo"],
                )
        interruptor_modo.configure(
            text_color=paleta["texto"],
            progress_color=paleta["destaque"],
            button_color=paleta["superficie"],
            button_hover_color=paleta["borda"],
        )

    def aplicar_modo():
        modo = "escuro" if escuro.get() else "claro"
        ctk.set_appearance_mode(modo)
        paleta_atual["valor"] = obter_paleta(modo)
        aplicar_cores_componentes()
        aplicar_estilo_tabela()
        atualizar_validacao()
        atualizar_estado(
            estado_atual["mensagem"],
            estado_atual["tipo"],
        )
        desenhar_simulacao()

    def redesenhar_figura_redimensionada():
        estado_layout["redesenho_id"] = None
        if not estado_execucao["fechando"]:
            canvas.draw_idle()

    def agendar_redesenho_figura(_evento=None):
        if estado_execucao["fechando"]:
            return
        after_id = estado_layout["redesenho_id"]
        if after_id is not None:
            root.after_cancel(after_id)
        estado_layout["redesenho_id"] = root.after(
            TEMPO_DEBOUNCE_MS,
            redesenhar_figura_redimensionada,
        )

    def posicionar_divisor_inicial():
        estado_layout["divisor_id"] = None
        if (
            estado_execucao["fechando"]
            or estado_layout["divisor_inicializado"]
            or len(paned_grafico_tabela.panes()) < 2
        ):
            return
        altura = paned_grafico_tabela.winfo_height()
        largura_sash = int(paned_grafico_tabela.cget("sashwidth"))
        posicao_maxima = (
            altura - ALTURA_MINIMA_TABELA - largura_sash
        )
        if altura <= 1 or posicao_maxima < ALTURA_MINIMA_GRAFICO:
            estado_layout["divisor_id"] = root.after(
                TEMPO_DEBOUNCE_MS,
                posicionar_divisor_inicial,
            )
            return
        posicao = int(altura * PROPORCAO_INICIAL_DIVISOR)
        posicao = max(
            ALTURA_MINIMA_GRAFICO,
            min(posicao, posicao_maxima),
        )
        paned_grafico_tabela.sashpos(0, posicao)
        estado_layout["divisor_inicializado"] = True

    def posicionar_divisor(posicao):
        estado_layout["divisor_id"] = None
        if (
            estado_execucao["fechando"]
            or len(paned_grafico_tabela.panes()) < 2
        ):
            return
        altura = paned_grafico_tabela.winfo_height()
        largura_sash = int(paned_grafico_tabela.cget("sashwidth"))
        posicao_maxima = altura - ALTURA_MINIMA_TABELA - largura_sash
        if posicao_maxima < ALTURA_MINIMA_GRAFICO:
            return
        paned_grafico_tabela.sashpos(
            0,
            max(
                ALTURA_MINIMA_GRAFICO,
                min(posicao, posicao_maxima),
            ),
        )

    def agendar_posicionamento_divisor(posicao):
        after_id = estado_layout["divisor_id"]
        if after_id is not None:
            root.after_cancel(after_id)
        estado_layout["divisor_id"] = root.after_idle(
            lambda: posicionar_divisor(posicao)
        )

    def alternar_modo_foco(_evento=None):
        if not estado_layout["modo_foco"]:
            estado_layout["geometria_anterior"] = root.winfo_geometry()
            estado_layout["divisor_anterior"] = (
                paned_grafico_tabela.sashpos(0)
                if len(paned_grafico_tabela.panes()) > 1
                else ALTURA_INICIAL_GRAFICO
            )
            sidebar.grid_remove()
            faixa_visual.grid_remove()
            status_frame.grid_remove()
            root.grid_rowconfigure(1, minsize=0)
            paned_grafico_tabela.forget(quadro_tabela)
            estado_layout["modo_foco"] = True
        else:
            sidebar.grid()
            faixa_visual.grid()
            status_frame.grid()
            root.grid_rowconfigure(
                1,
                minsize=ALTURA_BARRA_STATUS,
            )
            paned_grafico_tabela.add(
                quadro_tabela,
                minsize=ALTURA_MINIMA_TABELA,
                height=ALTURA_INICIAL_TABELA,
                stretch="never",
            )
            geometria = estado_layout["geometria_anterior"]
            posicao = estado_layout["divisor_anterior"]
            if geometria:
                root.geometry(geometria)
            estado_layout["modo_foco"] = False
            agendar_posicionamento_divisor(posicao)
        return "break"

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

    def definir_controles_animacao(habilitado):
        estado = "normal" if habilitado else "disabled"
        seletor_animacao.configure(state=estado)
        slider_velocidade.configure(state=estado)
        for botao in botoes_animacao:
            botao.configure(state=estado)

    def cancelar_play():
        animacao["tocando"] = False
        after_id = animacao["after_id"]
        animacao["after_id"] = None
        if after_id is not None:
            root.after_cancel(after_id)
        botao_animacao_play.configure(text="Play")

    def aplicar_decisao_quadro(acao):
        controle = animacao["controle"]
        if controle is None:
            return
        controle.indice = decidir_indice_quadro(
            acao,
            controle.indice,
            controle.total,
        )

    def atualizar_status_animacao():
        controle = animacao["controle"]
        algoritmo = animacao["algoritmo"]
        simulacao = ultima_simulacao["valor"]
        if controle is None or algoritmo is None or simulacao is None:
            return
        if controle.terminou():
            resultado = simulacao["resultados"][algoritmo]
            if controle.mostrar_caminho() and resultado["encontrou_caminho"]:
                definir_estado_sem_destaque(
                    f'{algoritmo}: busca concluída, '
                    f'{resultado["arestas_no_caminho"]} arestas, '
                    f'distância {resultado["distancia_total"]:.3f}',
                    "success",
                )
            else:
                definir_estado_sem_destaque(
                    f"{algoritmo}: busca concluída sem caminho",
                    "info",
                )
            return
        ultimo = controle.ultimo_visitado()
        mensagem = (
            f"{algoritmo}: visitou {controle.indice} de "
            f"{controle.total} vértices"
        )
        if ultimo is not None:
            mensagem += f" (último: #{ultimo})"
        definir_estado_sem_destaque(mensagem, "info")

    def reiniciar_animacao():
        cancelar_play()
        controle = animacao["controle"]
        if controle is None:
            return
        aplicar_decisao_quadro("reiniciar")
        atualizar_artistas_animacao()
        atualizar_status_animacao()

    def passo_animacao(direcao):
        cancelar_play()
        controle = animacao["controle"]
        if controle is None:
            return
        if direcao < 0:
            controle.voltar()
        else:
            controle.avancar()
        atualizar_artistas_animacao()
        atualizar_status_animacao()

    def fim_animacao():
        cancelar_play()
        controle = animacao["controle"]
        if controle is None:
            return
        aplicar_decisao_quadro("concluir")
        atualizar_artistas_animacao()
        atualizar_status_animacao()

    def avancar_play():
        animacao["after_id"] = None
        controle = animacao["controle"]
        if not animacao["tocando"] or controle is None:
            return
        controle.avancar()
        if controle.terminou():
            aplicar_decisao_quadro("concluir")
            animacao["tocando"] = False
            botao_animacao_play.configure(text="Play")
        atualizar_artistas_animacao()
        atualizar_status_animacao()
        if controle.terminou():
            return
        animacao["after_id"] = root.after(
            intervalo_ms(slider_velocidade.get()),
            avancar_play,
        )

    def alternar_play():
        controle = animacao["controle"]
        if controle is None:
            return
        if animacao["tocando"]:
            cancelar_play()
            return
        if controle.terminou() and controle.total:
            aplicar_decisao_quadro("reiniciar")
            atualizar_artistas_animacao()
            atualizar_status_animacao()
        animacao["tocando"] = True
        botao_animacao_play.configure(text="Pause")
        animacao["after_id"] = root.after(
            intervalo_ms(slider_velocidade.get()),
            avancar_play,
        )

    def configurar_animacao(simulacao):
        cancelar_play()
        algoritmos = list(simulacao["resultados"])
        seletor_animacao.configure(values=algoritmos)
        if not algoritmos:
            animacao["controle"] = None
            animacao["algoritmo"] = None
            algoritmo_animacao.set("")
            seletor_animacao.set("")
            definir_controles_animacao(False)
            return
        algoritmo = "BFS" if "BFS" in algoritmos else algoritmos[0]
        animacao["algoritmo"] = algoritmo
        resultado = simulacao["resultados"][algoritmo]
        animacao["controle"] = ControleAnimacao(
            resultado["ordem_visita"],
            resultado["caminho"] or [],
        )
        aplicar_decisao_quadro("selecionar")
        definir_controles_animacao(True)
        seletor_animacao.set(algoritmo)
        algoritmo_animacao.set(algoritmo)

    def trocar_algoritmo_animacao(algoritmo):
        simulacao = ultima_simulacao["valor"]
        if simulacao is None or algoritmo not in simulacao["resultados"]:
            return
        if algoritmo == animacao["algoritmo"]:
            return
        cancelar_play()
        animacao["algoritmo"] = algoritmo
        resultado = simulacao["resultados"][algoritmo]
        animacao["controle"] = ControleAnimacao(
            resultado["ordem_visita"],
            resultado["caminho"] or [],
        )
        aplicar_decisao_quadro("trocar_algoritmo")
        desenhar_simulacao()
        atualizar_status_animacao()

    def preparar_nova_simulacao():
        cancelar_play()
        if animacao["controle"] is not None:
            animacao["controle"].reiniciar()
            atualizar_artistas_animacao()
        definir_controles_animacao(False)

    def receber_resultados():
        estado_execucao["after_resultado"] = None
        if estado_execucao["fechando"]:
            return
        try:
            tipo, dados = fila_resultados.get_nowait()
        except queue.Empty:
            estado_execucao["after_resultado"] = root.after(
                80,
                receber_resultados,
            )
            return

        estado_execucao["ocupado"] = False
        root.configure(cursor="")
        atualizar_validacao()
        if tipo == "erro":
            erro, pilha = dados
            print(pilha)
            definir_controles_animacao(
                ultima_simulacao["valor"] is not None
            )
            definir_estado_sem_destaque(
                f"Erro durante a simulação: {erro}",
                "error",
            )
        else:
            simulacao, linhas, duracao_ms = dados
            ultima_simulacao["valor"] = simulacao
            preencher_tabela(linhas)
            algoritmo_selecionado["valor"] = None
            configurar_animacao(simulacao)
            desenhar_simulacao(reset_zoom=True)
            encontrou = any(
                resultado["encontrou_caminho"]
                for resultado in simulacao["resultados"].values()
            )
            if not encontrou:
                definir_estado_sem_destaque(
                    "Nenhum caminho encontrado entre S e G. "
                    "Tente aumentar N ou k.",
                    "info",
                )
            else:
                definir_estado_sem_destaque(
                    f"Concluído em {duracao_ms:.1f} ms: "
                    f'{simulacao["vertices"]} vértices, '
                    f'{simulacao["arestas"]} arestas.',
                    "success",
                )
        estado_execucao["after_resultado"] = root.after(
            80,
            receber_resultados,
        )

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
        preparar_nova_simulacao()
        estado_execucao["ocupado"] = True
        botao_executar.configure(state="disabled")
        root.configure(cursor="watch")
        definir_estado_sem_destaque("Executando…", "busy")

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
        cancelar_play()
        for campo, valor in valores_padrao.items():
            variaveis[campo].set(valor)
        for variavel in variaveis_exibicao.values():
            variavel.set(True)
        algoritmo_selecionado["valor"] = None
        if animacao["controle"] is not None:
            animacao["controle"].reiniciar()
        selecao = tabela.selection()
        if selecao:
            tabela.selection_remove(*selecao)
        if ultima_simulacao["valor"] is not None:
            desenhar_simulacao(reset_zoom=True)
            atualizar_artistas_animacao()
            definir_controles_animacao(True)
            definir_estado_sem_destaque(
                "Padrões restaurados; último resultado mantido.",
                "info",
            )
        else:
            definir_controles_animacao(False)
        atualizar_validacao()

    def redesenhar_atual():
        if ultima_simulacao["valor"] is not None:
            desenhar_simulacao()

    def atualizar_tags_selecao(item_selecionado=None):
        for item in tabela.get_children():
            algoritmo = tabela.item(item, "values")[0]
            tags = (
                (algoritmo, "destaque_selecao")
                if item == item_selecionado
                else (algoritmo,)
            )
            tabela.item(item, tags=tags)

    def ao_selecionar(_evento=None):
        selecao = tabela.selection()
        if not selecao:
            algoritmo_selecionado["valor"] = None
            atualizar_tags_selecao()
            mensagem, tipo = (
                estado_sem_destaque["mensagem"],
                estado_sem_destaque["tipo"],
            )
            atualizar_estado(mensagem, tipo)
            redesenhar_atual()
            return

        algoritmo = tabela.item(selecao[0], "values")[0]
        algoritmo_selecionado["valor"] = algoritmo
        atualizar_tags_selecao(selecao[0])
        resultado = ultima_simulacao["valor"]["resultados"][algoritmo]
        if resultado["encontrou_caminho"]:
            atualizar_estado(
                f'Destacando {algoritmo}: '
                f'{resultado["arestas_no_caminho"]} arestas, '
                f'distância {resultado["distancia_total"]:.3f}',
                "success",
            )
        else:
            atualizar_estado(
                f"Destacando {algoritmo}: nenhum caminho encontrado.",
                "info",
            )
        redesenhar_atual()

    def ao_clicar_tabela(evento):
        regiao = tabela.identify_region(evento.x, evento.y)
        if regiao == "heading":
            return
        linha = tabela.identify_row(evento.y)
        if linha and linha not in tabela.selection():
            tabela.selection_set(linha)
        elif linha:
            tabela.selection_remove(linha)
        else:
            selecao = tabela.selection()
            if selecao:
                tabela.selection_remove(*selecao)
        ao_selecionar()
        return "break"

    def limpar_destaque(_evento=None):
        selecao = tabela.selection()
        if selecao:
            tabela.selection_remove(*selecao)
        ao_selecionar()
        return "break"

    def limitar_eixo(limites, base, largura_mapa):
        inicio, fim = limites
        tamanho = fim - inicio
        tamanho = max(5.0, min(tamanho, largura_mapa * 1.1))
        centro = (inicio + fim) / 2
        limite_minimo = base[0] - 5
        limite_maximo = base[1] + 5
        centro = max(
            limite_minimo + tamanho / 2,
            min(centro, limite_maximo - tamanho / 2),
        )
        return centro - tamanho / 2, centro + tamanho / 2

    def ao_roda(evento):
        if (
            toolbar.mode
            or evento.inaxes is not ax
            or evento.xdata is None
            or evento.ydata is None
            or vista_base["x"] is None
        ):
            return
        if evento.button == "up":
            fator = 0.8
        elif evento.button == "down":
            fator = 1.25
        else:
            return
        simulacao = ultima_simulacao["valor"]
        if simulacao is None:
            return

        xmin, xmax = ax.get_xlim()
        ymin, ymax = ax.get_ylim()
        largura = xmax - xmin
        altura = ymax - ymin
        nova_largura = max(
            5.0,
            min(largura * fator, simulacao["mapa"]["largura"] * 1.1),
        )
        nova_altura = max(
            5.0,
            min(altura * fator, simulacao["mapa"]["altura"] * 1.1),
        )
        proporcao_x = nova_largura / largura
        proporcao_y = nova_altura / altura
        novos_x = (
            evento.xdata - (evento.xdata - xmin) * proporcao_x,
            evento.xdata + (xmax - evento.xdata) * proporcao_x,
        )
        novos_y = (
            evento.ydata - (evento.ydata - ymin) * proporcao_y,
            evento.ydata + (ymax - evento.ydata) * proporcao_y,
        )
        ax.set_xlim(
            limitar_eixo(
                novos_x,
                vista_base["x"],
                simulacao["mapa"]["largura"],
            )
        )
        ax.set_ylim(
            limitar_eixo(
                novos_y,
                vista_base["y"],
                simulacao["mapa"]["altura"],
            )
        )
        toolbar.push_current()
        canvas.draw_idle()

    def ao_pressionar_mapa(evento):
        if toolbar.mode or evento.inaxes is not ax:
            return
        if evento.dblclick:
            redefinir_vista()
            return
        if (
            evento.button != 1
            or evento.xdata is None
            or evento.ydata is None
            or vista_base["x"] is None
        ):
            return
        estado_arrasto.update(
            {
                "ativo": True,
                "movido": False,
                "x": evento.xdata,
                "y": evento.ydata,
                "limites_x": ax.get_xlim(),
                "limites_y": ax.get_ylim(),
            }
        )

    def ao_mover_mapa(evento):
        if not estado_arrasto["ativo"]:
            return
        if toolbar.mode:
            estado_arrasto["ativo"] = False
            return
        if evento.inaxes is not ax or evento.xdata is None or evento.ydata is None:
            return
        deslocamento_x = estado_arrasto["x"] - evento.xdata
        deslocamento_y = estado_arrasto["y"] - evento.ydata
        simulacao = ultima_simulacao["valor"]
        ax.set_xlim(
            limitar_eixo(
                (
                    estado_arrasto["limites_x"][0] + deslocamento_x,
                    estado_arrasto["limites_x"][1] + deslocamento_x,
                ),
                vista_base["x"],
                simulacao["mapa"]["largura"],
            )
        )
        ax.set_ylim(
            limitar_eixo(
                (
                    estado_arrasto["limites_y"][0] + deslocamento_y,
                    estado_arrasto["limites_y"][1] + deslocamento_y,
                ),
                vista_base["y"],
                simulacao["mapa"]["altura"],
            )
        )
        estado_arrasto["movido"] = True
        canvas.draw_idle()

    def ao_soltar_mapa(evento):
        if evento.button == 1 and estado_arrasto["ativo"]:
            estado_arrasto["ativo"] = False
            if estado_arrasto["movido"]:
                toolbar.push_current()

    def redefinir_vista(_evento=None):
        if vista_base["x"] is None:
            return
        ax.set_xlim(vista_base["x"])
        ax.set_ylim(vista_base["y"])
        toolbar.update()
        toolbar.push_current()
        canvas.draw_idle()
        return "break"

    def foco_em_campo_texto():
        widget = root.focus_get()
        if widget is None:
            return False
        if isinstance(widget, (tk.Entry, ttk.Entry)):
            return True
        return widget.winfo_class() in ("Entry", "TEntry")

    def atalho_play(_evento=None):
        if foco_em_campo_texto():
            return
        alternar_play()
        return "break"

    def atalho_passo(direcao):
        if animacao["controle"] is not None:
            passo_animacao(direcao)
        return "break"

    def executar_atalho(_evento=None):
        if botao_executar.cget("state") != "disabled":
            executar()
        return "break"

    def fechar():
        estado_execucao["fechando"] = True
        cancelar_play()
        after_resultado = estado_execucao["after_resultado"]
        estado_execucao["after_resultado"] = None
        if after_resultado is not None:
            root.after_cancel(after_resultado)
        for chave in ("redesenho_id", "divisor_id"):
            after_id = estado_layout[chave]
            estado_layout[chave] = None
            if after_id is not None:
                root.after_cancel(after_id)
        plt.close("all")
        root.destroy()

    canvas_widget = canvas.get_tk_widget()
    canvas.mpl_connect("scroll_event", ao_roda)
    canvas.mpl_connect("button_press_event", ao_pressionar_mapa)
    canvas.mpl_connect("motion_notify_event", ao_mover_mapa)
    canvas.mpl_connect("button_release_event", ao_soltar_mapa)
    for variavel in variaveis.values():
        variavel.trace_add("write", atualizar_validacao)
    botao_executar.configure(command=executar)
    botao_restaurar.configure(command=restaurar_padroes)
    tabela.bind("<Button-1>", ao_clicar_tabela)
    root.bind("<Return>", executar_atalho)
    root.bind("<Control-s>", lambda _evento: (exportar_png(), "break")[1])
    root.bind("<F1>", lambda _evento: (mostrar_ajuda(), "break")[1])
    root.bind("<Escape>", limpar_destaque)
    root.bind("<space>", atalho_play)
    root.bind("<Left>", lambda _evento: atalho_passo(-1))
    root.bind("<Right>", lambda _evento: atalho_passo(1))
    canvas_widget.bind("<Home>", redefinir_vista)
    canvas_widget.bind(
        "<Configure>",
        agendar_redesenho_figura,
        add="+",
    )
    root.bind("<F11>", alternar_modo_foco)
    root.protocol("WM_DELETE_WINDOW", fechar)

    aplicar_cores_componentes()
    aplicar_estilo_tabela()
    atualizar_validacao()
    atualizar_estado(estado_atual["mensagem"], estado_atual["tipo"])
    desenhar_simulacao(reset_zoom=True)
    estado_layout["divisor_id"] = root.after_idle(
        posicionar_divisor_inicial
    )
    estado_execucao["after_resultado"] = root.after(
        80,
        receber_resultados,
    )
    root.mainloop()


if __name__ == "__main__":
    main()
