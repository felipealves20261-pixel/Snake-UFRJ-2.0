# motor.py
# Lógica pura do jogo da cobrinha (sem interface gráfica).
# Controla a matriz 2D, fila da cobra, colisões, pontuação e linha do tempo.

from collections import deque
import random
import time

# Códigos usados na matriz 2D
VAZIO = 0
CORPO = 1
COMIDA = 2
CABECA = 3

# Vetores de direção: (dLinha, dColuna)
CIMA = (-1, 0)
BAIXO = (1, 0)
ESQUERDA = (0, -1)
DIREITA = (0, 1)

DIRECOES_VALIDAS = (CIMA, BAIXO, ESQUERDA, DIREITA)


class JogoSnake:
    """Controla o estado e as regras do jogo usando uma matriz 2D."""

    def __init__(self, linhas=15, colunas=20):
        self.linhas = linhas
        self.colunas = colunas
        self.reiniciar()

    def reiniciar(self):
        """Reinicia a matriz, a cobra, a pontuação e o cronômetro."""
        # Cria matriz 2D preenchida com 0 (VAZIO)
        self.grade = []
        for _ in range(self.linhas):
            self.grade.append([VAZIO] * self.colunas)

        # Posiciona a cobra com 3 segmentos no centro, indo para a direita
        linha_meio = self.linhas // 2
        coluna_meio = self.colunas // 2

        self.cobra = deque([
            (linha_meio, coluna_meio),      # Cabeça
            (linha_meio, coluna_meio - 1),  # Corpo
            (linha_meio, coluna_meio - 2),  # Cauda
        ])

        # Marca a cobra na matriz
        cabeca = self.cobra[0]
        self.grade[cabeca[0]][cabeca[1]] = CABECA
        for segmento in list(self.cobra)[1:]:
            self.grade[segmento[0]][segmento[1]] = CORPO

        # Estado de movimento e pontuação
        self.direcao = DIREITA
        self.proxima_direcao = DIREITA
        self.pontuacao = 0
        self.game_over = False
        self.venceu = False

        # Controle de tempo para o gráfico de linhas (maçãs acumuladas x tempo)
        self.tempo_inicio = time.time()
        self.duracao_segundos = 0.0
        self.linha_do_tempo = [[0.0, 0]]  # [tempo_segundos, macas_acumuladas]

        # Gera a primeira maçã
        self.comida = None
        self.gerar_comida()

    def obter_tempo_decorrido(self):
        """Retorna quantos segundos se passaram desde o início da partida."""
        return round(time.time() - self.tempo_inicio, 2)

    def mudar_direcao(self, nova_direcao):
        """Agenda a próxima direção, bloqueando meia-volta instantânea."""
        if nova_direcao not in DIRECOES_VALIDAS:
            return

        # Soma vetorial com a direção atual: se der (0, 0), é meia-volta
        soma_linha = self.direcao[0] + nova_direcao[0]
        soma_coluna = self.direcao[1] + nova_direcao[1]
        if soma_linha == 0 and soma_coluna == 0:
            return

        self.proxima_direcao = nova_direcao

    def gerar_comida(self):
        """Sorteia uma célula vazia na matriz para posicionar uma nova maçã."""
        celulas_vazias = []
        for linha in range(self.linhas):
            for coluna in range(self.colunas):
                if self.grade[linha][coluna] == VAZIO:
                    celulas_vazias.append((linha, coluna))

        # Caso o jogador preencha toda a grade, ele vence a partida
        if len(celulas_vazias) == 0:
            self.comida = None
            self.venceu = True
            self._encerrar_partida()
            return

        linha_sorteada, coluna_sorteada = random.choice(celulas_vazias)
        self.comida = (linha_sorteada, coluna_sorteada)
        self.grade[linha_sorteada][coluna_sorteada] = COMIDA

    def _encerrar_partida(self):
        """Finaliza a partida e registra o instante final na linha do tempo."""
        self.game_over = True
        self.duracao_segundos = self.obter_tempo_decorrido()

        # Garante um ponto final no gráfico com a duração total da rodada
        ultimo_tempo = self.linha_do_tempo[-1][0]
        if self.duracao_segundos > ultimo_tempo:
            self.linha_do_tempo.append([self.duracao_segundos, self.pontuacao])

    def atualizar(self):
        """Executa 1 passo (tick) da cobra. Retorna True se o jogo continua."""
        if self.game_over:
            return False

        # Aplica a direção escolhida antes deste tick
        self.direcao = self.proxima_direcao

        cabeca_atual = self.cobra[0]
        nova_linha = cabeca_atual[0] + self.direcao[0]
        nova_coluna = cabeca_atual[1] + self.direcao[1]
        nova_cabeca = (nova_linha, nova_coluna)

        # 1. Verifica colisão com as bordas da matriz
        if (
            nova_linha < 0
            or nova_linha >= self.linhas
            or nova_coluna < 0
            or nova_coluna >= self.colunas
        ):
            self._encerrar_partida()
            return False

        comeu = (nova_cabeca == self.comida)

        # 2. Verifica colisão com o próprio corpo
        # Se não comeu, a cauda vai sair da célula neste tick, então pisar nela é válido
        cauda_atual = self.cobra[-1]
        bateu_no_corpo = (nova_cabeca in self.cobra) and (
            comeu or nova_cabeca != cauda_atual
        )
        if bateu_no_corpo:
            self._encerrar_partida()
            return False

        # 3. Atualiza a matriz e a fila (deque) da cobra
        self.grade[cabeca_atual[0]][cabeca_atual[1]] = CORPO

        if not comeu:
            cauda_antiga = self.cobra.pop()
            self.grade[cauda_antiga[0]][cauda_antiga[1]] = VAZIO

        self.cobra.appendleft(nova_cabeca)
        self.grade[nova_linha][nova_coluna] = CABECA

        # 4. Se comeu a maçã, pontua, registra o tempo e gera nova maçã
        if comeu:
            self.pontuacao += 1
            tempo_atual = self.obter_tempo_decorrido()
            self.linha_do_tempo.append([tempo_atual, self.pontuacao])
            self.gerar_comida()

        return not self.game_over

    def obter_grade(self):
        """Retorna a matriz 2D atual do jogo."""
        return self.grade

    def obter_resumo_partida(self):
        """Retorna os dados da partida prontos para salvar no histórico."""
        return {
            "pontuacao": self.pontuacao,
            "duracao_segundos": self.duracao_segundos,
            "linha_do_tempo": self.linha_do_tempo,
            "venceu": self.venceu,
        }


# --- TESTE RÁPIDO NO TERMINAL (só executa ao rodar este arquivo diretamente) ---
if __name__ == "__main__":
    print("=== Testando motor.py ===")
    jogo = JogoSnake(linhas=6, colunas=8)

    # 1. Testa bloqueio de meia-volta (indo para DIREITA, tenta ir para ESQUERDA)
    jogo.mudar_direcao(ESQUERDA)
    print("Meia-volta bloqueada?", jogo.proxima_direcao == DIREITA)

    # 2. Coloca uma maçã exatamente à frente da cabeça para testar alimentação
    if jogo.comida is not None:
        jogo.grade[jogo.comida[0]][jogo.comida[1]] = VAZIO
    cabeca_l, cabeca_c = jogo.cobra[0]
    jogo.comida = (cabeca_l, cabeca_c + 1)
    jogo.grade[cabeca_l][cabeca_c + 1] = COMIDA

    time.sleep(0.2)
    jogo.atualizar()
    print("Pontuação após comer:", jogo.pontuacao)
    print("Tamanho da cobra após comer:", len(jogo.cobra))

    # 3. Anda até bater na parede direita para testar Game Over
    while not jogo.game_over:
        time.sleep(0.1)
        jogo.atualizar()

    print("Game Over ativado?", jogo.game_over)
    print("Resumo da partida:", jogo.obter_resumo_partida())