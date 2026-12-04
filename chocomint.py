import pygame
from pygame import Sprite

class Chocomint(Sprite):
    def __init__(self, screen, settings):
        super().__init__()
        self.screen = screen
        self.settings = settings
        self.screen_rect = screen.get_rect()
    
        # placeholder visual (quadrado azul água-viva de 50x50)
        self.rect = pygame.Rect(0, 0, 50, 50)
        self.rect.center = self.screen_rect.center

        # posição exata com float para movimento suave
        self.pos = pygame.math.Vector2(self.rect.center)
        self.vel = pygame.math.Vector2(0, 0)

        # Estados do Chocomint
        self.skates_active = False  # Patins / rodinhas
        self.stress = 0.0
        self.is_shocking = False
        self.shock_timer = 0.0
    def trigger_shock(self):
        self.is_shocking = True
        self.shock_timer = self.settings.shock_duration 
        self.stress = 0

    def update(self, dt):
        #o vector 2 serve para evitar o problema da diagonal ficar mais rápida por causa de pitágoras, além de já ter distância pronta
        keys = pygame.key.get_pressed()
        input_dir = pygame.math.Vector2(0, 0) 
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            input_dir.y -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            input_dir.y += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            input_dir.x -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            input_dir.x += 1

        if input_dir.length() > 0:
            input_dir = input_dir.normalize()

        # movimento normal vs. Patins (inércia/deslize), tipo de velocidade utilizada.
        if not self.skates_active:
            self.vel = input_dir * self.settings.speed * 60 
        else:
            # com patins: acelera mais rápido, mas desliza se soltar a tecla
            target_vel = input_dir * (self.settings.speed_multiplier * self.settings.speed) * 60
            self.vel = self.vel.lerp(target_vel, 4.0 * dt) # progressivamente vai diminuindo em vez de ser instantâneo, dando a sensação de estar deslizando.

        self.pos += self.vel * dt #agora sim é alterado a posição.
        self.rect.center = (round(self.pos.x), round(self.pos.y)) #caso fique em um valor quebrado, pelo menos desse jeito é renderizado kkkk

        # manter dentro da tela, é punido se bater na parede de patins!
        hit_wall = False
        if self.rect.left < 0:
            self.rect.left = 0
            hit_wall = True
        elif self.rect.right > self.screen_rect.right:
            self.rect.right = self.screen_rect.right
            hit_wall = True
        if self.rect.top < 0:
            self.rect.top = 0
            hit_wall = True
        elif self.rect.bottom > self.screen_rect.bottom:
            self.rect.bottom = self.screen_rect.bottom
            hit_wall = True
        if hit_wall:
            self.pos = pygame.math.Vector2(self.rect.center) #?
            if self.skates_active and self.vel.length() > 200:
                self.stress += 30  # Bateu de cara na parede!
                self.vel = pygame.math.Vector2(0, 0)
            else:
                self.stress += 15  # Bateu de cara na parede!

        #ativar ele dar choque.       
        if self.stress >= self.settings.max_stress:
            self.trigger_shock()

        # temporizador visual do choque
        if self.is_shocking:
            self.shock_timer -= dt
            if self.shock_timer <= 0:
                self.is_shocking = False

    def draw(self):
        # Desenha área do choque se estiver descarregando
        if self.is_shocking:
            pygame.draw.circle(self.screen, (255, 255, 100), self.rect.center, 150, 4)

        # Muda a cor se estiver de patins (ciano brilhante) ou normal (azul)
        color = (0, 220, 255) if self.skates_active else (70, 130, 230)
        pygame.draw.rect(self.screen, color, self.rect, border_radius=12)