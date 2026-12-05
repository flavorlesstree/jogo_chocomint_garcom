import pygame
from pygame.sprite import Sprite

class Hud(Sprite):
    def __init__(self, screen, settings):
        super().__init__()
        self.screen = screen
        self.settings = settings

        # Visual placeholder do HUD (retângulo cinza de 200x50)
        self.image = pygame.Surface((200, 50), pygame.SRCALPHA)
        pygame.draw.rect(self.image, (169, 169, 169), (0, 0, 200, 50), border_radius=12)
        self.rect = self.image.get_rect()
        self.rect.topleft = (10, 10)

    def draw(self):
        """Desenha o HUD na tela."""
        self.screen.blit(self.image, self.rect)