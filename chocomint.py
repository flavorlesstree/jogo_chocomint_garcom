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

    def update(self, dt, tables):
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

        # A VELOCIDADE ---- movimento normal vs. Patins (inércia/deslize), tipo de velocidade utilizada.
        if self.hit_timer > 0:
            #se acabou de bater e de patins.
            self.vel = self.vel.lerp(pygame.math.Vector2(0, 0), 5.0 * dt)
        elif not self.skates_active:
            self.vel = input_dir * self.settings.speed * 60 #se não estava de patins
        else:
            # se estava com patins, não bateu em nada. em resumo, como funciona a velocidade normalmente.
            target_vel = input_dir * (self.settings.speed_multiplier * self.settings.speed) * 60
            self.vel = self.vel.lerp(target_vel, 4.0 * dt) # progressivamente vai diminuindo em vez de ser instantâneo, dando a sensação de estar deslizando.

        hit_x = False
        hit_y = False

        # Move no X primeiro e já checa se bateu na tela ou nas mesas
        self.pos.x += self.vel.x * dt
        self.rect.centerx = round(self.pos.x) #caso fique em um valor quebrado, pelo menos desse jeito é renderizado kkkk

        #-----EM CASO DE BATER NA TELA (eixo x).
        if self.rect.left < 0: #se bateu na parede da esquerda.
            self.rect.left = 0
            hit_x = True
        elif self.rect.right > self.screen_rect.right: #se bateu na parede da direita
            self.rect.right = self.screen_rect.right #se tentou atravessar, ele só é deixado no limite.
            hit_x = True

        #---EM CASO DE BATER NA MESA (EIXO X)
        for table in tables: #se bateu na lateral de alguma mesa
            if self.rect.colliderect(table.rect):
                if self.vel.x > 0:
                    self.rect.right = table.rect.left
                elif self.vel.x < 0:
                    self.rect.left = table.rect.right
                hit_x = True

        # Move no Y agora e já checa se bateu na tela ou nas mesas
        self.pos.y += self.vel.y * dt
        self.rect.centery = round(self.pos.y)

        #-----EM CASO DE BATER NA TELA (y)
        if self.rect.top < 0: #se bateu no topo.
            self.rect.top = 0 #se tentou atravessar, ele só é deixado no limite.
            hit_y = True
        elif self.rect.bottom > self.screen_rect.bottom:
            self.rect.bottom = self.screen_rect.bottom
            hit_y = True

        #---EM CASO DE BATER NA MESA (EIXO Y)
        for table in tables: #se bateu em cima ou embaixo de alguma mesa
            if self.rect.colliderect(table.rect):
                if self.vel.y > 0: #se estiver descendo
                    self.rect.bottom = table.rect.top #os pézinhos dele batem em cima da mesa. então, para não sobrepor, o pé dele fica no limite em cima da mesa.
                elif self.vel.y < 0: #se estiver subindo
                    self.rect.top = table.rect.bottom #a cabeça dele dele batem embaixo da mesa, 
                hit_y = True

        if hit_x or hit_y: #se acabou batendo...
            self.pos = pygame.math.Vector2(self.rect.center) # sincroniza a posição real com o rect travado na parede/mesa
            if self.skates_active and self.vel.length() > 200 and self.hit_timer <= 0: #e estava de patins
                self.stress += 30  # aumenta o estresse.
                self.hit_timer = 0.5  # fica 0.5s piscando e quicando para trás
                if hit_x:
                    self.vel.x = -self.vel.x * 0.7  # Quica no eixo horizontal
                if hit_y:
                    self.vel.y = -self.vel.y * 0.7  # Quica no eixo vertical
            else:
                if hit_x: #se não, só para o movimento no eixo que bateu, sem quicar.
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

    def draw(self):
        # desenha área do choque se estiver descarregando
        if self.is_shocking:
            pygame.draw.circle(self.screen, (255, 255, 100), self.rect.center, self.settings.shock_radius, 4)

        # se estiver no tempo de batida, pula o desenho em frames alternados para piscar
        if self.hit_timer > 0 and int(self.hit_timer * 15) % 2 == 0:
            return

        # Muda a cor se estiver de patins (ciano brilhante) ou normal (azul)
        color = (0, 220, 255) if self.skates_active else (70, 130, 230)
        self.image.fill((0, 0, 0, 0))
        pygame.draw.rect(self.image, color, (0, 0, 50, 50), border_radius=12)
        self.screen.blit(self.image, self.rect)