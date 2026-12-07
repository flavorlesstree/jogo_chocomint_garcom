import math
import pygame


class Hud:
    """Tudo que aparece "por cima" do jogo: estresse, pontos, vidas, tempo e anotações."""

    def __init__(self, screen, settings):
        self.screen = screen
        self.settings = settings
        self.font_big = pygame.font.Font(None, 40)
        self.font = pygame.font.Font(None, 28)
        self.font_small = pygame.font.Font(None, 24)
        self.text_color = (60, 60, 60)

    def draw(self, stats, chocomint, sabotage=None):
        """Desenha o HUD completo na tela."""
        self.draw_stress(chocomint)
        self.draw_score(stats)
        self.draw_lives(stats)
        self.draw_time(stats)
        self.draw_notes(chocomint, sabotage)
        self.draw_tray(chocomint)

    # ---------- estresse (cima, esquerda) ----------
    def draw_stress(self, chocomint):
        ratio = chocomint.stress / self.settings.max_stress
        self.draw_face((40, 46), ratio)

        label = self.font.render("Estresse", True, self.text_color)
        self.screen.blit(label, (80, 12))

        bar = pygame.Rect(80, 38, 300, 24)
        pygame.draw.rect(self.screen, (210, 210, 210), bar, border_radius=8)
        if ratio > 0:
            fill = pygame.Rect(bar.x, bar.y, int(bar.width * ratio), bar.height)
            color = (90, 190, 90) if ratio < 0.5 else (230, 180, 40) if ratio < 0.8 else (220, 50, 50)
            pygame.draw.rect(self.screen, color, fill, border_radius=8)
        pygame.draw.rect(self.screen, self.text_color, bar, 2, border_radius=8)

    def draw_face(self, center, ratio):
        """Carinha que muda de humor conforme o estresse."""
        x, y = center
        dark = (40, 40, 40)
        pygame.draw.circle(self.screen, (255, 225, 120), center, 22)
        pygame.draw.circle(self.screen, dark, center, 22, 2)
        pygame.draw.circle(self.screen, dark, (x - 8, y - 5), 3)
        pygame.draw.circle(self.screen, dark, (x + 8, y - 5), 3)
        if ratio < 0.4:      # tranquilo: sorriso
            pygame.draw.arc(self.screen, dark, (x - 9, y - 2, 18, 14), math.pi, 2 * math.pi, 2)
        elif ratio < 0.7:    # incomodado: boca reta
            pygame.draw.line(self.screen, dark, (x - 7, y + 8), (x + 7, y + 8), 2)
        else:                # estressado: boca triste e sobrancelhas bravas
            pygame.draw.arc(self.screen, dark, (x - 9, y + 4, 18, 14), 0, math.pi, 2)
            pygame.draw.line(self.screen, dark, (x - 13, y - 13), (x - 4, y - 8), 2)
            pygame.draw.line(self.screen, dark, (x + 13, y - 13), (x + 4, y - 8), 2)

    # ---------- pontos (cima, meio) ----------
    def draw_score(self, stats):
        score = self.font_big.render(f"Pontos: {stats.score}", True, self.text_color)
        self.screen.blit(score, (430, 14))
        best = self.font_small.render(f"Recorde: {stats.high_score}", True, (110, 110, 110))
        self.screen.blit(best, (430, 46))

    # ---------- vidas (cima, direita) ----------
    def draw_lives(self, stats):
        total = self.settings.max_lives
        for i in range(total):
            x = self.settings.screen_width - 50 - (total - 1 - i) * 44
            color = (220, 50, 70) if i < stats.lives else (200, 200, 200)
            self.draw_heart((x, 40), color)
        label = self.font.render("Vidas", True, self.text_color)
        self.screen.blit(label, (self.settings.screen_width - 50 - (total - 1) * 44 - 18, 8))

    def draw_heart(self, center, color):
        x, y = center
        pygame.draw.circle(self.screen, color, (x - 8, y - 5), 9)
        pygame.draw.circle(self.screen, color, (x + 8, y - 5), 9)
        pygame.draw.polygon(self.screen, color, [(x - 16, y - 1), (x + 16, y - 1), (x, y + 17)])

    # ---------- tempo (baixo, direita) ----------
    def draw_time(self, stats):
        width, height = self.settings.screen_width, self.settings.screen_height
        bar = pygame.Rect(width - 360, height - 60, 340, 36)
        label = self.font.render("Tempo restante", True, self.text_color)
        self.screen.blit(label, (bar.x, bar.y - 24))

        ratio = max(0, stats.time_left / self.settings.game_duration)
        ratio = min(1, ratio)
        pygame.draw.rect(self.screen, (210, 210, 210), bar, border_radius=8)
        if ratio > 0:
            fill = pygame.Rect(bar.x, bar.y, int(bar.width * ratio), bar.height)
            color = (90, 150, 230) if stats.time_left > 15 else (220, 50, 50)
            pygame.draw.rect(self.screen, color, fill, border_radius=8)
        pygame.draw.rect(self.screen, self.text_color, bar, 2, border_radius=8)
        seconds = self.font.render(f"{max(0, int(stats.time_left))}s", True, (255, 255, 255))
        self.screen.blit(seconds, seconds.get_rect(center=bar.center))

    # ---------- bloquinho de anotações (baixo, esquerda) ----------
    def draw_notes(self, chocomint, sabotage=None):
        height = self.settings.screen_height
        box = pygame.Rect(20, height - 130, 380, 110)
        label = self.font.render("Anotações", True, self.text_color)
        self.screen.blit(label, (box.x, box.y - 24))

        pygame.draw.rect(self.screen, (255, 250, 220), box, border_radius=8)
        border, width = self.text_color, 2
        if sabotage and sabotage.note_flash > 0 and int(sabotage.note_flash * 8) % 2 == 0:
            border, width = (220, 50, 50), 4  # a borda pisca quando o bloquinho é sabotado
        pygame.draw.rect(self.screen, border, box, width, border_radius=8)

        lines = []
        for table_id, orders in chocomint.notes.items():
            if orders:
                shown_id = table_id
                if sabotage:  # o bloquinho pergunta o que mostrar; os dados de verdade não mudam
                    shown_id = sabotage.note_number(table_id)
                    orders = sabotage.orders_in_note(table_id, orders)
                # 'orders' é uma lista de listas (uma por pessoa): junta tudo em uma lista só
                foods = [food for person in orders for food in person]
                lines.append(f"Mesa {shown_id}: " + ", ".join(foods))
        if not lines:
            lines = ["(vazio)"]

        for i, text in enumerate(lines):
            rendered = self.font_small.render(text, True, self.text_color)
            self.screen.blit(rendered, (box.x + 10, box.y + 8 + i * 23))

    # ---------- o que está na bandeja (cima, meio) ----------
    def draw_tray(self, chocomint):
        label = self.font.render("Bandeja", True, self.text_color)
        self.screen.blit(label, (430, 88))
        foods = chocomint.held_tray.foods if chocomint.held_tray else []
        for i in range(3):
            slot = pygame.Rect(520 + i * 46, 78, 42, 42)
            pygame.draw.rect(self.screen, (235, 230, 215), slot, border_radius=8)
            pygame.draw.rect(self.screen, self.text_color, slot, 2, border_radius=8)
            if i < len(foods):
                image = foods[i].image
                self.screen.blit(image, image.get_rect(center=slot.center))
