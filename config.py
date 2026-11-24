"""Configurações gerais do projeto de planejamento de caminhos."""

# Dimensões do ambiente
LARGURA_MAPA = 100
ALTURA_MAPA = 100

# Posições inicial e objetivo
POSICAO_INICIAL = (5, 5)
POSICAO_OBJETIVO = (95, 95)

# Configurações dos obstáculos
QUANTIDADE_OBSTACULOS = 10

LARGURA_MIN_OBSTACULO = 8
LARGURA_MAX_OBSTACULO = 20

ALTURA_MIN_OBSTACULO = 8
ALTURA_MAX_OBSTACULO = 20

# Geração aleatória
SEED = 101  # Provisória: substituir pela seed do grupo.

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