# Interface gráfica do PRM

## O que é

Simulador gráfico opcional, feito com customtkinter e matplotlib embutido, para executar o PRM e comparar BFS, DFS e Dijkstra no mesmo grafo. É uma parte extra: o restante do projeto pode ser usado sem abrir essa interface.

**A interface usa as buscas reais do projeto** — BFS, DFS e Dijkstra — no mesmo grafo PRM.

## Requisitos e execução

- Python 3.14 (versão usada pelo grupo) e Tkinter disponível.
- Na raiz do repositório, instale as dependências com `pip install -r requirements.txt`. `customtkinter` e `darkdetect` são dependências usadas somente pela interface.
- Na raiz do repositório, dê dois cliques em `abrir_interface.bat` (Windows) ou rode `python abrir_interface.py`. Como alternativa, use `python -m interface.janela`.

```powershell
$env:OPENBLAS_NUM_THREADS = "1"
python abrir_interface.py
# Alternativa:
python -m interface.janela
```

## Como usar

- Escolha o perfil (`original` ou `experimental`), seed do mapa, N, k e seed do PRM; a seed do PRM também pode ser sorteada.
- Clique em **Executar** para gerar o mapa e comparar as buscas; a tabela apresenta os resultados.
- Em **Exibir**, altere a visibilidade de BFS, DFS, Dijkstra, arestas e vértices do PRM; clique numa linha da tabela para destacar seu caminho e use Esc para limpar o destaque.
- No mapa, use a roda para zoom, arraste com o botão esquerdo para mover e dê duplo clique para restaurar a vista.
- Redimensione a janela para ampliar o gráfico; arraste o divisor entre o gráfico e a tabela para ajustar a área de cada um.
- Pressione **F11** para ativar o Modo foco, que oculta os controles superiores, a barra lateral, a tabela e o status; pressione F11 novamente para restaurar o layout e a posição do divisor.
- Em **Animação**, selecione uma busca para percorrer sua ordem de visita, passo a passo ou com Play/Pause, e ajuste a velocidade.
- Use o interruptor **Modo escuro** para alternar o tema; **Exportar PNG...** salva a figura no caminho escolhido.
- Atalhos: Enter executa; Ctrl+S exporta PNG; F1 abre a ajuda; Esc limpa o destaque; Espaço inicia/pausa a animação (fora dos campos de texto); ←/→ avançam ou voltam um passo; F11 alterna o Modo foco.

## Buscas utilizadas

`obter_buscas()` em `janela.py` seleciona as implementações do backend:

```python
from backend.buscas.bfs import bfs
from backend.buscas.dfs import dfs
from backend.buscas.dijkstra import dijkstra

def obter_buscas():
    return {
        "BFS": bfs,
        "DFS": dfs,
        "Dijkstra": dijkstra,
    }
```

## Estrutura

- `controlador.py` — gera o ambiente e o PRM, executa as buscas e prepara o resumo.
- `entradas.py` — valida e converte os parâmetros, sem dependência de GUI.
- `animacao.py` — controla a ordem de visita e os passos da animação, sem dependência de GUI.
- `temas.py` — paletas e operações de cor, sem dependência de GUI.
- As buscas reais são importadas de `backend/buscas/`.
- `janela.py` — janela, mapa, tabela e controles; é o único módulo da interface que importa Tkinter/customtkinter e não é importado pelos testes automatizados.
- Os módulos puros `controlador`, `entradas`, `animacao` e `temas` têm testes automatizados.

## Limitações conhecidas

- Não permite editar obstáculos nem as posições de S/G; o mapa é gerado pelo perfil e pela seed.
- Os testes automatizados cobrem as partes sem janela, não a interface gráfica.
- É necessário um display gráfico; não funciona em ambiente sem display.
