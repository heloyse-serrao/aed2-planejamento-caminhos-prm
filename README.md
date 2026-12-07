
# Planejamento de Caminhos para Robôs Móveis utilizando PRM

Trabalho Prático II da disciplina de Algoritmos e Estruturas de Dados II (AED II).

**Universidade Federal do Amazonas (UFAM)**  
**Instituto de Ciências Exatas e Tecnologia (ICET)**

## 1. Sobre o projeto

Este projeto implementa um sistema de planejamento de caminhos para robôs móveis em ambientes bidimensionais com obstáculos, utilizando uma versão simplificada do algoritmo Probabilistic Roadmap (PRM) e algoritmos de busca em grafos.

O sistema constrói automaticamente um grafo ponderado e não direcionado que representa possíveis deslocamentos pelo espaço livre, permitindo encontrar caminhos entre uma posição inicial (S) e uma posição objetivo (G).

A implementação possibilita analisar a influência dos parâmetros de construção do PRM na conectividade do grafo, na capacidade de encontrar caminhos e no desempenho dos algoritmos de busca.

## 2. Objetivos

- Representar ambientes bidimensionais com obstáculos.
- Gerar mapas aleatórios e reprodutíveis.
- Validar a existência de caminhos físicos no ambiente.
- Implementar uma estrutura própria de grafo utilizando listas de adjacência.
- Construir grafos por meio do PRM simplificado.
- Implementar e comparar BFS, DFS e Dijkstra.
- Analisar a influência da quantidade de amostras (N).
- Analisar a influência da quantidade de vizinhos candidatos (k).
- Avaliar experimentalmente o desempenho dos algoritmos.
- Visualizar os grafos, os caminhos encontrados e a exploração dos vértices.

## 3. Tecnologias utilizadas

- Python
- Matplotlib
- NumPy
- CustomTkinter
- unittest
- Git e GitHub
- GitHub Actions

As operações fundamentais de grafos, os algoritmos de busca e o planejamento de caminhos foram implementados sem utilizar bibliotecas prontas para essas finalidades.

## 4. Características do ambiente

### Configurações gerais

| Parâmetro | Valor |
|---|---|
| Dimensões do ambiente | 100 × 100 |
| Posição inicial (S) | (5, 5) |
| Posição objetivo (G) | (95, 95) |
| Seed principal | 101 |
| Resolução da grade de validação | 1 |
| Quantidade padrão de amostras (N) | 100 |
| Quantidade padrão de vizinhos candidatos (k) | 5 |

### Perfis de ambiente

| Característica | Original | Experimental |
|---|---:|---:|
| Quantidade de obstáculos | 10 | 30 |
| Largura mínima | 8 | 5 |
| Largura máxima | 20 | 15 |
| Altura mínima | 8 | 5 |
| Altura máxima | 20 | 15 |
| Espaçamento mínimo | 2 | 2 |

O perfil original utiliza os parâmetros recomendados no enunciado do trabalho. O perfil experimental disponibiliza uma configuração adicional com maior quantidade de obstáculos, permitindo investigar ambientes potencialmente mais complexos.

Os obstáculos são gerados aleatoriamente, respeitando os limites do ambiente, as posições inicial e objetivo e as restrições de posicionamento.

A utilização de sementes aleatórias garante a reprodução dos mapas quando mantidas as mesmas configurações de geração.

Antes da construção do PRM, o ambiente é validado por meio de uma grade auxiliar. Mapas considerados inválidos são descartados e uma nova tentativa de geração é realizada.

## 5. Construção do PRM

O Probabilistic Roadmap (PRM) é um método probabilístico de planejamento de caminhos que representa o espaço livre por meio de um grafo.

A construção do grafo ocorre nas seguintes etapas:

1. Geração e validação do ambiente.
2. Amostragem aleatória de N pontos distintos no espaço livre.
3. Inclusão das posições inicial e objetivo.
4. Identificação dos k vizinhos mais próximos de cada vértice.
5. Verificação de colisões entre os vértices candidatos.
6. Inserção das arestas livres de colisões.
7. Atribuição dos pesos correspondentes às distâncias euclidianas.

### Representação do grafo

O grafo construído possui as seguintes características:

- Ponderado.
- Não direcionado.
- Representado por listas de adjacência.
- Sem laços.
- Sem arestas duplicadas.
- Arestas livres de colisões com obstáculos.

Cada vértice representa uma posição no ambiente, enquanto cada aresta representa uma conexão válida entre duas posições.

### Peso das arestas

O peso de uma aresta corresponde à distância euclidiana entre seus vértices.

Dados dois pontos A e B:

$$
A = (x_1, y_1)
$$

$$
B = (x_2, y_2)
$$

O peso da aresta é calculado por:

$$
w(A,B)=\sqrt{(x_2-x_1)^2+(y_2-y_1)^2}
$$

A distância total de um caminho corresponde à soma dos pesos das arestas que o compõem.

### Métricas estruturais

O PRM contém N amostras aleatórias e dois vértices adicionais, correspondentes às posições inicial e objetivo.

$$
|V| = N + 2
$$

O grau médio do grafo não direcionado é calculado por:

$$
\overline{d}=\frac{2|E|}{|V|}
$$

Em que:

- V representa o conjunto de vértices.
- E representa o conjunto de arestas.

A existência de um caminho físico no ambiente não garante que o PRM consiga representá-lo com uma quantidade finita de amostras e conexões.

## 6. Algoritmos de busca

| Algoritmo | Estrutura utilizada | Característica |
|---|---|---|
| BFS — Busca em Largura | Fila | Encontra um caminho com o menor número de arestas |
| DFS — Busca em Profundidade | Pilha ou recursão | Explora caminhos em profundidade, sem garantir custo mínimo |
| Dijkstra | Fila de prioridade | Encontra um caminho de menor custo no grafo ponderado |

Os três algoritmos são executados sobre o mesmo grafo em cada configuração experimental, permitindo uma comparação sob condições equivalentes.

A BFS minimiza a quantidade de arestas percorridas, enquanto Dijkstra minimiza a soma dos pesos das arestas do caminho.

Consequentemente, o caminho com menor quantidade de arestas não necessariamente possui a menor distância geométrica.

## 7. Estrutura do repositório

| Diretório ou arquivo | Responsabilidade |
|---|---|
| `backend/` | Ambiente, colisões, validação, grafo e PRM |
| `backend/buscas/` | Algoritmos BFS, DFS e Dijkstra |
| `interface/` | Interface gráfica e animações |
| `visualizacao/` | Representações gráficas do ambiente e dos caminhos |
| `experimentos/` | Execução dos experimentos, tabelas e gráficos |
| `resultados/` | Resultados experimentais e imagens |
| `testes/` | Testes automatizados |
| `docs/` | Documentação técnica |
| `.github/workflows/` | Automação dos testes |
| `config.py` | Configurações gerais |
| `main.py` | Ponto de entrada do sistema |
| `abrir_interface.py` | Inicialização da interface gráfica |
| `requirements.txt` | Dependências do projeto |

## 8. Instalação

### Pré-requisitos

- Python 3.14 (versão utilizada no desenvolvimento).
- Git.
- Ambiente com suporte à interface gráfica.

### Clonagem do repositório

```bash
git clone https://github.com/heloyse-serrao/aed2-planejamento-caminhos-prm.git
cd aed2-planejamento-caminhos-prm
```

### Criação do ambiente virtual

```bash
python -m venv .venv
```

### Ativação no Windows (PowerShell)

```powershell
.\.venv\Scripts\Activate.ps1
```

### Ativação no Linux ou macOS

```bash
source .venv/bin/activate
```

### Instalação das dependências

```bash
python -m pip install -r requirements.txt
```

### Verificação das dependências

```bash
python -m pip check
```

## 9. Execução do sistema

Para iniciar a interface gráfica:

```bash
python main.py
```

Alternativamente:

```bash
python abrir_interface.py
```

### Funcionalidades da interface

- Seleção do perfil do ambiente.
- Configuração da seed do mapa.
- Configuração da quantidade de amostras N.
- Configuração da quantidade de vizinhos candidatos k.
- Configuração da seed do PRM.
- Geração e visualização do ambiente.
- Visualização dos vértices e das arestas do grafo.
- Comparação dos caminhos encontrados.
- Apresentação das métricas dos algoritmos.
- Animação da exploração dos vértices.
- Controle da velocidade de animação.
- Exportação de imagens.
- Representação dos casos em que nenhum caminho é encontrado.

## 10. Demonstração do sistema

### Comparação dos algoritmos de busca

![Comparação entre BFS, DFS e Dijkstra](resultados/imagens/comparativa.png)

### Busca em Largura (BFS)

![Caminho encontrado pela BFS](resultados/imagens/bfs.png)

### Busca em Profundidade (DFS)

![Caminho encontrado pela DFS](resultados/imagens/dfs.png)

### Algoritmo de Dijkstra

![Caminho encontrado por Dijkstra](resultados/imagens/dijkstra.png)

## 11. Metodologia experimental

Os experimentos avaliam a influência dos parâmetros N e k na estrutura do grafo, na capacidade de encontrar caminhos e no desempenho dos algoritmos de busca.

### Experimento A — Influência da quantidade de amostras

Neste experimento, a quantidade de vizinhos candidatos permanece fixa, enquanto a quantidade de amostras varia.

| Parâmetro | Valores |
|---|---|
| N | 50, 100, 200 e 500 |
| k | 5 |

### Experimento B — Influência da quantidade de vizinhos

Neste experimento, a quantidade de amostras permanece fixa, enquanto a quantidade de vizinhos candidatos varia.

| Parâmetro | Valores |
|---|---|
| N | 100 |
| k | 2, 5, 10 e 20 |

### Configurações dos resultados publicados

| Parâmetro | Valor |
|---|---|
| Perfil do ambiente | Original |
| Quantidade de obstáculos | 10 |
| Quantidade de mapas | 3 |
| Seeds dos mapas | 101, 1101 e 2101 |
| Seeds do PRM | 101, 102, 103, 104 e 105 |
| Repetições por configuração | 5 |
| Algoritmos avaliados | BFS, DFS e Dijkstra |
| Construções de grafos | 120 |
| Registros individuais de buscas | 360 |

As seeds dos mapas determinam a geração dos obstáculos, enquanto as seeds do PRM determinam a geração das amostras aleatórias utilizadas na construção dos grafos.

A utilização de diferentes mapas e repetições permite avaliar o comportamento dos algoritmos sob diferentes configurações, mantendo a reprodutibilidade dos experimentos.

### Métricas coletadas

| Métrica | Descrição |
|---|---|
| Número de vértices | Quantidade de vértices do PRM |
| Número de arestas | Quantidade de conexões válidas |
| Grau médio | Número médio de conexões por vértice |
| Existência de caminho | Indica se S e G estão conectados no grafo |
| Vértices visitados | Quantidade de vértices processados pela busca |
| Vértices no caminho | Quantidade de vértices do caminho encontrado |
| Arestas no caminho | Quantidade de conexões do caminho encontrado |
| Distância total | Soma dos pesos das arestas do caminho |
| Tempo de construção | Tempo necessário para construir o PRM |
| Tempo de busca | Tempo necessário para executar o algoritmo |
| Taxa de sucesso | Proporção de execuções com caminho encontrado |

Os casos em que nenhum caminho é encontrado são registrados explicitamente e considerados no cálculo da taxa de sucesso.

As médias relacionadas ao comprimento e à distância dos caminhos consideram as execuções bem-sucedidas.

## 12. Reprodução dos experimentos

### Execução geral

Para executar os experimentos com as configurações padrão do projeto:

```bash
python -m experimentos.executar_todos
```

### Reprodução dos resultados publicados

Para reproduzir especificamente o conjunto experimental A e B disponibilizado neste repositório, execute no PowerShell:

```powershell
@'
from experimentos.experimentos import gerar_ambientes
from experimentos.executar_todos import principal

ambientes = gerar_ambientes(
    perfis=("original",),
    seeds=(101, 1101, 2101),
)

principal(
    pasta_saida="resultados/reproducao",
    ambientes=ambientes,
    repeticoes=5,
)
'@ | python -
```

Os arquivos reproduzidos serão armazenados em:

```text
resultados/reproducao/
```

Essa organização preserva os resultados originalmente publicados.

Os tempos de execução podem apresentar variações conforme o hardware, o sistema operacional e as condições de processamento.

## 13. Resultados experimentais

### Taxa de sucesso — Experimento A

| Amostras (N) | Vértices | Grafos com caminho | Taxa de sucesso |
|---:|---:|---:|---:|
| 50 | 52 | 12 de 15 | 80,00% |
| 100 | 102 | 12 de 15 | 80,00% |
| 200 | 202 | 13 de 15 | 86,67% |
| 500 | 502 | 15 de 15 | 100,00% |

Os resultados indicam que o aumento da quantidade de amostras favoreceu a representação do espaço livre e a capacidade de encontrar caminhos nas configurações avaliadas.

Entretanto, uma quantidade maior de amostras não garante, isoladamente, um caminho de menor distância geométrica ou sucesso em qualquer ambiente.

### Influência da quantidade de amostras no número de arestas

![Relação entre amostras e arestas](resultados/experimentos_relatorio/graficos/perfis/original/amostras_arestas_original.png)

### Influência da quantidade de amostras no grau médio

![Relação entre amostras e grau médio](resultados/experimentos_relatorio/graficos/perfis/original/amostras_grau_medio_original.png)

### Quantidade de vértices visitados

![Comparação dos vértices visitados](resultados/experimentos_relatorio/graficos/perfis/original/amostras_visitados_original.png)

### Distância total dos caminhos

![Comparação da distância dos caminhos](resultados/experimentos_relatorio/graficos/perfis/original/amostras_distancia_original.png)

### Tempo de construção do PRM

![Tempo de construção do PRM](resultados/experimentos_relatorio/graficos/perfis/original/amostras_tempo_construcao_original.png)

### Tempo de execução das buscas

![Tempo de execução das buscas](resultados/experimentos_relatorio/graficos/perfis/original/amostras_tempo_busca_original.png)

### Influência do parâmetro k

![Influência de k na conectividade](resultados/experimentos_relatorio/graficos/perfis/original/k_conectividade_original.png)

O aumento de k amplia a quantidade de vizinhos candidatos à conexão, podendo favorecer a conectividade do grafo e a existência de caminhos entre S e G.

Por outro lado, valores elevados de k podem aumentar a quantidade de verificações de colisão, o número de arestas e o custo computacional de construção e exploração do grafo.

## 14. Dados e arquivos experimentais

Os resultados publicados incluem 360 registros individuais de buscas, 13 arquivos CSV e 28 gráficos experimentais.

### Dados brutos

- [Registros completos dos experimentos](resultados/experimentos_relatorio/tabelas/registros_experimentos.csv)

### Tabelas agregadas

- [Experimento A — Influência de N](resultados/experimentos_relatorio/tabelas/perfis/experimento_a_original.csv)
- [Experimento B — Influência de k](resultados/experimentos_relatorio/tabelas/perfis/experimento_b_original.csv)
- [Tabela comparativa da seção 17 do enunciado](resultados/experimentos_relatorio/tabelas/secao17/secao17_experimento_a_original.csv)

### Resultados individuais por mapa

| Seed do mapa | Experimento A | Experimento B | Gráficos |
|---|---|---|---|
| 101 | [CSV](resultados/experimentos_relatorio/tabelas/ambientes/experimento_a_original_seed101.csv) | [CSV](resultados/experimentos_relatorio/tabelas/ambientes/experimento_b_original_seed101.csv) | [Visualizar](resultados/experimentos_relatorio/graficos/ambientes/original_seed101/) |
| 1101 | [CSV](resultados/experimentos_relatorio/tabelas/ambientes/experimento_a_original_seed1101.csv) | [CSV](resultados/experimentos_relatorio/tabelas/ambientes/experimento_b_original_seed1101.csv) | [Visualizar](resultados/experimentos_relatorio/graficos/ambientes/original_seed1101/) |
| 2101 | [CSV](resultados/experimentos_relatorio/tabelas/ambientes/experimento_a_original_seed2101.csv) | [CSV](resultados/experimentos_relatorio/tabelas/ambientes/experimento_b_original_seed2101.csv) | [Visualizar](resultados/experimentos_relatorio/graficos/ambientes/original_seed2101/) |

### Diretórios completos

- [Tabelas experimentais](resultados/experimentos_relatorio/tabelas/)
- [Tabelas por ambiente](resultados/experimentos_relatorio/tabelas/ambientes/)
- [Tabelas da seção 17](resultados/experimentos_relatorio/tabelas/secao17/)
- [Gráficos por ambiente](resultados/experimentos_relatorio/graficos/ambientes/)
- [Gráficos agregados](resultados/experimentos_relatorio/graficos/perfis/original/)

## 15. Testes automatizados

Os testes automatizados foram implementados utilizando o módulo `unittest` da biblioteca padrão do Python.

Para executar todos os testes:

```bash
python -m unittest discover -s testes -p "test_*.py" -v
```

A suíte de testes contempla:

- Configurações gerais.
- Geração dos mapas.
- Distribuição dos obstáculos.
- Reprodutibilidade.
- Detecção de colisões.
- Validação dos ambientes.
- Estrutura e operações do grafo.
- Construção do PRM.
- Algoritmos BFS, DFS e Dijkstra.
- Integração dos módulos.
- Visualização.
- Experimentos.
- Geração de tabelas e gráficos.

O projeto também possui um fluxo de integração contínua utilizando GitHub Actions para automatizar a execução dos testes.

## 16. Documentação técnica

As estruturas de dados, interfaces, responsabilidades e convenções utilizadas durante o desenvolvimento encontram-se disponíveis em:

- [Contratos entre os módulos](docs/contratos.md)

## 17. Contexto acadêmico

Projeto desenvolvido como Trabalho Prático II da disciplina de Algoritmos e Estruturas de Dados II, da Universidade Federal do Amazonas (UFAM), com o objetivo de aplicar conceitos de grafos, estruturas de dados e algoritmos de busca ao problema de planejamento de caminhos para robôs móveis.

O projeto contempla a implementação das estruturas fundamentais, a integração dos algoritmos, a avaliação experimental e a visualização dos resultados.
