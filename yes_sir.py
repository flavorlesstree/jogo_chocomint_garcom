import sys
import pygame
from settings import Settings
from chocomint import Chocomint

def run_game():
    pygame.init()
    settings = Settings()
    screen = pygame.display.set_mode((settings.screen_width, settings.screen_height))
    pygame.display.set_caption("Yes, Sir! - Chocomint Simulator")
    clock = pygame.time.Clock()

    player = Chocomint(screen, settings)

    while True:
        dt = clock.tick(settings.FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                # Aperte SHIFT para ligar/desligar os patins
                if event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                    player.skates_active = not player.skates_active

        player.update(dt)

        screen.fill((240, 235, 225))
        player.draw()
        pygame.display.flip()

if __name__ == "__main__":
    run_game()