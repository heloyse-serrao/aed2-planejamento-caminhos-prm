"""Ponto de entrada do sistema de planejamento de caminhos com PRM."""

from abrir_interface import main as abrir_interface


def main():
    """Inicializa a interface gráfica do simulador."""
    return abrir_interface()


if __name__ == "__main__":
    raise SystemExit(main())