"""Carrega imagens usando caminhos RELATIVOS À PASTA DO PROJETO.

Assim o jogo abre certo independente de onde o terminal estiver (não depende do
"diretório atual"). Se a imagem não existir, devolve um quadrado colorido no
lugar, então o jogo nunca quebra por falta de sprite.
"""
import os
import pygame

# pasta onde este arquivo está = pasta do projeto
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# guarda as imagens já carregadas, pra não ler o mesmo arquivo do disco toda hora
_cache = {}


def asset_path(*parts):
    """Monta o caminho de um arquivo a partir da pasta do projeto."""
    return os.path.join(BASE_DIR, *parts)


def image_exists(*parts):
    """Diz se o arquivo existe (usado nas telas de game over personalizadas)."""
    return os.path.exists(asset_path(*parts))


def load_image(filename, size=None, keep_ratio=False, fallback_color=(200, 60, 60), smooth=True):
    """Carrega uma imagem da pasta 'sprites'.

    size: (largura, altura) para redimensionar.
    keep_ratio: se True, 'size' vira uma caixa e a imagem cabe nela sem distorcer.
    smooth: False para pixel art (redimensiona sem borrar os quadradinhos).
    fallback_color: cor do quadrado usado se o arquivo não existir.
    """
    key = (filename, size, keep_ratio, smooth)
    if key in _cache:
        return _cache[key]

    try:
        image = pygame.image.load(asset_path("sprites", filename)).convert_alpha()
    except (pygame.error, FileNotFoundError):
        width, height = size or (50, 50)
        image = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.rect(image, fallback_color, (0, 0, width, height), border_radius=10)

    if size:
        if keep_ratio:
            w, h = image.get_size()
            scale = min(size[0] / w, size[1] / h)
            new_size = (max(1, round(w * scale)), max(1, round(h * scale)))
        else:
            new_size = size
        resize = pygame.transform.smoothscale if smooth else pygame.transform.scale
        image = resize(image, new_size)

    _cache[key] = image
    return image
