from pygame.sprite import Group
import sys
import pygame
from settings import Settings
from chocomint import Chocomint
from table import Table
from food import Food
import game_stats
import game_functions as gf
import counter as c
import hud as h

#TODO: que hora eu acordo amanhã pra começar a trabalhar no jogo??? eu ainda tenho q fazer os gráficos, não gostei da posição das mesas atualmente.

def run_game():
    pygame.init()
    settings = Settings()
    screen = pygame.display.set_mode((settings.screen_width, settings.screen_height))
    pygame.display.set_caption("Yes, Sir! - Chocomint Simulator")
    clock = pygame.time.Clock()

    ##importações de outras classes ----
    chocomint = Chocomint(screen, settings)
    counter = c.Counter(screen, settings)
    hud = h.Hud(screen, settings)
    gs = game_stats.GameStats(settings)
    tables = Group()
    foods = Group()
    # Posições (x, y) das 4 mesas na direita da tela:
    table_positions = [
        (650, 140),  # Mesa 1 (cima, esquerda)
        (900, 140),  # Mesa 2 (cima, direita)
        (650, 320),  # Mesa 3 (baixo, esquerda)
        (900, 320),  # Mesa 4 (baixo, direita)
    ]

    for index, (x, y) in enumerate(table_positions, start=1):
        table = Table(screen, settings, index, x, y)
        tables.add(table)

    # Faz a Mesa 1 já começar com um pedido para testar
    for table in tables:
        if table.real_id == 1:
            table.generate_order()
    while gs.game_active:
        fps = clock.tick(settings.FPS) / 1000.0
        screen.fill((240, 235, 225))
        #para desenhar as mesas
        for table in tables:
            table.draw()    
        for food in foods:
            table_or_result_hit = food.update(fps, tables)
            if table_or_result_hit == "wasted": # devolve a mesa que bateu, None, ou foi desperdiçada.
                pass      
            elif table_or_result_hit:
                result = table_or_result_hit.receive_food(food)
                food.kill()
                if result == "correct":
                    chocomint.change_stress(-settings.stress_relief_food)
                    if table_or_result_hit.status == "eating":
                        chocomint.clear_notes_from_singular_table(table_or_result_hit)
                else:
                    chocomint.change_stress(settings.stress_wrong_food) 
            if food.alive():
                food.draw()            
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                    chocomint.status_skates_active = not chocomint.status_skates_active
                elif event.key == pygame.K_e:
                    chocomint.interact(tables, counter)
                elif event.key == pygame.K_f:
                    chocomint.pick_up_food(counter)
        chocomint.update(fps, tables, counter, foods)
        counter.update(fps)
        #seção onde tudo é mostrado na tela
        chocomint.draw()
        counter.draw()
        hud.draw()
        pygame.display.flip()
    #TODO: botar as mesas. chão. fazer com que ele consiga jogar comida.

if __name__ == "__main__":
    run_game()