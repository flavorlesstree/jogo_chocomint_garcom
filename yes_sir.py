import sys
import pygame
from settings import Settings
import game_stats
from match import Match
from screens import MenuScreen, GameOverScreen
import game_functions as gf

#TODO: ainda tenho q fazer os gráficos, não gostei da posição das mesas atualmente.


class Game:
    """Controla qual tela está aberta: menu, partida ou game over."""

    def __init__(self):
        pygame.init()
        self.settings = Settings()
        self.screen = pygame.display.set_mode((self.settings.screen_width, self.settings.screen_height))
        pygame.display.set_caption("Yes, Sir! - Chocomint Simulator")
        self.clock = pygame.time.Clock()

        self.stats = game_stats.GameStats(self.settings)
        self.menu = MenuScreen(self.screen, self.settings)
        self.game_over_screen = GameOverScreen(self.screen, self.settings)
        self.match = None

    def start_match(self):
        """Começa uma partida nova do zero."""
        self.stats.reset_stats()
        self.match = Match(self.screen, self.settings, self.stats)
        self.stats.state = "playing"

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.stats.game_active = False
        elif self.stats.state == "menu":
            action = self.menu.handle_event(event)
            if action == "play":
                self.start_match()
            elif action == "quit":
                self.stats.game_active = False
        elif self.stats.state == "playing":
            self.match.handle_event(event)
        elif self.stats.state == "game_over":
            action = self.game_over_screen.handle_event(event)
            if action == "retry":
                self.start_match()
            elif action == "menu":
                self.stats.state = "menu"

    def update(self, dt):
        if self.stats.state == "playing":
            self.match.update(dt)
            if self.match.is_over():
                self.stats.update_high_score()
                self.game_over_screen.set_result(self.stats)
                self.stats.state = "game_over"

    def draw(self):
        if self.stats.state == "menu":
            self.menu.draw()
        elif self.stats.state == "playing":
            self.match.draw()
        elif self.stats.state == "game_over":
            self.game_over_screen.draw()
        pygame.display.flip()

    def run(self):
        while self.stats.game_active:
            # limita o dt: se a janela travar (ao arrastar, por exemplo), o jogo não "pula" tudo de uma vez
            dt = min(self.clock.tick(self.settings.FPS) / 1000.0, 0.05)
            for event in pygame.event.get():
                self.handle_event(event)
            self.update(dt)
            self.draw()
        pygame.quit()
        sys.exit()


def run_game():
    Game().run()

if __name__ == "__main__":
    run_game()
