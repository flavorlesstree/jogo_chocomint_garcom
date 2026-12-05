import pygame
from pygame.sprite import Sprite

class Food(Sprite):
    """Representa um prato arremessado pelo Chocomint."""
    def __init__(self, screen, pos, direction, food_type="Hambúrguer"):
        super().__init__()
        self.screen = screen
        self.food_type = food_type
        self.speed = 10  # Velocidade em pixels por segundo
        # Visual placeholder do prato (círculo vermelho de 24x24)
        self.image = pygame.Surface((24, 24), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (220, 60, 60), (12, 12), 12)
        self.rect = self.image.get_rect(center=pos)

        self.pos = pygame.math.Vector2(pos)
        # Se o Chocomint estiver parado na hora de jogar, joga para a direita (onde ficam as mesas)
        if direction.length() > 0:
            self.direction = direction.normalize()
        else:
            self.direction = pygame.math.Vector2(1, 0)

    def update(self, dt):
        # Move a comida na direção em que foi jogada
        self.pos += self.direction * self.speed * dt
        self.rect.center = (round(self.pos.x), round(self.pos.y))

        # Remove a comida da memória se sair da tela
        if not self.screen.get_rect().colliderect(self.rect):
            self.kill()

    def blitme(self):
        self.screen.blit(self.image, self.rect)