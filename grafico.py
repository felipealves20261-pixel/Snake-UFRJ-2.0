# grafico.py
# Gera o gráfico de linhas (maçãs acumuladas x tempo) comparando múltiplas rodadas.
# Usa o backend "Agg" para salvar em PNG sem abrir janela extra (compatível com macOS e Windows).

import os
import matplotlib

# Configura o Matplotlib para desenhar em segundo plano (antes de importar pyplot)
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator


class GeradorGrafico:
    """Cria o gráfico de evolução das partidas em formato PNG."""

    def __init__(self):
        # Cores usadas para as rodadas anteriores
        self.cores_anteriores = (
            "#64748B",  # Cinza azulado
            "#3B82F6",  # Azul
            "#8B5CF6",  # Roxo
            "#F59E0B",  # Âmbar
            "#06B6D4",  # Ciano
        )
        # Cor de destaque para a partida atual (última da lista)
        self.cor_atual = "#DC2626"  # Vermelho

    def _extrair_eixos(self, linha_do_tempo):
        """Separa [[tempo, macas], ...] em duas listas: tempos e macas."""
        tempos = []
        macas = []
        for ponto in linha_do_tempo:
            if len(ponto) >= 2:
                tempos.append(float(ponto[0]))
                macas.append(int(ponto[1]))
        return tempos, macas

    def gerar_grafico_linhas(self, partidas, caminho_saida, largura_px=600, altura_px=380):
        """
        Gera e salva o gráfico de linhas (maçãs acumuladas x tempo) em caminho_saida.
        Retorna True se salvou corretamente, ou False em caso de erro.
        """
        dpi = 100
        fig, ax = plt.subplots(figsize=(largura_px / dpi, altura_px / dpi), dpi=dpi)

        # Fundo claro para boa leitura na tela e no projetor da apresentação
        fig.patch.set_facecolor("#F8FAFC")
        ax.set_facecolor("#FFFFFF")

        if not partidas:
            ax.text(
                0.5,
                0.5,
                "Nenhuma partida registrada ainda.",
                ha="center",
                va="center",
                fontsize=12,
                color="#475569",
                transform=ax.transAxes,
            )
            ax.set_xticks([])
            ax.set_yticks([])
        else:
            indice_ultima = len(partidas) - 1
            maior_tempo = 0.0
            maior_macas = 0

            for indice, partida in enumerate(partidas):
                linha_do_tempo = partida.get("linha_do_tempo", [])
                tempos, macas = self._extrair_eixos(linha_do_tempo)

                if len(tempos) == 0:
                    continue

                if tempos[-1] > maior_tempo:
                    maior_tempo = tempos[-1]
                if max(macas) > maior_macas:
                    maior_macas = max(macas)

                numero_rodada = partida.get("rodada", indice + 1)
                total_macas = partida.get("macas", macas[-1])

                # Destaca a partida mais recente (atual) em relação às anteriores
                if indice == indice_ultima:
                    rotulo = f"Rodada {numero_rodada} (Atual: {total_macas})"
                    ax.plot(
                        tempos,
                        macas,
                        color=self.cor_atual,
                        linewidth=2.8,
                        marker="o",
                        markersize=5,
                        label=rotulo,
                        zorder=10,
                    )
                else:
                    cor = self.cores_anteriores[indice % len(self.cores_anteriores)]
                    rotulo = f"Rodada {numero_rodada} ({total_macas} maçãs)"
                    ax.plot(
                        tempos,
                        macas,
                        color=cor,
                        linewidth=1.6,
                        linestyle="--",
                        marker="o",
                        markersize=3.5,
                        alpha=0.75,
                        label=rotulo,
                    )

            # Ajusta limites dos eixos para evitar gráfico achatado quando pontuação é 0
            ax.set_xlim(left=0, right=max(maior_tempo * 1.05, 1.0))
            ax.set_ylim(bottom=0, top=max(maior_macas + 1, 2))
            ax.yaxis.set_major_locator(MaxNLocator(integer=True))
            ax.grid(True, linestyle=":", color="#CBD5E1", alpha=0.8)
            ax.legend(loc="upper left", fontsize=8, frameon=True, facecolor="#FFFFFF")

        # Títulos e rótulos
        ax.set_title(
            "Evolução das Partidas (Maçãs Acumuladas × Tempo)",
            fontsize=11,
            fontweight="bold",
            color="#0F172A",
            pad=10,
        )
        ax.set_xlabel("Tempo da partida (segundos)", fontsize=9, color="#334155")
        ax.set_ylabel("Maçãs acumuladas", fontsize=9, color="#334155")

        # Remove bordas superior e direita para um visual mais limpo
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        plt.tight_layout()

        try:
            pasta_destino = os.path.dirname(caminho_saida)
            if pasta_destino:
                os.makedirs(pasta_destino, exist_ok=True)
            fig.savefig(caminho_saida, dpi=dpi)
            sucesso = True
        except OSError as erro:
            print("Aviso: não foi possível salvar o gráfico:", erro)
            sucesso = False
        finally:
            # Fecha a figura para liberar memória a cada rodada
            plt.close(fig)

        return sucesso


# --- TESTE RÁPIDO NO TERMINAL ---
if __name__ == "__main__":
    print("=== Testando grafico.py ===")
    gerador = GeradorGrafico()

    partidas_exemplo = [
        {
            "rodada": 1,
            "macas": 3,
            "linha_do_tempo": [[0.0, 0], [4.0, 1], [9.5, 2], [15.0, 3], [18.0, 3]],
        },
        {
            "rodada": 2,
            "macas": 5,
            "linha_do_tempo": [
                [0.0, 0],
                [3.0, 1],
                [6.2, 2],
                [10.0, 3],
                [13.8, 4],
                [17.5, 5],
                [21.0, 5],
            ],
        },
        {
            "rodada": 3,
            "macas": 6,
            "linha_do_tempo": [
                [0.0, 0],
                [2.1, 1],
                [4.5, 2],
                [7.0, 3],
                [9.8, 4],
                [12.2, 5],
                [15.4, 6],
                [16.8, 6],
            ],
        },
    ]

    arquivo_teste = os.path.join(os.path.dirname(os.path.abspath(__file__)), "teste_grafico.png")
    ok = gerador.gerar_grafico_linhas(partidas_exemplo, arquivo_teste)
    print("Gráfico gerado com sucesso?", ok)
    print("Arquivo salvo em:", arquivo_teste)