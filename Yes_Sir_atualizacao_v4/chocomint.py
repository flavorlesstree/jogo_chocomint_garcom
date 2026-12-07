import pygame
from pygame.sprite import Sprite
from tray import Tray
from chocomint_sprites import ChocomintSprites
class Chocomint(Sprite):
    def __init__(self, screen, settings, tray=None):
        super().__init__()
        self.screen = screen
        self.settings = settings
        self.screen_rect = screen.get_rect()
        self.held_tray = tray 
        self.throw_timer = 0.0

        # desenho do Chocomint (camadas de 64x64 montadas em chocomint_sprites.py)
        self.sprites = ChocomintSprites()
        self.facing = "front"      # pra onde está olhando: "front", "back", "left" ou "right"
        self.frame_index = 0       # qual quadro da animação está na tela
        self.frame_timer = 0.0
        self.is_moving = False

        # self.rect é a área de COLISÃO (50x50); o desenho é 64x64 e fica centralizado nela
        self.rect = pygame.Rect(0, 0, 50, 50)
        self.rect.center = self.screen_rect.center

        # posição exata com float para movimento suave
        self.pos = pygame.math.Vector2(self.rect.center)
        self.vel = pygame.math.Vector2(0, 0)

        # Estados do Chocomint  
        self.status_skates_active = False  # Patins / rodinhas. 
        self.stress = 0
        self.status_is_shocking = False
        self.shock_timer = 0.0
        self.hit_timer = 0.0  # Tempo piscando e atordoado após bater
        
        #Estados em relação a comida
        self.status_is_holding_food = False  # Se o Chocomint está segurando comida
        self.held_food = tray.foods if tray else []  # lista de comidas que ele está segurando
        self.facing_dir = pygame.math.Vector2(1, 0)  # Última direção que ele andou
        self.notes = {}

        self.tables_pending = set()

        # cada mesa recebe um id nas anotações (de 1 até total_tables)
        for each_table_id in range(1, self.settings.total_tables + 1):
            self.notes[each_table_id] = []

    def trigger_shock(self):
        self.status_is_shocking = True
        self.shock_timer = self.settings.shock_duration 
        self.stress = 0

    def update(self, dt, tables, counter, foods=None):
        # Desconta o tempo do pisca-pisca
        if self.hit_timer > 0:
            self.hit_timer -= dt
        if self.throw_timer > 0: #se estiver ativo, fica diminuindo
            self.throw_timer -= dt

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
            if keys[pygame.K_SPACE] and self.status_is_holding_food is True:
                self.throw_food(foods)
        if input_dir.length() > 0:
            input_dir = input_dir.normalize()
            self.facing_dir = input_dir
            # escolhe o lado do desenho (na diagonal, vale cima/baixo)
            if abs(input_dir.x) > abs(input_dir.y):
                self.facing = "right" if input_dir.x > 0 else "left"
            else:
                self.facing = "front" if input_dir.y > 0 else "back"

        # A VELOCIDADE ---- movimento normal vs. Patins (inércia/deslize), tipo de velocidade utilizada.
        if self.hit_timer > 0:
            #se acabou de bater e de patins.
            self.vel = self.vel.lerp(pygame.math.Vector2(0, 0), 5.0 * dt)
        elif not self.status_skates_active: #se não estava de patins
            self.vel = input_dir * self.settings.speed * 60 
        else:
            # se estava com patins, não bateu em nada. em resumo, como funciona a velocidade normalmente.
            target_vel = input_dir * (self.settings.speed_multiplier * self.settings.speed) * 60
            self.vel = self.vel.lerp(target_vel, 4.0 * dt) # progressivamente vai diminuindo em vez de ser instantâneo, dando a sensação de estar deslizando.

        hit_x = False
        hit_y = False

        # move no X primeiro e já checa se bateu na tela ou nas mesas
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
            if self.status_skates_active and self.vel.length() > 200 and self.hit_timer <= 0: #e estava de patins
                self.change_stress(30)  # aumenta o estresse.
                self.hit_timer = 0.5  # fica 0.5s piscando e quicando para trás
                if hit_x:
                    self.vel.x = -self.vel.x * 0.7  # vai para trás, ao contrário de qual caminho estava indo.
                if hit_y:
                    self.vel.y = -self.vel.y * 0.7  # mesma coisa, só q pra y.
            else:
                if hit_x: #se não, só para o movimento no eixo que bateu, sem quicar.
                    self.vel.x = 0
                if hit_y:
                    self.vel.y = 0

        #ativar ele dar choque.       
        if self.stress >= self.settings.max_stress:
            self.trigger_shock()

        # temporizador visual do choque
        if self.status_is_shocking:
            self.shock_timer -= dt
            if self.shock_timer <= 0:
                self.status_is_shocking = False

        #se existir a bandeja.
        if self.held_tray: 
            self.held_tray.update_position(self.rect.center)

        self.update_animation(dt)

    def update_animation(self, dt):
        """Troca o quadro do desenho de tempos em tempos, só enquanto ele está andando."""
        self.is_moving = self.vel.length() > 30
        if self.is_moving:
            frame_time = 0.09 if self.status_skates_active else 0.15  # patins: pernas mais rápidas
            self.frame_timer += dt
            if self.frame_timer >= frame_time:
                self.frame_timer = 0.0
                self.frame_index = (self.frame_index + 1) % 60
        else:
            self.frame_index = 0
            self.frame_timer = 0.0
        
    def draw(self):
        # desenha área do choque se estiver descarregando
        if self.status_is_shocking:
            pygame.draw.circle(self.screen, (255, 255, 100), self.rect.center, self.settings.shock_radius, 4)

        # se estiver no tempo de batida, pula o desenho em frames alternados para piscar
        if self.hit_timer > 0 and int(self.hit_timer * 15) % 2 == 0:
            return

        image = self.sprites.get(self.facing, self.status_skates_active, self.is_moving,
                                 self.held_tray is not None, self.frame_index)
        self.screen.blit(image, image.get_rect(center=self.rect.center))

    def throw_food(self, foods):
        """Arremessa a última comida da bandeja na direção em que o Chocomint está olhando, checando se ."""
        if (self.held_tray is not None and len(self.held_tray.foods) > 0 and self.hit_timer <= 0 and self.throw_timer <= 0):
            self.throw_timer = self.settings.throw_delay 
            food_to_throw = self.held_tray.foods.pop() #sai
            food_to_throw.pos = pygame.math.Vector2(self.rect.center) # coloca o prato no centro dele e aponta para a direção em que ele está virado
            food_to_throw.rect.center = self.rect.center
            food_to_throw.direction = self.facing_dir.copy()
            # adiciona a comida no Group do jogo para ela começar a voar
            foods.add(food_to_throw)
            # se a bandeja esvaziou depois desse arremesso, guarda/limpa a bandeja
            if len(self.held_tray.foods) == 0:
                self.held_tray = None
                self.status_is_holding_food = False
            #TODO: quando a mesa receber a comida, limpa as notas dela com o clear_notes_from_singular_table. Senão, no próximo pedido da mesma mesa, o antigo vai junto pra cozinha.

    def pick_up_food(self, counter):
        """Pega a comida pronta do balcão até a bandeja encher."""
        if not self.rect.colliderect(counter.interact_rect):
            return
        for table_id, foods in counter.ready_food.items():
            while foods:  # enquanto essa mesa tiver prato pronto
                if self.held_tray is None:
                    self.held_tray = Tray(self.rect.center)
                if not self.held_tray.add_food(foods[0]): #se não deu pra botar.
                    return  # bandeja cheia, o resto fica no balcão
                foods.pop(0)  # só tira do balcão o que coube
                self.status_is_holding_food = True

    def take_orders(self, table):
        """Anota o pedido da mesa no bloquinho e muda o status dela para aguardando comida."""
        if self.rect.colliderect(table.interact_rect) and table.status == "wants_to_order":
            individual_note = table.get_order()
            self.notes[table.real_id].extend(individual_note)
            table.status = "waiting_for_food" #tenho q trocar isso depois.
            self.tables_pending.add(table.real_id)

    def give_orders_all(self, counter):
        """Entrega todos os pedidos para a boqueta de uma vez."""
        if len(self.tables_pending) > 0 and self.rect.colliderect(counter.interact_rect):
            for table_id in self.tables_pending:
                what_foods = self.notes[table_id]
                counter.ordered_food[table_id].extend(what_foods)
            self.tables_pending.clear()
            #self.clear_notes_from_all_tables()
    def clear_notes_from_singular_table(self, table):
        """Limpa as anotações de uma mesa específica."""
        if table.real_id in self.notes:
            self.notes[table.real_id] = []
    def clear_notes_from_all_tables(self):
        """Limpa as anotações de todas as mesas."""
        for table_id in self.notes:
            if len(self.notes[table_id]) > 0:
                self.notes[table_id] = []
    def change_stress(self, amount):
        self.stress = min(self.settings.max_stress, max(0, self.stress + amount))
    def interact(self, tables, counter):
        """Anota os pedidos das mesas e entrega à cozinha."""
        if self.hit_timer > 0:    # atordoado não age
            return
        for table in tables:
            self.take_orders(table)
        self.give_orders_all(counter)
                