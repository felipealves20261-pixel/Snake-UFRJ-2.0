# interface_pygame.py
# Interface gráfica em Pygame com estética pixel art 2D florestal:
# - Front-end / Menus inspirados em floresta com neblina menta e troncos avermelhados
# - Gameplay em selva noturna escura com vaga-lumes sutis e alto contraste
# - Fonte pixel art sem suavização, painéis de madeira/pedra e botões clicáveis + teclado
# - Compatível com fallback automático caso algum PNG falte em assets/

from datetime import datetime
import math
import os
import random
import shutil
import pygame

from fonte_pixel import FontePixel
from motor import (
    VAZIO,
    CORPO,
    COMIDA,
    CABECA,
    CIMA,
    BAIXO,
    ESQUERDA,
    DIREITA,
)


class BotaoPixel:
    """Botão estilizado em pixel art (madeira/folhagem) com suporte a hover e clique."""

    def __init__(self, x, y, largura, altura, texto, acao, destaque=False):
        self.rect = pygame.Rect(x, y, largura, altura)
        self.texto = texto
        self.acao = acao
        self.destaque = destaque

    def contem_ponto(self, posicao_mouse):
        """Retorna True se o cursor do mouse estiver sobre o botão."""
        return self.rect.collidepoint(posicao_mouse)

    def desenhar(self, tela, fonte_pixel, posicao_mouse):
        """Desenha o botão com sombra pixelada, borda em camadas e destaque ao passar o mouse."""
        hover = self.contem_ponto(posicao_mouse)
        r = self.rect

        # Paleta do botão (madeira escura / verde floresta / destaque âmbar no hover)
        if hover:
            cor_fundo = (76, 48, 36) if not self.destaque else (36, 94, 72)
            cor_borda = (245, 158, 11)
            cor_brilho = (253, 224, 71)
            cor_texto = (255, 250, 232)
        elif self.destaque:
            cor_fundo = (24, 72, 56)
            cor_borda = (78, 168, 132)
            cor_brilho = (138, 224, 188)
            cor_texto = (238, 252, 245)
        else:
            cor_fundo = (54, 34, 28)
            cor_borda = (138, 76, 56)
            cor_brilho = (178, 108, 78)
            cor_texto = (244, 235, 220)

        # Sombra projetada discreta
        pygame.draw.rect(tela, (10, 14, 16), (r.x + 4, r.y + 4, r.w, r.h))
        # Contorno externo escuro
        pygame.draw.rect(tela, (20, 16, 18), (r.x - 2, r.y - 2, r.w + 4, r.h + 4))
        # Fundo principal
        pygame.draw.rect(tela, cor_fundo, r)
        # Borda pixelada
        pygame.draw.rect(tela, cor_borda, r, 2)
        # Friso de luz superior (efeito madeira/pedra 16-bit)
        pygame.draw.rect(tela, cor_brilho, (r.x + 2, r.y + 2, r.w - 4, 2))
        # Pequenos rebites pixelados nos cantos
        for rx, ry in (
            (r.x + 4, r.y + 4),
            (r.right - 6, r.y + 4),
            (r.x + 4, r.bottom - 6),
            (r.right - 6, r.bottom - 6),
        ):
            pygame.draw.rect(tela, cor_borda, (rx, ry, 2, 2))

        # Texto centralizado em pixel art
        surf_texto = fonte_pixel.renderizar(self.texto, cor_texto, escala=2, sombra=True)
        pos_texto = surf_texto.get_rect(center=r.center)
        tela.blit(surf_texto, pos_texto)


class InterfacePygame:
    """Gerencia a janela, o loop principal, os sprites florestais e as telas do jogo."""

    def __init__(self, motor, historico, gerador_grafico, pasta_assets):
        self.motor = motor
        self.historico = historico
        self.gerador_grafico = gerador_grafico
        self.pasta_assets = pasta_assets

        # Dimensões da grade e da janela (20x15 células de 32px + 40px de HUD)
        self.tamanho_celula = 32
        self.altura_placar = 40
        self.largura_area_jogo = self.motor.colunas * self.tamanho_celula
        self.altura_area_jogo = self.motor.linhas * self.tamanho_celula
        self.largura_janela = self.largura_area_jogo
        self.altura_janela = self.altura_area_jogo + self.altura_placar

        # Controle de velocidade: tela a 60 FPS, cobra anda a cada 130 ms
        self.fps = 60
        self.intervalo_movimento_ms = 130
        self.ultimo_passo_ms = 0

        # Paleta florestal para HUD, painéis e fallbacks
        self.cor_hud_madeira = (36, 24, 22)
        self.cor_hud_borda = (116, 66, 48)
        self.cor_hud_musgo = (42, 98, 76)
        self.cor_fundo_claro = (12, 30, 38)
        self.cor_fundo_escuro = (9, 22, 30)
        self.cor_menu_fallback = (22, 54, 48)
        self.cor_cabeca = (52, 211, 153)
        self.cor_corpo = (16, 185, 129)
        self.cor_cauda = (5, 150, 105)
        self.cor_comida = (239, 68, 68)
        self.cor_folha = (163, 230, 53)
        self.cor_texto_claro = (242, 248, 240)
        self.cor_menta = (167, 243, 208)
        self.cor_ambar = (251, 191, 36)
        self.cor_laranja = (249, 115, 22)
        self.cor_aviso = (182, 212, 202)
        self.cor_vermelho = (248, 113, 113)

        # Estado das telas: "menu", "jogo", "game_over", "grafico"
        self.estado_tela = "menu"
        self.tela_anterior = "menu"
        self.rodando = True

        # Dados exibidos nas telas
        self.recorde = self.historico.obter_recorde()
        self.ultima_partida = None
        self.sprites = {}
        self.icone_maca_hud = None
        self.imagem_grafico = None
        self.caminho_grafico_atual = os.path.join(
            self.historico.obter_pasta_dados(), "grafico_atual.png"
        )
        self.mensagem_salvamento = ""

        # Inicializa o Pygame e a janela
        pygame.init()
        self.tela = pygame.display.set_mode((self.largura_janela, self.altura_janela))
        pygame.display.set_caption("UFRJ Snake: Forest Edition")
        self.relogio = pygame.time.Clock()

        # Fonte pixel art (bitmap embutida ou assets/pixel_font.ttf)
        self.fonte = FontePixel(pasta_assets=self.pasta_assets)

        # Partículas sutis de vaga-lumes para dar vida à floresta
        self.vagalumes = self._criar_vagalumes(12)

        # Botões estilizados por tela
        self.botoes_menu = self._criar_botoes_menu()
        self.botoes_game_over = self._criar_botoes_game_over()
        self.botoes_grafico = self._criar_botoes_grafico()

        self.carregar_assets()

    def _criar_vagalumes(self, quantidade):
        """Cria pequenos vaga-lumes que flutuam suavemente sem atrapalhar a visão."""
        rng = random.Random(77)
        lista = []
        for _ in range(quantidade):
            lista.append({
                "x": rng.uniform(24, self.largura_area_jogo - 24),
                "y": rng.uniform(self.altura_placar + 20, self.altura_janela - 20),
                "fase": rng.uniform(0.0, 6.28),
                "vel": rng.uniform(0.6, 1.3),
            })
        return lista

    def _criar_botoes_menu(self):
        larg = 270
        alt = 44
        x = (self.largura_janela - larg) // 2
        return [
            BotaoPixel(x, 266, larg, alt, "[ENTER] JOGAR", "jogar", destaque=True),
            BotaoPixel(x, 324, larg, alt, "[G] GRAFICO", "grafico", destaque=False),
            BotaoPixel(x, 382, larg, alt, "[ESC] SAIR", "sair", destaque=False),
        ]

    def _criar_botoes_game_over(self):
        larg = 290
        alt = 42
        x = (self.largura_janela - larg) // 2
        return [
            BotaoPixel(x, 286, larg, alt, "[G] VER GRAFICO", "grafico", destaque=True),
            BotaoPixel(x, 340, larg, alt, "[R] JOGAR DE NOVO", "jogar", destaque=False),
            BotaoPixel(x, 394, larg, alt, "[M] MENU INICIAL", "menu", destaque=False),
        ]

    def _criar_botoes_grafico(self):
        y = 468
        alt = 36
        return [
            BotaoPixel(24, y, 210, alt, "[S] SALVAR PNG", "salvar", destaque=False),
            BotaoPixel(248, y, 180, alt, "[R] JOGAR", "jogar", destaque=True),
            BotaoPixel(442, y, 174, alt, "[ESC] VOLTAR", "voltar", destaque=False),
        ]

    def _carregar_imagem(self, nome_arquivo, largura, altura, transparente=True):
        """Carrega um PNG de assets/ em escala nearest-neighbor. Retorna None se faltar."""
        caminho = os.path.join(self.pasta_assets, nome_arquivo)
        if not os.path.exists(caminho):
            return None

        try:
            imagem = pygame.image.load(caminho)
            if transparente:
                imagem = imagem.convert_alpha()
            else:
                imagem = imagem.convert()
            if imagem.get_width() != largura or imagem.get_height() != altura:
                imagem = pygame.transform.scale(imagem, (largura, altura))
            return imagem
        except pygame.error as erro:
            print(f"Aviso: erro ao carregar {nome_arquivo} ({erro}). Usando fallback.")
            return None

    def carregar_assets(self):
        """Carrega todos os PNGs florestais da pasta assets/ (com fallback seguro)."""
        c = self.tamanho_celula
        # Compatibilidade: se fundo_jogo.png não existir, tenta fundo.png antigo
        fundo_jogo = self._carregar_imagem(
            "fundo_jogo.png",
            self.largura_area_jogo,
            self.altura_area_jogo,
            transparente=False,
        )
        if fundo_jogo is None:
            fundo_jogo = self._carregar_imagem(
                "fundo.png",
                self.largura_area_jogo,
                self.altura_area_jogo,
                transparente=False,
            )

        self.sprites = {
            "cabeca": self._carregar_imagem("cabeca.png", c, c, transparente=True),
            "corpo": self._carregar_imagem("corpo.png", c, c, transparente=True),
            "cauda": self._carregar_imagem("cauda.png", c, c, transparente=True),
            "maca": self._carregar_imagem("maca.png", c, c, transparente=True),
            "fundo_jogo": fundo_jogo,
            "fundo_menu": self._carregar_imagem(
                "fundo_menu.png",
                self.largura_janela,
                self.altura_janela,
                transparente=False,
            ),
        }

        if self.sprites["maca"] is not None:
            self.icone_maca_hud = pygame.transform.scale(self.sprites["maca"], (22, 22))
        else:
            self.icone_maca_hud = None

    def _iniciar_nova_partida(self):
        """Reseta o motor e inicia a rodada."""
        self.motor.reiniciar()
        self.ultimo_passo_ms = pygame.time.get_ticks()
        self.mensagem_salvamento = ""
        self.estado_tela = "jogo"

    def _processar_fim_de_partida(self):
        """Salva a partida no histórico JSON e muda para a tela de Game Over."""
        resumo = self.motor.obter_resumo_partida()
        self.ultima_partida = self.historico.salvar_partida(
            macas=resumo["pontuacao"],
            duracao_segundos=resumo["duracao_segundos"],
            linha_do_tempo=resumo["linha_do_tempo"],
        )
        self.recorde = self.historico.obter_recorde()
        self.mensagem_salvamento = ""
        self.estado_tela = "game_over"

    def _abrir_tela_grafico(self, origem):
        """Gera o gráfico de linhas em Matplotlib e carrega a imagem no Pygame."""
        self.tela_anterior = origem
        self.mensagem_salvamento = ""

        ultimas_partidas = self.historico.obter_ultimas(limite=6)
        gerou = self.gerador_grafico.gerar_grafico_linhas(
            ultimas_partidas,
            self.caminho_grafico_atual,
            largura_px=584,
            altura_px=364,
        )

        self.imagem_grafico = None
        if gerou and os.path.exists(self.caminho_grafico_atual):
            try:
                self.imagem_grafico = pygame.image.load(
                    self.caminho_grafico_atual
                ).convert()
            except pygame.error as erro:
                print("Aviso: não foi possível abrir o PNG do gráfico:", erro)

        self.estado_tela = "grafico"

    def _salvar_copia_grafico(self):
        """Exporta uma cópia permanente do gráfico atual com data e hora."""
        if not os.path.exists(self.caminho_grafico_atual):
            self.mensagem_salvamento = "NENHUM GRAFICO PARA SALVAR"
            return

        carimbo = datetime.now().strftime("%Y%m%d_%H%M%S")
        nome_copia = f"grafico_snake_{carimbo}.png"
        caminho_destino = os.path.join(self.historico.obter_pasta_dados(), nome_copia)

        try:
            shutil.copyfile(self.caminho_grafico_atual, caminho_destino)
            self.mensagem_salvamento = f"SALVO: {nome_copia}"
        except OSError:
            self.mensagem_salvamento = "ERRO AO SALVAR GRAFICO"

    def _executar_acao_botao(self, acao):
        """Executa a ação associada a um botão clicado."""
        if acao == "jogar":
            self._iniciar_nova_partida()
        elif acao == "grafico":
            self._abrir_tela_grafico(self.estado_tela)
        elif acao == "sair":
            self.rodando = False
        elif acao == "menu":
            self.estado_tela = "menu"
        elif acao == "salvar":
            self._salvar_copia_grafico()
        elif acao == "voltar":
            self.estado_tela = self.tela_anterior

    def _tratar_clique(self, posicao_mouse):
        """Verifica se o jogador clicou em algum botão da tela ativa."""
        if self.estado_tela == "menu":
            botoes = self.botoes_menu
        elif self.estado_tela == "game_over":
            botoes = self.botoes_game_over
        elif self.estado_tela == "grafico":
            botoes = self.botoes_grafico
        else:
            return

        for botao in botoes:
            if botao.contem_ponto(posicao_mouse):
                self._executar_acao_botao(botao.acao)
                return

    def _processar_eventos(self):
        """Processa fechamento da janela, teclado e cliques nos botões."""
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.rodando = False
                return

            if evento.type == pygame.KEYDOWN:
                self._tratar_tecla(evento.key)
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                self._tratar_clique(evento.pos)

    def _tratar_tecla(self, tecla):
        """Encaminha as teclas pressionadas conforme a tela ativa."""
        if self.estado_tela == "menu":
            if tecla in (pygame.K_RETURN, pygame.K_SPACE):
                self._iniciar_nova_partida()
            elif tecla == pygame.K_g:
                self._abrir_tela_grafico("menu")
            elif tecla == pygame.K_ESCAPE:
                self.rodando = False

        elif self.estado_tela == "jogo":
            if tecla in (pygame.K_UP, pygame.K_w):
                self.motor.mudar_direcao(CIMA)
            elif tecla in (pygame.K_DOWN, pygame.K_s):
                self.motor.mudar_direcao(BAIXO)
            elif tecla in (pygame.K_LEFT, pygame.K_a):
                self.motor.mudar_direcao(ESQUERDA)
            elif tecla in (pygame.K_RIGHT, pygame.K_d):
                self.motor.mudar_direcao(DIREITA)
            elif tecla == pygame.K_ESCAPE:
                self.estado_tela = "menu"

        elif self.estado_tela == "game_over":
            if tecla in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_r):
                self._iniciar_nova_partida()
            elif tecla == pygame.K_g:
                self._abrir_tela_grafico("game_over")
            elif tecla in (pygame.K_m, pygame.K_ESCAPE):
                self.estado_tela = "menu"

        elif self.estado_tela == "grafico":
            if tecla == pygame.K_s:
                self._salvar_copia_grafico()
            elif tecla in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_r):
                self._iniciar_nova_partida()
            elif tecla in (pygame.K_ESCAPE, pygame.K_v, pygame.K_BACKSPACE):
                self.estado_tela = self.tela_anterior

    def _atualizar_jogo(self):
        """Avança um tick do motor quando o intervalo de tempo for atingido."""
        agora_ms = pygame.time.get_ticks()
        if agora_ms - self.ultimo_passo_ms >= self.intervalo_movimento_ms:
            self.ultimo_passo_ms = agora_ms
            continua = self.motor.atualizar()
            if not continua:
                self._processar_fim_de_partida()

    # --- ELEMENTOS VISUAIS REUTILIZÁVEIS (PAINÉIS, TEXTOS E VAGA-LUMES) ---

    def _desenhar_texto_centralizado(self, texto, cor, y, escala=2, sombra=True):
        """Renderiza e centraliza um texto em pixel art na altura y."""
        surf = self.fonte.renderizar(texto, cor, escala=escala, sombra=sombra)
        rect = surf.get_rect(center=(self.largura_janela // 2, y))
        self.tela.blit(surf, rect)

    def _desenhar_painel_madeira(self, x, y, largura, altura, alpha=225):
        """Desenha uma caixa estilizada em pixel art lembrando madeira/pedra florestal."""
        # Sombra externa
        sombra = pygame.Surface((largura, altura), pygame.SRCALPHA)
        sombra.fill((8, 12, 14, 150))
        self.tela.blit(sombra, (x + 6, y + 6))

        # Corpo semitransparente do painel
        painel = pygame.Surface((largura, altura), pygame.SRCALPHA)
        painel.fill((22, 34, 34, alpha))
        self.tela.blit(painel, (x, y))

        # Moldura em camadas (escuro -> madeira -> brilho interno -> musgo nos cantos)
        pygame.draw.rect(self.tela, (14, 18, 20), (x - 2, y - 2, largura + 4, altura + 4), 2)
        pygame.draw.rect(self.tela, (124, 68, 48), (x, y, largura, altura), 4)
        pygame.draw.rect(self.tela, (166, 98, 68), (x + 4, y + 4, largura - 8, 2))
        pygame.draw.rect(self.tela, (46, 108, 82), (x + 4, y + altura - 6, largura - 8, 2))

        # Detalhes de cantos pixelados em âmbar
        for cx, cy in (
            (x + 4, y + 4),
            (x + largura - 8, y + 4),
            (x + 4, y + altura - 8),
            (x + largura - 8, y + altura - 8),
        ):
            pygame.draw.rect(self.tela, (235, 162, 54), (cx, cy, 4, 4))

    def _desenhar_fundo_menu(self, escurecer_alpha=55):
        """Desenha a floresta do front-end (ou fallback verde) com leve contraste."""
        if self.sprites["fundo_menu"] is not None:
            self.tela.blit(self.sprites["fundo_menu"], (0, 0))
        else:
            self.tela.fill(self.cor_menu_fallback)

        if escurecer_alpha > 0:
            veu = pygame.Surface((self.largura_janela, self.altura_janela), pygame.SRCALPHA)
            veu.fill((8, 18, 20, escurecer_alpha))
            self.tela.blit(veu, (0, 0))

    def _desenhar_vagalumes_sutis(self):
        """Desenha vaga-lumes discretos piscando lentamente no cenário da selva."""
        t = pygame.time.get_ticks() / 1000.0
        camada = pygame.Surface((self.largura_janela, self.altura_janela), pygame.SRCALPHA)

        for v in self.vagalumes:
            brilho = (math.sin(t * v["vel"] + v["fase"]) + 1.0) * 0.5
            alpha_centro = int(55 + brilho * 125)
            alpha_halo = int(15 + brilho * 35)
            px = int(v["x"] + math.sin(t * 0.5 + v["fase"]) * 6)
            py = int(v["y"] + math.cos(t * 0.4 + v["fase"]) * 4)

            pygame.draw.rect(camada, (160, 232, 88, alpha_halo), (px - 2, py - 2, 6, 6))
            pygame.draw.rect(camada, (226, 252, 134, alpha_centro), (px, py, 2, 2))

        self.tela.blit(camada, (0, 0))

    # --- TELAS PRINCIPAIS ---

    def _desenhar_menu(self):
        """Tela inicial com floresta pixel art, placa de título e botões estilizados."""
        self._desenhar_fundo_menu(escurecer_alpha=50)

        # Painel central em estilo madeira/pedra
        self._desenhar_painel_madeira(105, 58, 430, 404, alpha=210)

        # Título com destaque florestal
        self._desenhar_texto_centralizado("SNAKE UFRJ", self.cor_menta, 114, escala=5)
        self._desenhar_texto_centralizado(
            "COMPUTAÇÃO 2 - FLORESTA PIXEL", self.cor_aviso, 160, escala=2
        )

        # Faixa de recorde em âmbar
        pygame.draw.rect(self.tela, (38, 26, 24), (165, 192, 310, 42))
        pygame.draw.rect(self.tela, (150, 92, 54), (165, 192, 310, 42), 2)
        self._desenhar_texto_centralizado(
            f"RECORDE: {self.recorde} MAÇÃS", self.cor_ambar, 213, escala=2
        )

        # Botões interativos
        pos_mouse = pygame.mouse.get_pos()
        for botao in self.botoes_menu:
            botao.desenhar(self.tela, self.fonte, pos_mouse)

        # Rodapé com controles
        self._desenhar_texto_centralizado(
            "CONTROLES: SETAS OU W A S D", self.cor_texto_claro, 492, escala=2
        )

    def _desenhar_placar(self):
        """Desenha o HUD superior em estilo madeira pixelada com ícone de maçã."""
        barra = pygame.Rect(0, 0, self.largura_janela, self.altura_placar)
        pygame.draw.rect(self.tela, self.cor_hud_madeira, barra)
        # Borda inferior em madeira e musgo
        pygame.draw.rect(self.tela, self.cor_hud_borda, (0, self.altura_placar - 4, self.largura_janela, 2))
        pygame.draw.rect(self.tela, self.cor_hud_musgo, (0, self.altura_placar - 2, self.largura_janela, 2))

        # Ícone da maçã + pontuação
        if self.icone_maca_hud is not None:
            self.tela.blit(self.icone_maca_hud, (14, 8))
        else:
            pygame.draw.circle(self.tela, self.cor_comida, (25, 19), 8)

        surf_macas = self.fonte.renderizar(
            f"{self.motor.pontuacao}", self.cor_texto_claro, escala=2
        )
        self.tela.blit(surf_macas, (44, 13))

        # Recorde no centro
        surf_rec = self.fonte.renderizar(
            f"RECORDE: {self.recorde}", self.cor_ambar, escala=2
        )
        self.tela.blit(
            surf_rec,
            (self.largura_janela // 2 - surf_rec.get_width() // 2, 13),
        )

        # Cronômetro à direita
        tempo = self.motor.obter_tempo_decorrido()
        surf_tempo = self.fonte.renderizar(
            f"TEMPO: {tempo:.1f}S", self.cor_menta, escala=2
        )
        self.tela.blit(
            surf_tempo,
            (self.largura_janela - surf_tempo.get_width() - 16, 13),
        )

    def _desenhar_fundo_grade(self):
        """Desenha a selva escura do gameplay (ou tabuleiro escuro de fallback)."""
        if self.sprites["fundo_jogo"] is not None:
            self.tela.blit(self.sprites["fundo_jogo"], (0, self.altura_placar))
            return

        c = self.tamanho_celula
        for linha in range(self.motor.linhas):
            for coluna in range(self.motor.colunas):
                cor = (
                    self.cor_fundo_claro
                    if (linha + coluna) % 2 == 0
                    else self.cor_fundo_escuro
                )
                rect = pygame.Rect(coluna * c, self.altura_placar + linha * c, c, c)
                pygame.draw.rect(self.tela, cor, rect)

    def _obter_angulo_por_vetor(self, vetor):
        """Converte um vetor (dLinha, dColuna) para ângulo de rotação no Pygame."""
        angulos = {
            DIREITA: 0,
            CIMA: 90,
            ESQUERDA: 180,
            BAIXO: -90,
        }
        return angulos.get(vetor, 0)

    def _desenhar_cabeca(self, x, y):
        """Desenha cabeca.png rotacionada na direção atual ou fallback com olhos."""
        c = self.tamanho_celula
        sprite_cabeca = self.sprites["cabeca"]

        if sprite_cabeca is not None:
            angulo = self._obter_angulo_por_vetor(self.motor.direcao)
            cabeca_rotacionada = pygame.transform.rotate(sprite_cabeca, angulo)
            self.tela.blit(cabeca_rotacionada, (x, y))
            return

        # Fallback colorido nítido
        rect = pygame.Rect(x + 2, y + 2, c - 4, c - 4)
        pygame.draw.rect(self.tela, self.cor_cabeca, rect)
        pygame.draw.rect(self.tela, (5, 36, 28), rect, 2)

        if self.motor.direcao == DIREITA:
            olhos = [(x + 21, y + 9), (x + 21, y + 21)]
        elif self.motor.direcao == ESQUERDA:
            olhos = [(x + 9, y + 9), (x + 9, y + 21)]
        elif self.motor.direcao == CIMA:
            olhos = [(x + 9, y + 9), (x + 21, y + 9)]
        else:
            olhos = [(x + 9, y + 21), (x + 21, y + 21)]

        for ox, oy in olhos:
            pygame.draw.rect(self.tela, self.cor_ambar, (ox - 2, oy - 2, 4, 4))

    def _desenhar_corpo(self, x, y):
        """Desenha corpo.png ou bloco verde pixelado como fallback."""
        c = self.tamanho_celula
        if self.sprites["corpo"] is not None:
            self.tela.blit(self.sprites["corpo"], (x, y))
            return

        rect = pygame.Rect(x + 3, y + 3, c - 6, c - 6)
        pygame.draw.rect(self.tela, self.cor_corpo, rect)
        pygame.draw.rect(self.tela, (5, 36, 28), rect, 2)

    def _desenhar_cauda(self, x, y):
        """Desenha cauda.png orientada conectando-se ao penúltimo segmento da cobra."""
        c = self.tamanho_celula
        sprite_cauda = self.sprites["cauda"]

        if sprite_cauda is not None and len(self.motor.cobra) >= 2:
            cauda = self.motor.cobra[-1]
            anterior = self.motor.cobra[-2]
            vetor_para_corpo = (anterior[0] - cauda[0], anterior[1] - cauda[1])
            angulo = self._obter_angulo_por_vetor(vetor_para_corpo)
            cauda_rotacionada = pygame.transform.rotate(sprite_cauda, angulo)
            self.tela.blit(cauda_rotacionada, (x, y))
            return

        # Se cauda.png faltar, usa o corpo ou um bloco menor como fallback
        if self.sprites["corpo"] is not None:
            self.tela.blit(self.sprites["corpo"], (x, y))
            return

        rect = pygame.Rect(x + 6, y + 6, c - 12, c - 12)
        pygame.draw.rect(self.tela, self.cor_cauda, rect)

    def _desenhar_comida(self, x, y):
        """Desenha maca.png (com brilho sutil) ou fallback vermelho."""
        c = self.tamanho_celula
        if self.sprites["maca"] is not None:
            self.tela.blit(self.sprites["maca"], (x, y))
            return

        centro = (x + c // 2, y + c // 2 + 1)
        pygame.draw.circle(self.tela, self.cor_comida, centro, c // 2 - 4)
        pygame.draw.rect(self.tela, self.cor_folha, (x + c // 2 - 1, y + 3, 6, 4))

    def _desenhar_jogo(self):
        """Percorre a matriz 2D do motor e desenha cenário, vaga-lumes, cobra e maçã."""
        self._desenhar_placar()
        self._desenhar_fundo_grade()
        self._desenhar_vagalumes_sutis()

        grade = self.motor.obter_grade()
        c = self.tamanho_celula
        celula_cauda = self.motor.cobra[-1] if len(self.motor.cobra) >= 2 else None

        for linha in range(self.motor.linhas):
            for coluna in range(self.motor.colunas):
                codigo = grade[linha][coluna]
                if codigo == VAZIO:
                    continue

                x = coluna * c
                y = self.altura_placar + linha * c

                if codigo == CABECA:
                    self._desenhar_cabeca(x, y)
                elif codigo == CORPO:
                    if (linha, coluna) == celula_cauda:
                        self._desenhar_cauda(x, y)
                    else:
                        self._desenhar_corpo(x, y)
                elif codigo == COMIDA:
                    self._desenhar_comida(x, y)

    def _desenhar_game_over(self):
        """Exibe o último quadro da selva escurecido com painel florestal de resumo."""
        # Mantém o cenário da partida ao fundo, escurecido para leitura limpa
        self._desenhar_placar()
        self._desenhar_fundo_grade()
        veu = pygame.Surface((self.largura_janela, self.altura_janela), pygame.SRCALPHA)
        veu.fill((6, 12, 16, 165))
        self.tela.blit(veu, (0, 0))

        self._desenhar_painel_madeira(90, 74, 460, 386, alpha=238)

        titulo = "VOCÊ VENCEU!" if self.motor.venceu else "FIM DE JOGO"
        cor_titulo = self.cor_menta if self.motor.venceu else self.cor_vermelho
        self._desenhar_texto_centralizado(titulo, cor_titulo, 124, escala=4)

        macas = self.motor.pontuacao
        duracao = self.motor.duracao_segundos
        self._desenhar_texto_centralizado(
            f"MAÇÃS: {macas}   |   TEMPO: {duracao:.1f}S",
            self.cor_texto_claro,
            184,
            escala=2,
        )
        self._desenhar_texto_centralizado(
            f"RECORDE HISTÓRICO: {self.recorde} MAÇÃS",
            self.cor_ambar,
            224,
            escala=2,
        )

        # Linha divisória em madeira
        pygame.draw.rect(self.tela, (124, 68, 48), (130, 256, 380, 2))

        pos_mouse = pygame.mouse.get_pos()
        for botao in self.botoes_game_over:
            botao.desenhar(self.tela, self.fonte, pos_mouse)

    def _desenhar_grafico(self):
        """Exibe o gráfico de linhas do Matplotlib emoldurado no tema florestal."""
        self._desenhar_fundo_menu(escurecer_alpha=150)

        self._desenhar_texto_centralizado(
            "EVOLUÇÃO DAS PARTIDAS", self.cor_menta, 26, escala=3
        )

        # Moldura pixelada para o gráfico Matplotlib
        moldura_x = 22
        moldura_y = 52
        moldura_w = 596
        moldura_h = 376
        self._desenhar_painel_madeira(moldura_x, moldura_y, moldura_w, moldura_h, alpha=245)

        if self.imagem_grafico is not None:
            pos_x = moldura_x + (moldura_w - self.imagem_grafico.get_width()) // 2
            pos_y = moldura_y + (moldura_h - self.imagem_grafico.get_height()) // 2
            self.tela.blit(self.imagem_grafico, (pos_x, pos_y))
        else:
            self._desenhar_texto_centralizado(
                "ERRO AO CARREGAR GRAFICO", self.cor_vermelho, 236, escala=2
            )

        if self.mensagem_salvamento:
            self._desenhar_texto_centralizado(
                self.mensagem_salvamento, self.cor_ambar, 446, escala=2
            )

        pos_mouse = pygame.mouse.get_pos()
        for botao in self.botoes_grafico:
            botao.desenhar(self.tela, self.fonte, pos_mouse)

    def executar(self):
        """Loop principal do jogo."""
        while self.rodando:
            self._processar_eventos()

            if self.estado_tela == "jogo":
                self._atualizar_jogo()
                self._desenhar_jogo()
            elif self.estado_tela == "menu":
                self._desenhar_menu()
            elif self.estado_tela == "game_over":
                self._desenhar_game_over()
            elif self.estado_tela == "grafico":
                self._desenhar_grafico()

            pygame.display.flip()
            self.relogio.tick(self.fps)

        pygame.quit()