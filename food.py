import pygame
from pygame.sprite import Sprite
from assets import load_image

# qual imagem (dentro de sprites/) representa cada comida do cardápio
FOOD_SPRITES = {
    "Hambúrguer": "spr_hamburguer.png",
    "Batata Frita": "spr_batata_frita.png",
    "Refrigerante": "spr_refrigerante.png",
    "Panqueca": "spr_panqueca.png",
    "Omelete": "spr_omelete.png",
}

class Food(Sprite):
    """Representa um prato arremessado pelo Chocomint."""
    def __init__(self, screen, pos, direction, food_type="Hambúrguer"):
        super().__init__()
        self.screen = screen
        self.food_type = food_type
        self.speed = 400  # Velocidade em pixels por segundo
        sprite_name = FOOD_SPRITES.get(food_type, "spr_hamburguer.png")
        self.image = load_image(sprite_name, (36, 36), keep_ratio=True)
        self.rect = self.image.get_rect(center=pos)

        self.pos = pygame.math.Vector2(pos)
        # Se o Chocomint estiver parado na hora de jogar, joga para a direita (onde ficam as mesas)
        if direction.length() > 0:
            self.direction = direction.normalize()
        else:
            self.direction = pygame.math.Vector2(1, 0)

    def update(self, dt, tables):
        # move a comida na direção em que foi jogada
        self.pos += self.direction * self.speed * dt
        self.rect.center = (round(self.pos.x), round(self.pos.y))

        #TODO: ideia de punições, talvez tipo, níveis, sabe?
        #1: jogar prato em mesa q não tá "waiting_for_order" ocorre nada, talvez um nível fácil?
        #2: se o prato chegar ao ponto de acabar se deletando, recebe punição por "desperdicio", nível médio
        #3: se dar comida com uma que não pediu, recebe punição de "wrong" 
        # remove a comida da memória se sair da tela
        if not self.screen.get_rect().colliderect(self.rect):
            self.kill()
            return "wasted"

        #retorna se a comida colidiu com alguma mesa
        for table in tables:
            if self.rect.colliderect(table.rect) and table.status == "waiting_for_food":
                return table
        return None
        
    def draw(self):
        self.screen.blit(self.image, self.rect)