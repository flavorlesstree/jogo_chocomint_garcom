import pygame
from pygame.sprite import Group
import game_functions as gf
from chocomint import Chocomint
from counter import Counter
from table import Table
from hud import Hud
from spawner import OrderSpawner
from sabotage import Sabotage


class Match:
    """Uma partida: junta o Chocomint, as mesas, o balcão, as comidas e o HUD.

    É aqui que mora o que antes ficava solto dentro do laço do yes_sir.py.
    """

    def __init__(self, screen, settings, stats):
        self.screen = screen
        self.settings = settings
        self.stats = stats

        self.chocomint = Chocomint(screen, settings)
        self.counter = Counter(screen, settings)
        self.hud = Hud(screen, settings)
        self.spawner = OrderSpawner(settings)
        self.sabotage = Sabotage(settings)
        self.tables = Group()
        self.foods = Group()  # só as comidas que estão voando

        # Posições (x, y) das 4 mesas na direita da tela:
        table_positions = [
            (650, 140),  # Mesa 1 (cima, esquerda)
            (900, 140),  # Mesa 2 (cima, direita)
            (650, 320),  # Mesa 3 (baixo, esquerda)
            (900, 320),  # Mesa 4 (baixo, direita)
        ]
        for index, (x, y) in enumerate(table_positions, start=1):
            self.tables.add(Table(screen, settings, index, x, y, sabotage=self.sabotage))

    # ---------- teclas apertadas UMA vez (os movimentos ficam no Chocomint) ----------
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                self.chocomint.status_skates_active = not self.chocomint.status_skates_active
            elif event.key == pygame.K_e:
                self.chocomint.interact(self.tables, self.counter)
            elif event.key == pygame.K_f:
                self.chocomint.pick_up_food(self.counter)

    # ---------- a cada frame ----------
    def update(self, dt):
        self.stats.time_left -= dt
        self.spawner.update(dt, self.tables)
        self.sabotage.update(dt, self.tables, self.chocomint)

        # clientes perdem a paciência e vão embora
        for table in self.tables:
            if table.update(dt) == "left":
                self.client_left(table)

        # comidas voando: cada uma devolve a mesa que bateu, "wasted" ou None
        for food in self.foods:
            hit = food.update(dt, self.tables)
            if hit == "wasted":
                pass  # TODO: punição por desperdício (nível médio)
            elif hit:
                self.resolve_food(food, hit)

        self.chocomint.update(dt, self.tables, self.counter, self.foods)
        self.counter.update(dt)
        self.check_shock()

    def resolve_food(self, food, table):
        """A comida bateu numa mesa que esperava: a mesa julga, o jogo aplica as consequências."""
        result = table.receive_food(food)
        food.kill()
        if result == "correct":
            self.chocomint.change_stress(-self.settings.stress_relief_food)
            self.stats.score += self.settings.score_per_food
            if table.status == "eating":  # o pedido da mesa foi completado
                self.chocomint.clear_notes_from_singular_table(table)
                self.stats.score += self.settings.score_per_order
                self.stats.delivered_orders += 1
                self.stats.time_left += self.settings.time_bonus_per_order
        else:
            self.chocomint.change_stress(self.settings.stress_wrong_food)
            self.stats.time_left -= self.settings.time_penalty_wrong

    def client_left(self, table):
        """O cliente cansou de esperar: perde uma vida e a mesa é limpa por inteiro."""
        self.stats.lives -= 1
        self.chocomint.clear_notes_from_singular_table(table)
        self.chocomint.tables_pending.discard(table.real_id)
        self.counter.clear_table(table.real_id)

    def check_shock(self):
        """Se o Chocomint dá choque perto de uma mesa com clientes, eletriza alguém."""
        if not self.chocomint.status_is_shocking:
            return
        center = pygame.math.Vector2(self.chocomint.rect.center)
        for table in self.tables:
            if table.status == "empty":
                continue
            # ponto da mesa mais perto do Chocomint
            closest_x = max(table.rect.left, min(center.x, table.rect.right))
            closest_y = max(table.rect.top, min(center.y, table.rect.bottom))
            if center.distance_to((closest_x, closest_y)) <= self.settings.shock_radius:
                self.stats.gave_shock = True

    def is_over(self):
        return gf.game_over(self.stats)

    # ---------- desenho ----------
    def draw(self):
        self.screen.fill(self.settings.bg_color)
        for table in self.tables:
            table.draw()
        for food in self.foods:
            food.draw()
        self.counter.draw()
        self.chocomint.draw()
        self.hud.draw(self.stats, self.chocomint, self.sabotage)
