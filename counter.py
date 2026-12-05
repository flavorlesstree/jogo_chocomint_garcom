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

        self.interact_rect = self.rect.inflate(40, 40) #para colisão
        self.ordered_food = {}
        for each_table_id in range(1, self.settings.total_tables + 1):
            self.ordered_food[each_table_id] = []

        self.ready_food = {}
        for each_table_id in range(1, self.settings.total_tables + 1):
            self.ready_food[each_table_id] = []

    def update(self, chocomint):
        #TODO: começar o contador de que a comida está sendo preparada quando o chocomint entrega o pedido.
        #TODO: adicionar aviso quando a comida está pronta
        pass
    def draw(self):
        """Desenha o balcão na tela."""
        self.screen.blit(self.image, self.rect)