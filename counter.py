import pygame
from pygame.sprite import Sprite

class Counter(Sprite):
    def __init__(self, screen, settings):
        super().__init__()
        self.screen = screen
        self.settings = settings

        # Visual placeholder do balcão (retângulo marrom de 200x100)
        self.image = pygame.Surface((200, 100), pygame.SRCALPHA)
        pygame.draw.rect(self.image, (139, 69, 19), (0, 0, 200, 100), border_radius=12)
        self.rect = self.image.get_rect()
        self.rect.center = (settings.screen_width // 2, settings.screen_height - 50)

    def update(self):
        #TODO: começar o contador de que a comida está sendo preparada quando o chocomint entrega o pedido.
        #TODO: adicionar aviso quando a comida está pronta
        pass
    def draw(self):
        """Desenha o balcão na tela."""
        self.screen.blit(self.image, self.rect)