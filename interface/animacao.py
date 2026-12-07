"""Controle puro de progresso para animar uma busca."""

import math


class ControleAnimacao:
    """Controla o índice de reprodução de uma ordem de visita."""

    def __init__(self, ordem_visita, caminho):
        self._ordem_visita = list(ordem_visita)
        self._caminho = list(caminho)
        self.total = len(self._ordem_visita)
        self.indice = 0

    def avancar(self):
        if self.indice < self.total:
            self.indice += 1

    def voltar(self):
        if self.indice > 0:
            self.indice -= 1

    def reiniciar(self):
        self.indice = 0

    def ir_para_fim(self):
        self.indice = self.total

    def terminou(self):
        return self.indice == self.total

    def vertices_visitados(self):
        return self._ordem_visita[:self.indice]

    def ultimo_visitado(self):
        if self.indice == 0:
            return None
        return self._ordem_visita[self.indice - 1]

    def mostrar_caminho(self):
        return self.terminou() and bool(self._caminho)


def decidir_indice_quadro(acao, indice, total):
    """Decide o quadro a exibir para uma ação da animação."""
    if (
        isinstance(indice, bool)
        or not isinstance(indice, int)
        or isinstance(total, bool)
        or not isinstance(total, int)
        or total < 0
        or not 0 <= indice <= total
    ):
        raise ValueError("O índice e o total devem formar um intervalo válido.")

    if acao in ("selecionar", "concluir", "trocar_algoritmo"):
        return total
    if acao == "reiniciar":
        return 0
    if acao == "avancar":
        return min(indice + 1, total)
    if acao == "voltar":
        return max(indice - 1, 0)
    raise ValueError(f"Ação de animação desconhecida: {acao}")


def intervalo_ms(velocidade):
    """Converte a velocidade de 1–10 em intervalo entre passos."""
    if (
        isinstance(velocidade, bool)
        or not isinstance(velocidade, (int, float))
        or not math.isfinite(velocidade)
        or not 1 <= velocidade <= 10
    ):
        raise ValueError("A velocidade deve estar entre 1 e 10.")
    return round(800 - (velocidade - 1) * (770 / 9))
