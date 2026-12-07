"""Monta o desenho do Chocomint juntando as camadas (fios, pernas, tronco, braços, cabeça).

Todas as camadas têm 64x64 e já estão no lugar certo, então é só desenhar uma em cima da outra.
Cada pose é uma lista de QUADROS (a animação); cada quadro é (pernas, tronco, braços, cabeça).
O lado esquerdo não é desenhado: é o lado direito espelhado.
"""
import pygame
from assets import load_image

# Tamanho do desenho na tela: 1 = 64x64 (original), 2 = 128x128. Use só números inteiros,
# senão o pixel art fica borrado. A área de colisão (50x50) não muda.
SPRITE_SCALE = 1

# nomes dos arquivos em sprites/chocomint/spr_chocomint_<nome>.png
_front_walk = [
    ("legs_front_walking_one", "torso_front_standing", "arms_front_walking_one", "head_front"),
    ("legs_front_walking_two", "torso_front_standing", "arms_front_walking_two", "head_front"),
]
_front_skate_run = [
    ("legs_front_blades_running_one", "torso_front_blades", "arms_front_blades_running", "head_front_blades"),
    ("legs_front_blades_running_two", "torso_front_blades", "arms_front_blades_running", "head_front_blades"),
]
_back_walk = [
    ("legs_back_walking_one", "torso_back_standing", "arms_back_walking_one", "head_back"),
    ("legs_back_walking_two", "torso_back_standing", "arms_back_walking_two", "head_back"),
]
_back_skate_run = [
    ("back_blades_running_one", "torso_back_blades_running", "arms_back_blades_running_one", "head_back_blades"),
    ("legs_back_blades_running_two", "torso_back_blades_running", "arms_back_blades_running_one", "head_back_blades"),
]
_side_stand = [("legs_side", "torso_side", "arms_side", "head_side")]
_side_walk = [
    (["legs_side_walking_back", "legs_side_walking_front"], "torso_side", "arms_side_walking_one", "head_side"),
    ("legs_side", "torso_side", "arms_side_walking_two", "head_side"),
]

# (de onde está olhando, o que está fazendo) -> quadros
#  stand = parado | walk = andando | skate_stand = patins parado | skate_run = patins correndo
POSES = {
    ("front", "stand"): [("legs_front_standing", "torso_front_standing", "arms_front_standing", "head_front")],
    ("front", "walk"): _front_walk,
    ("front", "skate_stand"): [("legs_front_blades_standing", "torso_front_blades", "arms_front_blades_standing", "head_front_blades")],
    ("front", "skate_run"): _front_skate_run,

    ("back", "stand"): [("legs_back_standing", "torso_back_standing", "arms_back_standing", "head_back")],
    ("back", "walk"): _back_walk,
    ("back", "skate_stand"): [("legs_back_blades_standing", "torso_back_blades_running", "arms_back_blades_standing", "head_back_blades")],
    ("back", "skate_run"): _back_skate_run,

    # de lado ainda não existem os desenhos de patins: usa os de andar
    ("side", "stand"): _side_stand,
    ("side", "walk"): _side_walk,
    ("side", "skate_stand"): _side_stand,
    ("side", "skate_run"): _side_walk,
}

# braços segurando a bandeja. De costas reaproveita o desenho de frente, só que ATRÁS do corpo.
HOLDING_ARMS = {
    "front": "arms_front_holding_tray",
    "side": "arms_side_holding_tray",
    "back": "arms_front_holding_tray",
}
# onde desenhar a bandeja: (x, y do canto de cima à esquerda, largura)  -> largura None = tamanho original
# a bandeja é desenhada POR CIMA dos braços, na altura das mãos
TRAY_PLACE = {
    "front": (8, 25, None),
    "back": (8, 25, None),
    "side": (27, 25, 26),  # de lado a bandeja aparece mais estreita
}


class ChocomintSprites:
    """Guarda as imagens prontas do Chocomint, montadas só na primeira vez que são pedidas."""

    def __init__(self):
        self.cache = {}
        self.tray_image = load_image("spr_tray.png")

    def part(self, name):
        return load_image(f"chocomint/spr_chocomint_{name}.png")

    def compose(self, base, frame, holding):
        legs, torso, arms, head = frame
        if holding:
            arms = HOLDING_ARMS[base]
        behind = holding and base == "back"   # de costas, bandeja e braços ficam ATRÁS do corpo

        image = pygame.Surface((64, 64), pygame.SRCALPHA)
        image.blit(self.part("wires_normal"), (0, 0))     # fios por trás de tudo
        if behind:
            image.blit(self.part(arms), (0, 0))
            self.blit_tray(image, base)
        for leg in ([legs] if isinstance(legs, str) else legs):
            image.blit(self.part(leg), (0, 0))
        image.blit(self.part(torso), (0, 0))
        if not behind:                                    # de frente/lado: braços, e a bandeja POR CIMA deles
            image.blit(self.part(arms), (0, 0))
            if holding:
                self.blit_tray(image, base)
        image.blit(self.part(head), (0, 0))
        return image

    def blit_tray(self, image, base):
        x, y, width = TRAY_PLACE[base]
        tray = self.tray_image
        if width:
            tray = pygame.transform.scale(tray, (width, tray.get_height()))
        image.blit(tray, (x, y))

    def get(self, direction, skating, moving, holding, frame_index):
        """direction: "front", "back", "left" ou "right". Devolve a imagem 64x64 pronta."""
        base = "side" if direction in ("left", "right") else direction
        if skating:
            state = "skate_run" if moving else "skate_stand"
        else:
            state = "walk" if moving else "stand"

        frames = POSES[(base, state)]
        index = frame_index % len(frames)
        key = (direction, state, holding, index)
        if key not in self.cache:
            image = self.compose(base, frames[index], holding)
            if direction == "left":
                image = pygame.transform.flip(image, True, False)
            if SPRITE_SCALE != 1:  # scale (e não smoothscale) mantém os quadradinhos nítidos
                image = pygame.transform.scale(image, (64 * SPRITE_SCALE, 64 * SPRITE_SCALE))
            self.cache[key] = image
        return self.cache[key]
