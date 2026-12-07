import math
import pygame
from pygame.sprite import Sprite
from food import Food

class Counter(Sprite):
    def __init__(self, screen, settings):
        super().__init__()
        self.screen = screen
        self.settings = settings
        self.font = pygame.font.SysFont(None, 28)
        self.small_font = pygame.font.Font(None, 22)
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
        """Desenha o balcão na tela e o que a cozinha está fazendo."""
        self.screen.blit(self.image, self.rect)
        self.draw_kitchen_status()

    def draw_kitchen_status(self):
        """Em cima do balcão, uma caixinha por mesa: relógio = cozinhando, verde = pronto."""
        for table_id in self.ordered_food:
            slot = pygame.Rect(self.rect.left + (table_id - 1) * 50, self.rect.top - 58, 46, 46)
            if self.ready_food[table_id]:
                # pronto: caixa verde com o prato (e quantos pratos tem esperando)
                pygame.draw.rect(self.screen, (130, 205, 130), slot, border_radius=8)
                pygame.draw.rect(self.screen, (40, 110, 40), slot, 3, border_radius=8)
                image = self.ready_food[table_id][0].image
                self.screen.blit(image, image.get_rect(center=slot.center))
                if len(self.ready_food[table_id]) > 1:
                    count = self.small_font.render(f"x{len(self.ready_food[table_id])}", True, (20, 70, 20))
                    self.screen.blit(count, (slot.right - count.get_width() - 4, slot.bottom - 17))
            elif self.ordered_food[table_id]:
                # cozinhando: relógio que vai enchendo até o prato ficar pronto
                pygame.draw.rect(self.screen, (245, 235, 200), slot, border_radius=8)
                pygame.draw.rect(self.screen, (120, 90, 40), slot, 3, border_radius=8)
                ratio = min(1.0, self.cook_timers[table_id] / self.cook_time)
                self.draw_clock(slot.center, 15, ratio)
            else:
                continue
            number = self.small_font.render(str(table_id), True, (60, 60, 60))  # de qual mesa é
            self.screen.blit(number, (slot.x + 5, slot.y + 3))

    def draw_clock(self, center, radius, ratio):
        """Relógio de pizza: a fatia laranja cresce de 0 a 100%, começando de cima."""
        pygame.draw.circle(self.screen, (255, 255, 255), center, radius)
        if ratio > 0:
            points = [center]
            steps = max(2, int(40 * ratio))
            for i in range(steps + 1):
                angle = -math.pi / 2 + 2 * math.pi * ratio * i / steps
                points.append((center[0] + radius * math.cos(angle), center[1] + radius * math.sin(angle)))
            pygame.draw.polygon(self.screen, (230, 150, 40), points)
        pygame.draw.circle(self.screen, (120, 90, 40), center, radius, 2)
