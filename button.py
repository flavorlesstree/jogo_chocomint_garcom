import pygame


class Button:
    """Botão clicável simples (usado no menu e na tela de game over)."""

    def __init__(self, text, center, size=(280, 64), color=(70, 130, 230), hover_color=(110, 170, 255)):
        self.text = text
        self.rect = pygame.Rect(0, 0, *size)
        self.rect.center = center 
        self.font = pygame.font.Font(None, 40)
        self.color = color
        self.hover_color = hover_color

    def is_clicked(self, event):
        """True se o evento for um clique do botão esquerdo em cima do botão."""
        return (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                and self.rect.collidepoint(event.pos))

    def draw(self, screen):
        hovering = self.rect.collidepoint(pygame.mouse.get_pos())
        color = self.hover_color if hovering else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=14)
        pygame.draw.rect(screen, (30, 60, 120), self.rect, 3, border_radius=14)
        label = self.font.render(self.text, True, (255, 255, 255))
        screen.blit(label, label.get_rect(center=self.rect.center))
