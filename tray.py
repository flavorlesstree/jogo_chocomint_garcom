import pygame
from pygame.sprite import Sprite

class Tray(Sprite):
    def __init__(self, position, max_foods=3):
        super().__init__()
        self.position = pygame.Vector2(position)
        self.max_foods = max_foods
        self.foods = []  # Única fonte da verdade: guarda os objetos Food na bandeja
        self.image = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (200, 200, 200), (15, 15), 15)  # Bandeja cinza
        self.rect = self.image.get_rect(center=self.position)

    def add_food(self, food):
        """Adiciona comida a bandeja se ainda não atingiu o limite."""
        if len(self.foods) < self.max_foods:
            self.foods.append(food)
            return True  # Deu certo adicionar
        return False     # Bandeja cheia!

    def remove_food(self, food):
        """Remove comida da bandeja."""
        if food in self.foods:
            self.foods.remove(food)

    def get_food_types(self):
        """Retorna só os nomes/tipos das comidas na bandeja (ex: ['X', 'Y']) para conferir o pedido."""
        return [food.food_type for food in self.foods]

    def update_position(self, new_pos):
        """Move a bandeja e todas as comidas que estão em cima dela."""
        self.position = pygame.Vector2(new_pos)
        self.rect.center = (round(self.position.x), round(self.position.y))
        for food in self.foods:
            food.rect.center = self.rect.center

    def draw(self, screen):
        """Desenha a bandeja e as comidas nela."""
        screen.blit(self.image, self.rect)
        for food in self.foods:
            food.draw(screen)