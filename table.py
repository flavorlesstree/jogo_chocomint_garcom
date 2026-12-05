import pygame
import random
from pygame.sprite import Sprite

class Table(Sprite):
    """Representa uma mesa do restaurante que faz pedidos."""

    def __init__(self, screen, settings, table_id, x, y):
        super().__init__()
        self.screen = screen
        self.settings = settings
        self.table_id = table_id

        # Visual placeholder da mesa (retângulo marrom claro de 140x90)
        # Depois você troca por: self.image = pygame.image.load('images/mesa.png')
        self.image = pygame.Surface((140, 90))
        self.image.fill((190, 140, 90))
        pygame.draw.rect(self.image, (110, 75, 45), (0, 0, 140, 90), 4)

        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y) #?

        # Área um pouco maior em volta da mesa para o Chocomint conseguir interagir sem precisar entrar dentro dela
        self.interact_rect = self.rect.inflate(40, 40)

        # Pedido atual da mesa (ex: ['X', 'Y', 'Z'] ou vazio se não pediu nada ainda)
        self.has_order = False
        self.order = []
        self.font = pygame.font.SysFont(None, 28)

    def generate_order(self):
        """Cria um novo pedido aleatório de 1 a 3 itens."""
        menu = ["X", "Y", "Z"]
        amount = random.randint(1, 3)
        self.order = random.choices(menu, k=amount)
        self.has_order = True

    def clear_order(self):
        """Limpa o pedido depois que foi entregue."""
        self.order = []
        self.has_order = False

    def blitme(self):
        """Desenha a mesa e o número dela na tela."""
        self.screen.blit(self.image, self.rect)

        # Desenha o número da mesa ("Mesa 1", etc.)
        label = self.font.render(f"Mesa {self.table_id}", True, (255, 255, 255))
        label_rect = label.get_rect(center=self.rect.center)
        self.screen.blit(label, label_rect)

        # Se tiver pedido ativo, desenha um aviso ("!") em cima da mesa
        if self.has_order:
            alert = self.font.render("!", True, (220, 40, 40))
            self.screen.blit(alert, (self.rect.right - 20, self.rect.top + 8))