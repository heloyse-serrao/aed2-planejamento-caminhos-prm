"""Configurações gerais do projeto de planejamento de caminhos."""

# Dimensões do ambiente
LARGURA_MAPA = 100
ALTURA_MAPA = 100

# Posições inicial e objetivo
POSICAO_INICIAL = (5, 5)
POSICAO_OBJETIVO = (95, 95)

# Configurações dos obstáculos - cenário original
QUANTIDADE_OBSTACULOS = 10

LARGURA_MIN_OBSTACULO = 8
LARGURA_MAX_OBSTACULO = 20

ALTURA_MIN_OBSTACULO = 8
ALTURA_MAX_OBSTACULO = 20

# Configurações dos obstáculos - cenário experimental
QUANTIDADE_OBSTACULOS_EXPERIMENTAL = 30

LARGURA_MIN_OBSTACULO_EXPERIMENTAL = 5
LARGURA_MAX_OBSTACULO_EXPERIMENTAL = 15

ALTURA_MIN_OBSTACULO_EXPERIMENTAL = 5
ALTURA_MAX_OBSTACULO_EXPERIMENTAL = 15

# Configurações da distribuição dos obstáculos
ESPACAMENTO_MIN_OBSTACULOS = 2
MAX_TENTATIVAS_OBSTACULO = 100

# Seed principal do grupo
SEED = 101

# Seeds dos mapas experimentais
SEEDS_MAPAS_EXPERIMENTOS = (
    SEED,
    SEED + 1000,
    SEED + 2000,
)

# Configurações do PRM
NUMERO_AMOSTRAS = 100
K_VIZINHOS = 5

# Configurações da validação do mapa
RESOLUCAO_GRADE = 1
MAX_TENTATIVAS_MAPA = 100

# Configurações dos experimentos
AMOSTRAS_EXPERIMENTOS = (50, 100, 200, 500)
K_EXPERIMENTOS = (2, 5, 10, 20)
REPETICOES_EXPERIMENTOS = 5