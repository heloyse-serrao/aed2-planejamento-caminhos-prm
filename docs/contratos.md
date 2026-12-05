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

As coordenadas `x` e `y` representam o canto inferior esquerdo do obstáculo retangular.

As bordas dos obstáculos serão consideradas ocupadas.

Durante a geração automática dos ambientes, os obstáculos deverão:

- Possuir dimensões positivas.
- Estar completamente contidos nos limites do mapa.
- Não ocupar as posições inicial e objetivo.
- Não apresentar sobreposição.
- Respeitar o espaçamento mínimo definido em `config.py`.

O espaçamento será verificado por meio da separação horizontal ou vertical entre os obstáculos.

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

Os pesos das arestas deverão ser positivos e finitos, correspondendo à distância euclidiana entre os vértices conectados pelo PRM.

Caso uma aresta existente seja adicionada novamente, o peso original deverá ser preservado.

As listas de adjacência deverão manter a simetria das conexões, armazenando o mesmo peso nos dois sentidos.

Os vértices isolados deverão ser considerados no cálculo das métricas estruturais do grafo.

Os atributos `vertices` e `adjacencias` poderão ser consultados pelos demais módulos, mas não deverão ser modificados diretamente.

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

A função `gerar_mapa()` deverá permitir a parametrização de:

- Seed do mapa (`seed`).
- Dimensões do ambiente (`largura`, `altura`).
- Posições inicial e objetivo (`inicio`, `objetivo`).
- Quantidade de obstáculos (`quantidade`).
- Resolução da grade auxiliar (`resolucao`).
- Limite de tentativas de geração do mapa (`max_tentativas`).
- Largura mínima e máxima dos obstáculos (`largura_min`, `largura_max`).
- Altura mínima e máxima dos obstáculos (`altura_min`, `altura_max`).
- Espaçamento mínimo entre obstáculos (`espacamento`).
- Limite de tentativas de posicionamento por obstáculo (`max_tentativas_obstaculo`).

### Configurações dos ambientes

O sistema disponibilizará dois perfis de ambiente para avaliar a influência das características dos obstáculos no planejamento de caminhos.

| Parâmetro | Cenário original | Cenário experimental |
|---|---|---|
| Largura do ambiente | 100 | 100 |
| Altura do ambiente | 100 | 100 |
| Posição inicial | (5, 5) | (5, 5) |
| Posição objetivo | (95, 95) | (95, 95) |
| Quantidade de obstáculos | 10 | 30 |
| Largura mínima dos obstáculos | 8 | 5 |
| Largura máxima dos obstáculos | 20 | 15 |
| Altura mínima dos obstáculos | 8 | 5 |
| Altura máxima dos obstáculos | 20 | 15 |
| Espaçamento mínimo | 2 | 2 |
| Resolução da grade auxiliar | 1 | 1 |
| Tentativas por obstáculo | 100 | 100 |
| Tentativas de geração do mapa | 100 | 100 |

O cenário original será mantido como configuração padrão do sistema. O cenário experimental será utilizado como configuração complementar para avaliar o comportamento dos algoritmos em ambientes com maior quantidade de obstáculos.

### Geração e distribuição dos obstáculos

- Gerar obstáculos retangulares com dimensões aleatórias dentro dos intervalos estabelecidos.
- Distribuir os obstáculos aleatoriamente pelo ambiente, sem restringir sua geração a regiões fixas.
- Impedir a sobreposição entre obstáculos.
- Respeitar o espaçamento mínimo estabelecido.
- Limitar a quantidade de tentativas de posicionamento.
- Descartar a configuração quando não for possível posicionar todos os obstáculos dentro do limite de tentativas.

### Requisitos

- Gerar automaticamente o ambiente e os obstáculos.
- Respeitar os limites do mapa.
- Garantir que as posições inicial e objetivo estejam livres.
- Garantir a reprodutibilidade da geração.
- Verificar colisões entre pontos, segmentos e obstáculos.
- Considerar as bordas dos obstáculos como regiões ocupadas.
- Validar a existência de caminho físico utilizando uma grade auxiliar e busca em largura.
- Verificar a ausência de colisões nos segmentos entre células vizinhas.
- Verificar as conexões entre as posições reais inicial e objetivo e seus respectivos pontos na grade auxiliar.
- Descartar mapas que não atendam aos critérios de geração e validação.
- Não reinicializar repetidamente a mesma seed durante a regeneração.
- Informar explicitamente a falha caso o limite de tentativas seja atingido.

### Reprodutibilidade

A geração do ambiente deverá utilizar um gerador pseudoaleatório independente.

A utilização da mesma seed, dos mesmos parâmetros e da mesma implementação deverá produzir o mesmo ambiente.

A seed principal será definida em `config.py`. Para os experimentos complementares, serão utilizadas três seeds de mapa:

- `SEED`
- `SEED + 1000`
- `SEED + 2000`

Considerando a configuração atual, essas seeds correspondem a 101, 1101 e 2101.

Na proposta experimental atual, cada seed será utilizada nos dois perfis de ambiente, totalizando seis mapas experimentais. A definição final seguirá a metodologia acordada na seção 8.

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

- Implementar a estrutura de grafo utilizando listas de adjacência próprias.
- Armazenar arestas nos dois sentidos.
- Contabilizar cada aresta não direcionada apenas uma vez.
- Gerar N amostras aleatórias distintas em regiões livres do ambiente contínuo.
- Impedir que as amostras coincidam com as posições inicial e objetivo.
- Adicionar as posições inicial e objetivo ao conjunto de vértices, totalizando N + 2 vértices.
- Validar as posições inicial e objetivo antes da construção do grafo.
- Utilizar um gerador aleatório independente daquele utilizado pelo mapa.
- Limitar a quantidade de tentativas de geração das amostras.
- Identificar os k vizinhos candidatos mais próximos pela distância euclidiana.
- Excluir o próprio vértice da seleção de vizinhos.
- Utilizar os identificadores dos vértices como critério de desempate entre distâncias iguais.
- Evitar verificações repetidas de um mesmo par de vértices.
- Adicionar somente conexões livres de colisão.
- Armazenar os pesos correspondentes às distâncias euclidianas.
- Calcular as métricas estruturais do grafo.
- Permitir a construção de grafos com vértices isolados ou componentes desconectados.
- Retornar o grafo construído independentemente da existência de caminho entre as posições inicial e objetivo.
- Não regenerar automaticamente o mapa ou o PRM em razão da ausência de caminho.

### Configurações do PRM

| Parâmetro | Valor padrão |
|---|---|
| Quantidade de amostras (N) | 100 |
| Quantidade de vizinhos candidatos (k) | 5 |
| Seed do PRM | SEED |

O parâmetro k representa a quantidade máxima de vizinhos candidatos selecionados por cada vértice, limitada à quantidade de vértices disponíveis.

O grau final de um vértice poderá ser inferior ou superior a k, considerando as conexões rejeitadas por colisão e as conexões recebidas de outros vértices.

A seed do PRM deverá ser controlada independentemente da seed utilizada para gerar o ambiente.

A utilização do mesmo mapa, da mesma seed do PRM e dos mesmos parâmetros N e k deverá produzir o mesmo grafo.

A ausência de caminho entre as posições inicial e objetivo deverá ser identificada pelos algoritmos de busca e registrada nos resultados experimentais, sem invalidar automaticamente o mapa.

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

Os experimentos deverão avaliar a influência da quantidade de amostras, da quantidade de vizinhos candidatos e das características dos ambientes no desempenho do planejamento de caminhos.

Serão considerados dois perfis de ambiente:

- Cenário original: 10 obstáculos.
- Cenário experimental: 30 obstáculos.

Na proposta experimental atual, cada perfil será avaliado utilizando as três seeds de mapa definidas em `config.py`, totalizando seis ambientes.

A quantidade definitiva de ambientes será estabelecida pelo grupo antes da execução dos experimentos finais, podendo ser adotada uma metodologia simplificada com um único ambiente fixo. Os requisitos experimentais abaixo descrevem a proposta atual e deverão ser ajustados caso o grupo opte pela simplificação.

#### Experimento A — Influência da quantidade de amostras

- Variar N entre 50, 100, 200 e 500.
- Manter k = 5.
- Executar cinco repetições por configuração em cada ambiente.
- Avaliar a influência da amostragem sobre a estrutura do grafo, a conectividade e o desempenho das buscas.

#### Experimento B — Influência da quantidade de vizinhos

- Manter N = 100.
- Variar k entre 2, 5, 10 e 20.
- Executar cinco repetições por configuração em cada ambiente.
- Avaliar a influência das conexões sobre a estrutura do grafo, a conectividade e o desempenho das buscas.

#### Controle experimental

- Utilizar os mesmos mapas durante as comparações de N e k.
- Controlar separadamente as seeds do mapa e do PRM.
- Utilizar cinco seeds consecutivas do PRM, calculadas a partir da seed principal.
- Utilizar a mesma sequência de seeds do PRM nas configurações comparadas.
- Construir um único grafo para cada configuração e repetição.
- Executar BFS, DFS e Dijkstra sobre o mesmo objeto Grafo.
- Não modificar a estrutura do grafo durante as buscas.
- Registrar os casos sem caminho, sem substituir ou descartar automaticamente essas execuções.
- Excluir a geração do mapa e a visualização das medições do tempo de construção do PRM e do tempo das buscas.
- Realizar as medições em condições de execução comparáveis.

#### Dados registrados

Cada registro experimental deverá permitir identificar:

- Experimento realizado.
- Perfil do ambiente.
- Seed do mapa.
- Seed do PRM.
- Quantidade de obstáculos.
- Quantidade de amostras (N).
- Quantidade de vizinhos candidatos (k).
- Número da repetição.
- Algoritmo de busca.
- Quantidade de vértices.
- Quantidade de arestas.
- Grau médio.
- Tempo de construção do PRM.
- Existência de caminho.
- Quantidade de vértices visitados.
- Quantidade de vértices no caminho.
- Quantidade de arestas no caminho.
- Distância total do caminho.
- Tempo de execução da busca.

#### Tratamento dos resultados

- Exportar os registros experimentais em formato CSV.
- Gerar tabelas comparativas e gráficos experimentais.
- Calcular as médias das métricas para cada configuração.
- Calcular as taxas de sucesso considerando todas as repetições.
- Considerar somente as execuções bem-sucedidas no cálculo das médias relacionadas ao comprimento e à distância dos caminhos.
- Preservar a identificação do perfil do ambiente e da seed do mapa.
- Apresentar comparações individuais por ambiente e comparações agregadas por perfil.
- Evitar a combinação indevida de resultados pertencentes a diferentes configurações experimentais.

Os resultados deverão permitir analisar as relações entre os parâmetros do PRM, as características dos ambientes, a conectividade do grafo e o desempenho dos algoritmos de busca.

Como os dois perfis apresentam diferenças tanto na quantidade quanto nas dimensões dos obstáculos, a comparação entre eles deverá ser interpretada como uma avaliação de diferentes configurações de ambiente, e não como uma análise isolada da quantidade de obstáculos.

A visualização e os experimentos deverão utilizar as interfaces dos demais módulos, sem alterar suas estruturas internas.

As assinaturas específicas e as adaptações necessárias para a integração deverão ser acordadas entre os responsáveis.

### Diretórios de saída

- `resultados/imagens/`
- `resultados/tabelas/`
- `resultados/graficos/`

### Testes

- `testes/test_visualizacao.py`
- `testes/test_experimentos.py`
- `testes/test_tabela_comparativa.py`
- `testes/test_graficos.py`

## 9. Integração do sistema

Responsável principal: Integrante 2, com apoio dos demais integrantes.

Arquivo: `main.py`.

### Fluxo de execução

1. Carregar e validar os parâmetros.
2. Selecionar o perfil de ambiente.
3. Gerar e validar o mapa.
4. Construir o PRM.
5. Executar BFS, DFS e Dijkstra sobre o mesmo grafo.
6. Coletar as métricas estruturais e os resultados das buscas.
7. Apresentar os resultados.
8. Gerar e salvar as visualizações.
9. Executar os experimentos quando solicitado.
10. Exportar os registros, tabelas e gráficos experimentais.

### Parâmetros configuráveis

A integração deverá permitir a configuração de:

- Perfil de ambiente.
- Seed do mapa.
- Seed do PRM.
- Posição inicial.
- Posição objetivo.
- Quantidade de amostras (N).
- Quantidade de vizinhos candidatos (k).

Os valores padrão deverão ser centralizados em `config.py`.

O módulo de integração deverá utilizar as interfaces públicas dos demais módulos, sem duplicar suas implementações.

A ausência de caminho deverá ser apresentada como resultado válido da execução, sem provocar o encerramento indevido do sistema.

Os arquivos produzidos deverão ser organizados de modo a permitir a identificação dos ambientes, parâmetros e experimentos utilizados, evitando a sobrescrita indevida de resultados.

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

### Documentação do repositório

O arquivo `README.md` deverá apresentar:

- Identificação do projeto e dos integrantes.
- Descrição do problema.
- Estrutura e organização dos módulos.
- Dependências e requisitos de execução.
- Instruções de instalação.
- Instruções de execução do sistema.
- Instruções de execução dos testes.
- Configurações padrão.
- Seeds utilizadas.
- Descrição dos perfis de ambiente.
- Instruções para reprodução dos experimentos.

### Relatório

O relatório deverá apresentar:

- Introdução.
- Descrição do problema.
- Representação do ambiente.
- Estrutura de dados do grafo.
- Implementação do PRM simplificado.
- Algoritmos de busca.
- Metodologia experimental.
- Resultados obtidos.
- Tabelas e gráficos comparativos.
- Discussão dos resultados.
- Respostas às questões de análise propostas no enunciado.
- Conclusão.
- Referências utilizadas.

Deverão ser apresentadas imagens dos ambientes, dos grafos construídos pelo PRM e dos caminhos encontrados pelos algoritmos de busca.

### Defesa

Todos os integrantes deverão compreender:

- As estruturas de dados utilizadas.
- A representação do grafo ponderado e não direcionado.
- O cálculo da distância euclidiana.
- A geração e validação dos ambientes.
- A construção do PRM.
- O funcionamento de BFS, DFS e Dijkstra.
- A complexidade computacional dos principais métodos.
- A influência dos parâmetros N e k.
- As limitações do PRM simplificado.
- A metodologia e os resultados experimentais.

## 13. Alterações nos contratos

Qualquer mudança nas estruturas de dados, assinaturas, comportamentos ou formatos de retorno deverá ser discutida e registrada pelo grupo antes da implementação.
