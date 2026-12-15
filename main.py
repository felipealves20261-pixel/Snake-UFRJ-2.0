# main.py
# Ponto de entrada do jogo Snake UFRJ.
# Conecta motor, persistência, gráfico e interface gráfica,
# resolvendo o caminho da pasta assets/ no VS Code e no executável (.exe).

import os
import sys

from motor import JogoSnake
from persistencia import GerenciadorHistorico
from grafico import GeradorGrafico
from interface_pygame import InterfacePygame


def obter_caminho_recurso(caminho_relativo):
    """
    Retorna o caminho absoluto para recursos (como a pasta assets/).
    Quando empacotado com PyInstaller (--onefile), usa a pasta temporária sys._MEIPASS.
    Quando rodando normalmente no VS Code (Windows/macOS), usa a pasta deste arquivo.
    """
    if hasattr(sys, "_MEIPASS"):
        pasta_base = sys._MEIPASS
    else:
        pasta_base = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(pasta_base, caminho_relativo)


def main():
    """Instancia os módulos do jogo e inicia o loop principal."""
    motor = JogoSnake(linhas=15, colunas=20)
    historico = GerenciadorHistorico(nome_arquivo="historico.json")
    gerador_grafico = GeradorGrafico()
    pasta_assets = obter_caminho_recurso("assets")

    interface = InterfacePygame(
        motor=motor,
        historico=historico,
        gerador_grafico=gerador_grafico,
        pasta_assets=pasta_assets,
    )
    interface.executar()


if __name__ == "__main__":
    main()