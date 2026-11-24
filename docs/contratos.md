# Contratos entre os módulos

## 1. Objetivo

Padronizar as estruturas de dados e interfaces utilizadas pelos integrantes, garantindo a compatibilidade, a integração e a qualidade dos módulos do projeto de planejamento de caminhos para robôs móveis.

## 2. Convenções gerais

- Linguagem: Python.
- Funções e variáveis em snake_case.
- Classes em PascalCase.
- Constantes em letras maiúsculas.
- Configurações centralizadas em `config.py`.
- Coordenadas representadas por tuplas `(x, y)`.
- Tempos registrados em segundos.
- Distâncias calculadas pela métrica euclidiana.
- Pesos armazenados sem arredondamento.
- Não utilizar bibliotecas prontas de grafos, buscas ou planejamento de caminhos.

## 3. Estruturas de dados

### 3.1. Ponto

Tupla contendo duas coordenadas numéricas: `(x, y)`.

### 3.2. Obstáculo

Dicionário contendo:

- `x`
- `y`
- `largura`
- `altura`

As bordas dos obstáculos serão consideradas ocupadas.

### 3.3. Mapa

Dicionário contendo:

| Campo | Tipo |
|---|---|
| largura | int |
| altura | int |
| inicio | tuple |
| objetivo | tuple |
| seed | int |
| obstaculos | list |

O campo `obstaculos` deverá conter uma lista de dicionários representando os obstáculos retangulares.

### 3.4. Grafo

Classe `Grafo` contendo:

- `vertices`: dicionário que associa identificadores inteiros às coordenadas.
- `adjacencias`: dicionário que associa identificadores inteiros às listas de vizinhos.

Cada vizinho será representado por uma tupla `(id_vertice, peso)`.

O grafo deverá ser ponderado e não direcionado.

Identificadores reservados:

- 0: posição inicial.
- 1: posição objetivo.
- 2 em diante: amostras aleatórias.

Não serão permitidos laços ou arestas duplicadas.

## 4. Módulo de ambiente

Responsável: Integrante 1.

### Arquivos

- `backend/mapa.py`
- `backend/colisao.py`
- `backend/validacao_mapa.py`

### Interfaces

| Função | Retorno |
|---|---|
| gerar_mapa(seed, ...) | dict |
| gerar_obstaculos(...) | list |
| dentro_limites(ponto, mapa) | bool |
| ponto_dentro_obstaculo(ponto, obstaculo) | bool |
| ponto_livre(ponto, mapa) | bool |
| segmento_livre(a, b, mapa) | bool |
| validar_mapa(mapa, resolucao) | bool |

Os parâmetros adicionais de geração deverão utilizar as configurações compartilhadas como valores padrão.

### Requisitos

- Gerar automaticamente o ambiente e os obstáculos.
- Respeitar os limites do mapa.
- Garantir que as posições inicial e objetivo estejam livres.
- Garantir a reprodutibilidade da geração.
- Verificar colisões entre pontos, segmentos e obstáculos.
- Validar a existência de caminho físico utilizando uma grade auxiliar.
- Descartar mapas inválidos e gerar novos.
- Não reinicializar repetidamente a mesma seed durante a regeneração.
- Informar explicitamente a falha caso o limite de tentativas seja atingido.

### Testes

- `testes/test_mapa.py`
- `testes/test_colisao.py`
- `testes/test_validacao_mapa.py`

## 5. Módulo de grafo e PRM

Responsável: Integrante 2.

### Arquivos

- `backend/grafo.py`
- `backend/prm.py`

### Interfaces da classe Grafo

| Método | Retorno |
|---|---|
| adicionar_vertice(id_vertice, ponto) | None |
| adicionar_aresta(origem, destino, peso) | None |
| obter_vizinhos(id_vertice) | list |
| obter_peso(origem, destino) | float |
| quantidade_vertices() | int |
| quantidade_arestas() | int |
| grau_medio() | float |

### Interfaces do PRM

| Função | Retorno |
|---|---|
| distancia_euclidiana(a, b) | float |
| gerar_amostras(mapa, n, rng) | list |
| encontrar_vizinhos(grafo, id_vertice, k) | list |
| construir_prm(mapa, n, k, seed) | Grafo |

### Requisitos

- Implementar a estrutura de grafo utilizando lista de adjacência própria.
- Armazenar arestas nos dois sentidos.
- Contabilizar cada aresta não direcionada apenas uma vez.
- Gerar N amostras aleatórias distintas em regiões livres.
- Adicionar as posições inicial e objetivo ao conjunto de vértices.
- Utilizar um gerador aleatório independente daquele utilizado pelo mapa.
- Identificar os k vizinhos mais próximos pela distância euclidiana.
- Excluir o próprio vértice da seleção de vizinhos.
- Adicionar somente conexões livres de colisão.
- Armazenar os pesos correspondentes às distâncias euclidianas.
- Calcular as métricas estruturais do grafo.
- Registrar a ausência de caminho no PRM sem descartar automaticamente o mapa.

### Testes

- `testes/test_grafo.py`
- `testes/test_prm.py`

## 6. Módulo de algoritmos de busca

Responsável: Integrante 3.

### Arquivos

- `backend/buscas/bfs.py`
- `backend/buscas/dfs.py`
- `backend/buscas/dijkstra.py`
- `backend/buscas/utilidades.py`

### Interfaces

| Função | Retorno |
|---|---|
| bfs(grafo, inicio, objetivo) | dict |
| dfs(grafo, inicio, objetivo) | dict |
| dijkstra(grafo, inicio, objetivo) | dict |
| reconstruir_caminho(predecessores, inicio, objetivo) | list |
| calcular_custo_caminho(grafo, caminho) | float ou None |

### Requisitos

- Implementar BFS utilizando fila.
- Implementar DFS utilizando pilha ou recursão.
- Implementar Dijkstra utilizando fila de prioridade.
- Registrar os predecessores.
- Reconstruir os caminhos encontrados.
- Registrar os vértices visitados.
- Calcular as métricas e os custos dos caminhos.
- Medir o tempo de execução.
- Tratar situações em que não existe caminho.

Os três algoritmos deverão utilizar o mesmo objeto Grafo, sem modificar sua estrutura.

### Testes

- `testes/test_buscas.py`

## 7. Resultado padronizado das buscas

Cada algoritmo deverá retornar um dicionário contendo:

| Campo | Tipo |
|---|---|
| algoritmo | str |
| encontrou_caminho | bool |
| ordem_visita | list |
| vertices_visitados | int |
| caminho | list |
| vertices_no_caminho | int |
| arestas_no_caminho | int |
| distancia_total | float ou None |
| tempo_execucao | float |

A ordem de visita deverá registrar os vértices efetivamente processados, sem duplicatas.

O caminho deverá ser representado por uma lista de identificadores de vértices.

O tempo deverá incluir a busca, a reconstrução e o cálculo das métricas do caminho, excluindo a visualização e a construção do grafo.

Quando não existir caminho:

- `encontrou_caminho = False`
- `caminho = []`
- `vertices_no_caminho = 0`
- `arestas_no_caminho = 0`
- `distancia_total = None`

Quando a origem for igual ao destino, o caminho deverá conter somente o vértice inicial e possuir custo zero.

## 8. Módulo de visualização e experimentos

Responsável: Integrante 4.

### Arquivos

- `visualizacao/visualizacao.py`
- `experimentos/experimentos.py`
- `experimentos/tabela_comparativa.py`
- `experimentos/graficos.py`

### Visualização

- Representar o ambiente e os obstáculos.
- Representar as posições inicial e objetivo.
- Representar os vértices e as arestas do PRM.
- Destacar os caminhos encontrados pela BFS, DFS e Dijkstra.
- Salvar as imagens produzidas.
- Representar adequadamente os casos em que nenhum caminho foi encontrado.

### Experimentos

- Executar os experimentos com N = 50, 100, 200 e 500.
- Executar experimentos adicionais variando k.
- Manter o mesmo mapa durante as comparações.
- Executar os três algoritmos sobre o mesmo grafo em cada execução.
- Registrar os parâmetros utilizados.
- Registrar o número de vértices, arestas e grau médio.
- Registrar o tempo de construção do grafo.
- Coletar as métricas retornadas pelos algoritmos de busca.
- Registrar os casos sem caminho.
- Gerar tabelas comparativas.
- Exportar os resultados em CSV.
- Gerar gráficos experimentais.

A visualização e os experimentos deverão utilizar as interfaces dos demais módulos, sem alterar suas estruturas internas.

As assinaturas específicas dessas funções serão acordadas entre os responsáveis antes da implementação.

### Diretórios de saída

- `resultados/imagens/`
- `resultados/tabelas/`
- `resultados/graficos/`

### Testes

- `testes/test_visualizacao.py`
- `testes/test_experimentos.py`

## 9. Integração do sistema

Responsável principal: Integrante 2, com apoio dos demais integrantes.

Arquivo: `main.py`.

Fluxo de execução:

1. Carregar os parâmetros.
2. Gerar e validar o mapa.
3. Construir o PRM.
4. Executar BFS, DFS e Dijkstra sobre o mesmo grafo.
5. Apresentar os resultados.
6. Gerar as visualizações.

A integração deverá permitir a alteração dos parâmetros seed, posições inicial e objetivo, N e k.

## 10. Testes automatizados

Cada integrante deverá implementar testes automatizados para suas funcionalidades utilizando unittest.

Os testes deverão contemplar casos normais, extremos e situações de falha.

Comando padrão de execução:

`python -m unittest discover -s testes -p "test_*.py" -v`

Todos os testes deverão passar antes da integração de uma funcionalidade.

## 11. Controle de versão

- A branch main será destinada às versões estáveis.
- A branch develop será destinada à integração.
- Criar branches de funcionalidades a partir da develop atualizada.
- Realizar commits pequenos e descritivos.
- Abrir Pull Requests para a develop.
- Solicitar revisão de outro integrante.
- Executar os testes antes da integração.
- Não modificar arquivos de outros módulos sem comunicação prévia.
- Não realizar alterações diretamente na main ou develop.

## 12. Documentação e defesa

Todos os integrantes deverão participar da elaboração do relatório, da análise dos resultados e da preparação para a defesa.

Cada integrante deverá compreender sua implementação e conhecer o funcionamento geral do sistema.

## 13. Alterações nos contratos

Qualquer mudança nas estruturas de dados, assinaturas, comportamentos ou formatos de retorno deverá ser discutida e registrada pelo grupo antes da implementação.