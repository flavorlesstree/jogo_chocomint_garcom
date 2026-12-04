import pygame
from pygame.sprite import Sprite

class Chocomint(Sprite):
    def __init__(self, screen, settings):
        super().__init__()
        self.screen = screen
        self.settings = settings
        self.screen_rect = screen.get_rect()
    
        # placeholder visual (quadrado azul água-viva de 50x50)
        self.image = pygame.Surface((50, 50), pygame.SRCALPHA)
        pygame.draw.rect(self.image, (70, 130, 230), (0, 0, 50, 50), border_radius=12)
        self.rect = self.image.get_rect()
        self.rect.center = self.screen_rect.center

        # posição exata com float para movimento suave
        self.pos = pygame.math.Vector2(self.rect.center)
        self.vel = pygame.math.Vector2(0, 0)

        # Estados do Chocomint
        self.skates_active = False  # Patins / rodinhas
        self.stress = 0.0
        self.is_shocking = False
        self.shock_timer = 0.0
        self.hit_timer = 0.0  # Tempo piscando e atordoado após bater

    def trigger_shock(self):
        self.is_shocking = True
        self.shock_timer = self.settings.shock_duration 
        self.stress = 0

    def update(self, dt):
        # Desconta o tempo do pisca-pisca
        if self.hit_timer > 0:
            self.hit_timer -= dt

        #o vector 2 serve para evitar o problema da diagonal ficar mais rápida por causa de pitágoras, além de já ter distância pronta
        keys = pygame.key.get_pressed()
        input_dir = pygame.math.Vector2(0, 0) 

        # Só aceita comandos do teclado se NÃO acabou de bater de cara na parede
        if self.hit_timer <= 0:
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
        if self.hit_timer > 0:
            # se acabou de bater, apenas desliza para trás perdendo força
            self.vel = self.vel.lerp(pygame.math.Vector2(0, 0), 5.0 * dt)
        elif not self.skates_active:
            self.vel = input_dir * self.settings.speed * 60 
        else:
            # com patins: acelera mais rápido, mas desliza se soltar a tecla
            target_vel = input_dir * (self.settings.speed_multiplier * self.settings.speed) * 60
            self.vel = self.vel.lerp(target_vel, 4.0 * dt) # progressivamente vai diminuindo em vez de ser instantâneo, dando a sensação de estar deslizando.

        self.pos += self.vel * dt #agora sim é alterado a posição.
        self.rect.center = (round(self.pos.x), round(self.pos.y)) #caso fique em um valor quebrado, pelo menos desse jeito é renderizado kkkk

        # manter dentro da tela, é punido se bater na parede de patins
        hit_x = False
        hit_y = False

        if self.rect.left < 0:
            self.rect.left = 0
            hit_x = True
        elif self.rect.right > self.screen_rect.right:
            self.rect.right = self.screen_rect.right
            hit_x = True

        if self.rect.top < 0:
            self.rect.top = 0
            hit_y = True
        elif self.rect.bottom > self.screen_rect.bottom:
            self.rect.bottom = self.screen_rect.bottom
            hit_y = True

        if hit_x or hit_y:
            self.pos = pygame.math.Vector2(self.rect.center) # sincroniza a posição real com o rect travado na parede
            if self.skates_active and self.vel.length() > 200 and self.hit_timer <= 0:
                self.stress += 30  # Bateu de cara na parede!
                self.hit_timer = 0.5  # Fica 0.5s piscando e quicando para trás
                if hit_x:
                    self.vel.x = -self.vel.x * 0.7  # Quica no eixo horizontal
                if hit_y:
                    self.vel.y = -self.vel.y * 0.7  # Quica no eixo vertical
            else:
                if hit_x:
                    self.vel.x = 0
                if hit_y:
                    self.vel.y = 0

        #ativar ele dar choque.       
        if self.stress >= self.settings.max_stress:
            self.trigger_shock()

        # temporizador visual do choque
        if self.is_shocking:
            self.shock_timer -= dt
            if self.shock_timer <= 0:
                self.is_shocking = False
        #TODO: tbm fazer com que quando ele bater NO GERAL nas coisas, ele ganhe estresse. tipo bater em mesa, cliente, nos móveis.

    def draw(self):
        # Desenha área do choque se estiver descarregando
        if self.is_shocking:
            pygame.draw.circle(self.screen, (255, 255, 100), self.rect.center, self.settings.shock_radius, 4)

        # Se estiver no tempo de batida, pula o desenho em frames alternados para piscar
        if self.hit_timer > 0 and int(self.hit_timer * 15) % 2 == 0:
            return

        # Muda a cor se estiver de patins (ciano brilhante) ou normal (azul)
        color = (0, 220, 255) if self.skates_active else (70, 130, 230)
        self.image.fill((0, 0, 0, 0))
        pygame.draw.rect(self.image, color, (0, 0, 50, 50), border_radius=12)
        self.screen.blit(self.image, self.rect)