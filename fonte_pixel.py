# fonte_pixel.py
# Renderizador de fonte pixel art sem suavização (nearest-neighbor).
# Funciona sem baixar arquivos externos e também aceita opcionalmente
# uma fonte TrueType pixelada em assets/pixel_font.ttf.

import os
import pygame

# Mapa de glifos bitmap 5x7 (cada '#' vira um pixel ampliado por escala inteira)
GLIFOS_5X7 = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    # Acentos comuns em português
    "Á": ["00010", "00100", "01110", "10001", "11111", "10001", "10001"],
    "À": ["01000", "00100", "01110", "10001", "11111", "10001", "10001"],
    "Â": ["00100", "01010", "01110", "10001", "11111", "10001", "10001"],
    "Ã": ["01010", "10100", "01110", "10001", "11111", "10001", "10001"],
    "É": ["00010", "00100", "11111", "10000", "11110", "10000", "11111"],
    "Ê": ["00100", "01010", "11111", "10000", "11110", "10000", "11111"],
    "Í": ["00010", "00100", "01110", "00100", "00100", "00100", "01110"],
    "Ó": ["00010", "00100", "01110", "10001", "10001", "10001", "01110"],
    "Ô": ["00100", "01010", "01110", "10001", "10001", "10001", "01110"],
    "Õ": ["01010", "10100", "01110", "10001", "10001", "10001", "01110"],
    "Ú": ["00010", "00100", "10001", "10001", "10001", "10001", "01110"],
    "Ç": ["01110", "10001", "10000", "10000", "10001", "01110", "00100"],
    # Dígitos
    "0": ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    # Pontuação e símbolos
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ",": ["00000", "00000", "00000", "00000", "00100", "00100", "01000"],
    ":": ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "?": ["01110", "10001", "00010", "00100", "00100", "00000", "00100"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "_": ["00000", "00000", "00000", "00000", "00000", "00000", "11111"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    "[": ["01110", "01000", "01000", "01000", "01000", "01000", "01110"],
    "]": ["01110", "00010", "00010", "00010", "00010", "00010", "01110"],
    "|": ["00100", "00100", "00100", "00100", "00100", "00100", "00100"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "×": ["00000", "10001", "01010", "00100", "01010", "10001", "00000"],
}


class FontePixel:
    """Desenha textos em pixel art nítida, com sombra opcional e cache simples."""

    def __init__(self, pasta_assets=None, nome_ttf="pixel_font.ttf"):
        self.caminho_ttf = None
        self.fontes_ttf = {}

        # Se o usuário colocar uma fonte .ttf pixelada (ex: Press Start 2P) em assets/,
        # ela é carregada automaticamente sem suavização (antialias=False).
        if pasta_assets is not None:
            candidato = os.path.join(pasta_assets, nome_ttf)
            if os.path.exists(candidato):
                self.caminho_ttf = candidato

    def _obter_fonte_ttf(self, escala):
        """Carrega e guarda em cache o tamanho equivalente da fonte .ttf."""
        tamanho = max(8, int(escala * 7))
        if tamanho not in self.fontes_ttf:
            try:
                self.fontes_ttf[tamanho] = pygame.font.Font(self.caminho_ttf, tamanho)
            except pygame.error:
                self.caminho_ttf = None
                return None
        return self.fontes_ttf[tamanho]

    def _desenhar_bitmap(self, superficie, texto, cor, escala, offset_x=0, offset_y=0):
        """Desenha os blocos de cada caractere da fonte bitmap 5x7."""
        passo_x = 6 * escala
        cursor_x = offset_x

        for caractere in texto:
            glifo = GLIFOS_5X7.get(caractere, GLIFOS_5X7["?"])
            for linha_idx, linha in enumerate(glifo):
                for col_idx, bit in enumerate(linha):
                    if bit == "1":
                        rect = pygame.Rect(
                            cursor_x + col_idx * escala,
                            offset_y + linha_idx * escala,
                            escala,
                            escala,
                        )
                        pygame.draw.rect(superficie, cor, rect)
            cursor_x += passo_x

    def renderizar(self, texto, cor, escala=2, sombra=True, cor_sombra=(14, 18, 22)):
        """Retorna uma Surface transparente contendo o texto em pixel art."""
        texto_limpo = str(texto).upper()
        if not texto_limpo:
            return pygame.Surface((1, 1), pygame.SRCALPHA)

        deslocamento_sombra = max(1, escala) if sombra else 0

        # Modo 1: fonte .ttf pixelada (se o arquivo existir em assets/)
        if self.caminho_ttf is not None:
            fonte_ttf = self._obter_fonte_ttf(escala)
            if fonte_ttf is not None:
                # antialias=False garante bordas serrilhadas de pixel art
                frente = fonte_ttf.render(texto_limpo, False, cor)
                largura = frente.get_width() + deslocamento_sombra
                altura = frente.get_height() + deslocamento_sombra
                superficie = pygame.Surface((largura, altura), pygame.SRCALPHA)
                if sombra:
                    fundo = fonte_ttf.render(texto_limpo, False, cor_sombra)
                    superficie.blit(fundo, (deslocamento_sombra, deslocamento_sombra))
                superficie.blit(frente, (0, 0))
                return superficie

        # Modo 2 (padrão embutido): fonte bitmap 5x7 puramente em pixels
        largura = max(1, len(texto_limpo) * 6 * escala - escala) + deslocamento_sombra
        altura = 7 * escala + deslocamento_sombra
        superficie = pygame.Surface((largura, altura), pygame.SRCALPHA)

        if sombra:
            self._desenhar_bitmap(
                superficie,
                texto_limpo,
                cor_sombra,
                escala,
                offset_x=deslocamento_sombra,
                offset_y=deslocamento_sombra,
            )

        self._desenhar_bitmap(superficie, texto_limpo, cor, escala, 0, 0)
        return superficie