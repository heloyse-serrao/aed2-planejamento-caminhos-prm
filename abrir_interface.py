"""Abre a interface gráfica do simulador PRM."""

import sys
import traceback
from pathlib import Path


RAIZ_PROJETO = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ_PROJETO))


def esperar_enter():
    try:
        input("Pressione Enter para fechar...")
    except EOFError:
        pass


def main():
    try:
        from interface.janela import main as abrir_janela

        abrir_janela()
    except ModuleNotFoundError as erro:
        if erro.name in {"customtkinter", "darkdetect"}:
            print(
                "Instale as dependências: "
                "pip install -r requirements.txt"
            )
            return 1
        traceback.print_exc()
        esperar_enter()
        return 1
    except Exception:
        traceback.print_exc()
        esperar_enter()
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
