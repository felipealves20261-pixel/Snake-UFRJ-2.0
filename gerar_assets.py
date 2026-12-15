# gerar_assets.py
# Gera proceduralmente todos os PNGs em pixel art do tema florestal dentro de assets/:
#   - fundo_menu.png (640x520): floresta com neblina menta, troncos avermelhados e detalhes âmbar
#   - fundo_jogo.png (640x480): selva noturna azul-marinho/verde escuro com cipós, musgo e vaga-lumes
#   - cabeca.png, corpo.png, cauda.png, maca.png (32x32): sprites em alto contraste
# Usa apenas Pygame (zero dependências extras no requirements.txt).

import math
import os
import random
import pygame

# --- PALETAS DE ALTO CONTRASTE PARA COBRA E MAÇÃ ---
PALETA_COBRA = {
    "O": (5, 36, 28, 255),      # Contorno bem escuro (destaca sobre a selva)
    "D": (6, 118, 82, 255),     # Sombra verde esmeralda escuro
    "g": (16, 185, 129, 255),   # Verde principal vibrante
    "L": (110, 231, 183, 255),  # Brilho menta/esmeralda claro
    "S": (5, 150, 105, 255),    # Escamas centrais
    "Y": (253, 224, 71, 255),   # Olho amarelo-âmbar brilhante
    "P": (15, 23, 42, 255),     # Pupila escura
    "R": (248, 113, 113, 255),  # Língua coral/vermelha
}

PALETA_MACA = {
    "T": (146, 64, 14, 255),    # Cabinho marrom-âmbar
    "t": (217, 119, 6, 255),    # Brilho do cabinho
    "F": (101, 163, 13, 255),   # Folha verde-oliva
    "f": (190, 242, 100, 255),  # Brilho verde-lima da folha
    "B": (69, 10, 10, 255),     # Contorno vinho escuro
    "R": (239, 68, 68, 255),    # Vermelho-rubi vivo
    "r": (185, 28, 28, 255),    # Sombra da maçã
    "H": (252, 165, 165, 255),  # Brilho rosado
    "W": (255, 241, 242, 255),  # Reflexo branco nítido
}

# --- SPRITES 16x16 (escalados 2x -> 32x32 px) ---
# Cabeça virada para a DIREITA (rotacionada no código)
MAPA_CABECA = [
    "................",
    "..OOOOOOOOOO....",
    ".OgLLLLggggOO...",
    ".OggLLggggggOO..",
    ".OgggggggYYggO..",
    ".OgggggggYPggO..",
    ".OggSSgggggggOO.",
    ".OggggggggggggOR",
    ".OggggggggggggOR",
    ".OggSSgggggggOO.",
    ".OgggggggYPggO..",
    ".OgggggggYYggO..",
    ".OggDDggggggOO..",
    ".OgDDDDggggOO...",
    "..OOOOOOOOOO....",
    "................",
]

# Corpo simétrico com escamas e brilho
MAPA_CORPO = [
    "................",
    "..OOOOOOOOOOOO..",
    ".OgLLLLLLLLggO..",
    ".OgLgggggggggO..",
    ".OgggggSSggggO..",
    ".OggggSggSgggO..",
    ".OgggSggggSggO..",
    ".OgggSggggSggO..",
    ".OgggSggggSggO..",
    ".OgggSggggSggO..",
    ".OggggSggSgggO..",
    ".OgggggSSggggO..",
    ".OgDggggggggDO..",
    ".OgDDDDDDDDDDO..",
    "..OOOOOOOOOOOO..",
    "................",
]

# Cauda com a base larga à DIREITA (conecta no corpo) e ponta fina à ESQUERDA
MAPA_CAUDA = [
    "................",
    ".........OOOOO..",
    "......OOOgLLLggO",
    "....OOgggLgggggO",
    "...OggggggggSSgO",
    "..OggggggSSggggO",
    ".OgLgggggggggggO",
    "OgLLgggggggggggO",
    "OgDDgggggggggggO",
    ".OgDgggggggggggO",
    "..OggggggDDggggO",
    "...OggggggggDDgO",
    "....OOgggDgggggO",
    "......OOOgDDDggO",
    ".........OOOOO..",
    "................",
]

# Maçã brilhante com contorno forte para alto contraste
MAPA_MACA = [
    "................",
    "........Tt......",
    ".......TTfFF....",
    ".......TFFf.....",
    "...BBBB..BBBB...",
    "..BRRRRBBRRRrB..",
    ".BRHWWWRRRRRrrB.",
    ".BRHWRRRRRRRrrB.",
    ".BRRRRRRRRRRrrB.",
    ".BRRRRRRRRRrrrB.",
    ".BRRRRRRRRrrrrB.",
    "..BRRRRRRrrrrB..",
    "..BRRRRRrrrrrB..",
    "...BRRRBBrrrB...",
    "....BBB..BBB....",
    "................",
]


def criar_sprite_pixel_art(mapa_linhas, paleta, escala=2):
    """Converte um mapa 16x16 em uma superfície transparente 32x32 (nearest-neighbor)."""
    linhas = len(mapa_linhas)
    colunas = len(mapa_linhas[0])
    superficie = pygame.Surface((colunas * escala, linhas * escala), pygame.SRCALPHA)

    for l in range(linhas):
        for c in range(colunas):
            simbolo = mapa_linhas[l][c]
            if simbolo in paleta:
                pixel = pygame.Rect(c * escala, l * escala, escala, escala)
                pygame.draw.rect(superficie, paleta[simbolo], pixel)

    return superficie


def _desenhar_bloco_folhagem(superficie, cx, cy, raio, cor_base, cor_clara, cor_escura, rng):
    """Desenha um aglomerado de folhagem em blocos pixelados."""
    for _ in range(10):
        ox = rng.randint(-raio, raio)
        oy = rng.randint(-raio // 2, raio // 2)
        larg = rng.randint(4, max(5, raio))
        alt = rng.randint(3, max(4, raio // 2 + 2))
        cor = cor_base
        if oy < -raio // 4:
            cor = cor_clara
        elif oy > raio // 4:
            cor = cor_escura
        pygame.draw.rect(superficie, cor, (cx + ox - larg // 2, cy + oy - alt // 2, larg, alt))


def criar_fundo_menu(largura_final=640, altura_final=520):
    """
    Cria o cenário do front-end (referência 1):
    floresta em pixel art com neblina verde-água/menta, troncos marrom-avermelhados,
    camadas de vegetação e pequenos detalhes em laranja/âmbar.
    Desenhado em 320x260 e escalado 2x sem suavização.
    """
    w = largura_final // 2  # 320
    h = altura_final // 2   # 260
    tela = pygame.Surface((w, h))
    rng = random.Random(101)

    # 1. Céu / neblina suave em faixas horizontais (verde-água / menta)
    faixas_ceu = [
        (0, 48, (186, 235, 220)),
        (48, 92, (158, 219, 203)),
        (92, 138, (128, 198, 183)),
        (138, 184, (98, 173, 160)),
        (184, h, (72, 142, 134)),
    ]
    for y_ini, y_fim, cor in faixas_ceu:
        pygame.draw.rect(tela, cor, (0, y_ini, w, y_fim - y_ini))

    # Feixes sutis de luz entrando na neblina
    luz = pygame.Surface((w, h), pygame.SRCALPHA)
    for x_luz in (68, 152, 236):
        pontos = [(x_luz, 0), (x_luz + 26, 0), (x_luz - 28, h), (x_luz - 54, h)]
        pygame.draw.polygon(luz, (224, 252, 240, 28), pontos)
    tela.blit(luz, (0, 0))

    # 2. Camada distante (silhuetas suaves na neblina)
    cor_distante = (103, 174, 160)
    cor_distante_copa = (87, 158, 145)
    for tx in range(10, w, 24):
        larg_t = rng.randint(5, 9)
        pygame.draw.rect(tela, cor_distante, (tx, 22, larg_t, h - 42))
        pygame.draw.rect(tela, cor_distante_copa, (tx - 6, 18, larg_t + 12, 22))
    # Colina/arbustos distantes na base
    for bx in range(0, w, 14):
        alt_b = rng.randint(24, 42)
        pygame.draw.rect(tela, cor_distante_copa, (bx, h - 40 - alt_b, 18, alt_b + 20))

    # 3. Camada intermediária (troncos marrom-arroxeados e folhagem verde-musgo)
    troncos_medios = [34, 88, 142, 206, 268, 304]
    for tx in troncos_medios:
        larg_t = rng.randint(10, 14)
        pygame.draw.rect(tela, (108, 69, 62), (tx, 0, larg_t, h - 24))
        pygame.draw.rect(tela, (132, 86, 74), (tx + 2, 0, 3, h - 24))  # luz na casca
        pygame.draw.rect(tela, (82, 50, 46), (tx + larg_t - 3, 0, 3, h - 24))  # sombra
        # Galhos discretos
        gy = rng.randint(55, 115)
        lado = 1 if tx < w // 2 else -1
        pygame.draw.rect(tela, (94, 58, 52), (tx + (larg_t if lado > 0 else -18), gy, 18, 4))
        _desenhar_bloco_folhagem(
            tela, tx + larg_t // 2, rng.randint(24, 46), 24,
            (47, 112, 92), (67, 138, 112), (32, 84, 70), rng
        )

    # Vegetação intermediária na base
    for bx in range(-6, w + 6, 12):
        alt_b = rng.randint(18, 34)
        pygame.draw.rect(tela, (36, 92, 74), (bx, h - 26 - alt_b, 16, alt_b + 10))
        pygame.draw.rect(tela, (54, 122, 96), (bx + 2, h - 26 - alt_b, 10, 4))

    # 4. Camada próxima (troncos grandes em marrom-avermelhado nas laterais)
    troncos_frente = [
        (4, 24),
        (52, 16),
        (254, 17),
        (292, 26),
    ]
    for tx, larg_t in troncos_frente:
        # Base do tronco com raízes alargadas
        pygame.draw.rect(tela, (106, 52, 42), (tx, 0, larg_t, h - 14))
        pygame.draw.rect(tela, (136, 68, 52), (tx + 3, 0, 4, h - 14))
        pygame.draw.rect(tela, (162, 88, 62), (tx + 4, 0, 2, h - 18))
        pygame.draw.rect(tela, (72, 34, 28), (tx + larg_t - 5, 0, 5, h - 14))
        # Textura pixelada da casca
        for cy in range(10, h - 24, 12):
            cx = tx + rng.randint(2, max(3, larg_t - 6))
            pygame.draw.rect(tela, (64, 29, 25), (cx, cy, 2, 6))
        # Raízes na base
        pygame.draw.rect(tela, (84, 40, 32), (tx - 5, h - 28, larg_t + 10, 14))
        pygame.draw.rect(tela, (62, 28, 24), (tx - 8, h - 20, larg_t + 16, 10))

    # Copa densa emoldurando o topo
    for cx in range(0, w + 16, 22):
        _desenhar_bloco_folhagem(
            tela, cx, rng.randint(6, 20), 22,
            (24, 68, 56), (40, 98, 78), (15, 44, 38), rng
        )

    # 5. Chão florestal em camadas + detalhes em laranja/âmbar (flores, cogumelos, folhas)
    pygame.draw.rect(tela, (28, 72, 56), (0, h - 24, w, 10))
    pygame.draw.rect(tela, (19, 50, 40), (0, h - 16, w, 10))
    pygame.draw.rect(tela, (12, 33, 28), (0, h - 8, w, 8))

    # Graminhas recortadas
    for gx in range(0, w, 4):
        alt_g = rng.randint(2, 6)
        cor_g = (44, 108, 82) if gx % 8 == 0 else (30, 78, 60)
        pygame.draw.rect(tela, cor_g, (gx, h - 24 - alt_g, 2, alt_g))

    # Pequenos cogumelos e flores em laranja/âmbar
    posicoes_ambar = [26, 44, 78, 118, 204, 242, 280]
    for ax in posicoes_ambar:
        ay = h - rng.randint(15, 22)
        # Caule claro
        pygame.draw.rect(tela, (238, 224, 195), (ax + 1, ay + 2, 2, 4))
        # Chapéu laranja/âmbar com pontinho dourado
        pygame.draw.rect(tela, (217, 95, 28), (ax - 1, ay, 6, 3))
        pygame.draw.rect(tela, (245, 158, 11), (ax, ay - 1, 4, 2))
        pygame.draw.rect(tela, (253, 224, 71), (ax + 1, ay, 1, 1))

    # Partículas suaves de luz/pólen em âmbar e menta
    for _ in range(28):
        px = rng.randint(8, w - 8)
        py = rng.randint(28, h - 32)
        cor_p = (251, 191, 36) if rng.random() < 0.45 else (214, 252, 236)
        tam = 2 if rng.random() < 0.35 else 1
        pygame.draw.rect(tela, cor_p, (px, py, tam, tam))

    # Escala inteira 2x sem suavização (nearest-neighbor)
    return pygame.transform.scale(tela, (largura_final, altura_final))


def criar_fundo_jogo(largura_final=640, altura_final=480, celula=32):
    """
    Cria o cenário do gameplay (referência 2 - 'interno.jpg'):
    selva/floresta densa e escura em azul-marinho, verde profundo e preto,
    com silhuetas de árvores, cipós pendurados, musgo no chão e vaga-lumes discretos.
    Aplica escurecimento sutil para manter a cobra e a maçã em máximo destaque.
    """
    w = largura_final // 2  # 320
    h = altura_final // 2   # 240
    tela = pygame.Surface((w, h))
    rng = random.Random(202)

    # 1. Fundo noturno em faixas (azul-marinho -> verde-petróleo profundo)
    faixas_noite = [
        (0, 50, (8, 17, 30)),
        (50, 105, (10, 24, 38)),
        (105, 165, (11, 31, 41)),
        (165, h, (9, 24, 30)),
    ]
    for y_ini, y_fim, cor in faixas_noite:
        pygame.draw.rect(tela, cor, (0, y_ini, w, y_fim - y_ini))

    # 2. Silhuetas distantes de árvores na névoa azulada
    for tx in range(8, w, 22):
        larg_t = rng.randint(5, 10)
        pygame.draw.rect(tela, (13, 34, 46), (tx, 10, larg_t, h - 22))
        pygame.draw.rect(tela, (16, 42, 52), (tx + 1, 12, 2, h - 26))

    # 3. Troncos escuros intermediários e nas laterais
    troncos_selva = [
        (0, 18, (8, 22, 28)),
        (36, 11, (10, 28, 35)),
        (96, 10, (11, 30, 37)),
        (214, 10, (11, 30, 37)),
        (272, 12, (10, 28, 35)),
        (300, 20, (8, 22, 28)),
    ]
    for tx, larg_t, cor_t in troncos_selva:
        pygame.draw.rect(tela, cor_t, (tx, 0, larg_t, h))
        # Detalhe vertical discreto de casca
        pygame.draw.rect(tela, (17, 45, 50), (tx + 2, 0, 2, h))
        pygame.draw.rect(tela, (5, 14, 19), (tx + larg_t - 3, 0, 3, h))

    # 4. Copa densa no topo + cipós pendurados (como na imagem 'interno.jpg')
    for cx in range(0, w + 16, 18):
        alt_copa = rng.randint(14, 28)
        pygame.draw.rect(tela, (7, 20, 24), (cx - 8, 0, 24, alt_copa))
        pygame.draw.rect(tela, (12, 34, 36), (cx - 4, alt_copa - 6, 16, 7))

    posicoes_cipos = [24, 58, 126, 188, 246, 290]
    for cx in posicoes_cipos:
        comprimento = rng.randint(36, 84)
        for dy in range(0, comprimento, 2):
            desvio = int(round(math.sin(dy * 0.12 + cx) * 2.5))
            pygame.draw.rect(tela, (16, 52, 46), (cx + desvio, dy, 2, 2))
            if dy % 12 == 0:
                # Pequena folhinha no cipó
                lado = 2 if (dy // 12) % 2 == 0 else -3
                pygame.draw.rect(tela, (24, 72, 58), (cx + desvio + lado, dy, 3, 2))

    # 5. Musgo e folhagem escura na base
    pygame.draw.rect(tela, (7, 21, 21), (0, h - 14, w, 14))
    for mx in range(0, w, 6):
        alt_m = rng.randint(4, 12)
        pygame.draw.rect(tela, (13, 38, 34), (mx, h - 12 - alt_m, 7, alt_m + 6))
        if rng.random() < 0.55:
            pygame.draw.rect(tela, (24, 66, 52), (mx + 1, h - 12 - alt_m, 4, 2))

    # 6. Pequenos esporos / vaga-lumes fixos bem sutis (amarelo-esverdeado)
    camada_luz = pygame.Surface((w, h), pygame.SRCALPHA)
    for _ in range(22):
        vx = rng.randint(10, w - 10)
        vy = rng.randint(18, h - 18)
        # Halo suave ao redor do vaga-lume
        pygame.draw.rect(camada_luz, (150, 224, 82, 35), (vx - 2, vy - 2, 5, 5))
        pygame.draw.rect(camada_luz, (214, 250, 120, 145), (vx, vy, 1, 1))
    tela.blit(camada_luz, (0, 0))

    # 7. Camada de escurecimento sutil para garantir alto contraste na jogabilidade
    veu_contraste = pygame.Surface((w, h), pygame.SRCALPHA)
    veu_contraste.fill((5, 12, 18, 95))
    tela.blit(veu_contraste, (0, 0))

    # Escala inteira 2x sem suavização -> 640x480 px
    final = pygame.transform.scale(tela, (largura_final, altura_final))

    # 8. Grade discreta alinhada às células 32x32 para ajudar na precisão dos movimentos
    camada_grade = pygame.Surface((largura_final, altura_final), pygame.SRCALPHA)
    cor_linha = (165, 225, 210, 18)
    for x in range(celula, largura_final, celula):
        pygame.draw.line(camada_grade, cor_linha, (x, 0), (x, altura_final), 1)
    for y in range(celula, altura_final, celula):
        pygame.draw.line(camada_grade, cor_linha, (0, y), (largura_final, y), 1)
    final.blit(camada_grade, (0, 0))

    return final


def main():
    pygame.init()

    pasta_assets = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
    os.makedirs(pasta_assets, exist_ok=True)

    assets = {
        "cabeca.png": criar_sprite_pixel_art(MAPA_CABECA, PALETA_COBRA, escala=2),
        "corpo.png": criar_sprite_pixel_art(MAPA_CORPO, PALETA_COBRA, escala=2),
        "cauda.png": criar_sprite_pixel_art(MAPA_CAUDA, PALETA_COBRA, escala=2),
        "maca.png": criar_sprite_pixel_art(MAPA_MACA, PALETA_MACA, escala=2),
        "fundo_menu.png": criar_fundo_menu(largura_final=640, altura_final=520),
        "fundo_jogo.png": criar_fundo_jogo(largura_final=640, altura_final=480, celula=32),
    }

    for nome_arquivo, superficie in assets.items():
        caminho = os.path.join(pasta_assets, nome_arquivo)
        pygame.image.save(superficie, caminho)
        print(f"Gerado: assets/{nome_arquivo} ({superficie.get_width()}x{superficie.get_height()} px)")

    pygame.quit()
    print("Todos os assets florestais em pixel art foram gerados em assets/!")


if __name__ == "__main__":
    main()