import pygame
from pygame.sprite import Sprite
from food import Food

class Counter(Sprite):
    def __init__(self, screen, settings):
        super().__init__()
        self.screen = screen
        self.settings = settings
        self.font = pygame.font.SysFont(None, 28)
        # Visual placeholder do balcão (retângulo marrom de 200x100)
        self.image = pygame.Surface((200, 100), pygame.SRCALPHA)
        pygame.draw.rect(self.image, (139, 69, 19), (0, 0, 200, 100), border_radius=12)
        self.rect = self.image.get_rect()
        self.rect.center = (settings.screen_width // 2, settings.screen_height - 50)
        self.cook_time = 3
        self.interact_rect = self.rect.inflate(40, 40) #para colisão
        #coisas a guardar
        self.ordered_food = {}
        for each_table_id in range(1, self.settings.total_tables + 1):
            self.ordered_food[each_table_id] = []

        self.ready_food = {}
        for each_table_id in range(1, self.settings.total_tables + 1):
            self.ready_food[each_table_id] = []

        self.cook_timers = {}
        for each_table_id in range(1, self.settings.total_tables + 1):
            self.cook_timers[each_table_id] = 0.0

    def update(self, dt):
        for table_id, orders in self.ordered_food.items():
            if orders:
                self.cook_timers[table_id] += dt
                if self.cook_timers[table_id] >= self.cook_time:
                    for persons_order in orders:
                        for name in persons_order:
                            new_food = Food(self.screen, self.rect.center, pygame.math.Vector2(0, 0), food_type=name)
                            self.ready_food[table_id].append(new_food)
                    self.ordered_food[table_id] = []
                    self.cook_timers[table_id] = 0.0  
                    #TODO: dps adicionar um relogiozinho, mas agora, não é importante. tbm, fazer com que visualmente mostre no counter.

    def clear_table(self, table_id):
        """Apaga tudo que a cozinha tinha dessa mesa (quando o cliente vai embora)."""
        self.ordered_food[table_id] = []
        self.ready_food[table_id] = []
        self.cook_timers[table_id] = 0.0

    def draw(self):
        """Desenha o balcão na tela."""
        self.screen.blit(self.image, self.rect)
        if any(self.ready_food.values()):
            alert = self.font.render("!", True, (220, 40, 40))
            self.screen.blit(alert, (self.rect.right - 20, self.rect.top + 8))

    