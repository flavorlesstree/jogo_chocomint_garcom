import pygame
import random
from pygame.sprite import Sprite
from assets import load_image

class Table(Sprite):
    """Representa uma mesa do restaurante que faz pedidos."""
    def __init__(self, screen, settings, real_id, x, y, people_count=2, sabotage=None):
        super().__init__()
        self.sabotage = sabotage  # quem decide que número mostrar na placa (None = sem sabotagem)
        self.screen = screen
        self.settings = settings
        self.real_id = real_id
        self.people_count = people_count

        #TODO: Visual placeholder da mesa (retângulo marrom claro de 140x90)
        #TODO: Depois você troca por: self.image = pygame.image.load('images/mesa.png')
        self.image = pygame.Surface((140, 90))
        self.image.fill((190, 140, 90))
        pygame.draw.rect(self.image, (110, 75, 45), (0, 0, 140, 90), 4)

        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

        # área um pouco maior em volta da mesa para o Chocomint conseguir interagir sem precisar entrar dentro dela
        self.interact_rect = self.rect.inflate(40, 40)

        #TODO: é uma ideia... mas, fazer com que cada cliente possa pedir mais de uma comida. então, o prato se ajusta para quantas comidas foram pedidas.
        self.has_order = False
        #estados possíveis: "empty", "wants_to_order", "waiting_for_food", "eating", "done"
        #TODO:
        self.status = "empty"

        self.order = []
        self.font = pygame.font.SysFont(None, 28)
        self.client_image = load_image("spr_cliente.png", (34, 34), fallback_color=(240, 190, 150))
        self.patience_timer = 0.0  # quanto tempo o cliente já esperou
        self.eat_timer = 0.0       # quanto tempo já está comendo

    def update(self, dt):
        """Conta a paciência de quem espera e o tempo de quem come.

        Devolve "left" quando o cliente cansa de esperar e vai embora.
        """
        if self.status in ("wants_to_order", "waiting_for_food"):
            self.patience_timer += dt
            if self.patience_timer >= self.settings.patience_time:
                self.reset()
                return "left"
        elif self.status == "eating":
            self.eat_timer += dt
            if self.eat_timer >= self.settings.eat_time:
                self.reset()  # terminou de comer: a mesa fica livre pra pedir de novo
        return None

    def reset(self):
        """Deixa a mesa vazia e pronta pra um novo pedido."""
        self.order = []
        self.has_order = False
        self.status = "empty"
        self.patience_timer = 0.0
        self.eat_timer = 0.0

    def receive_food(self, food): #
        """Apenas checa se a comida ATUAL está certa"""
        #if self.status != "waiting_for_food":
            #return "wrong"  --para eventuais níveis mais difiíceis.
        for each_order in self.order:
            if food.food_type in each_order and self.status == "waiting_for_food":
                each_order.remove(food.food_type)
                if all(not item for item in self.order):
                    self.clear_order()
                return "correct" 
        return "wrong" #deve ser mostrado de alguma forma q n sumiu do nada, só ficou errado.
    
    def generate_order(self, food_wanted=1):
        """Cria ou adiciona novos pedidos para cada pessoa da mesa sem sobrescrever."""
        #TODO: ideia, novamente, mas fazer com que tenha tipo, várias variações. talvez até tipo, tipos diferentes de comidas dependendo do dia? talvez fazer no futuro.
        #TODO: botar pizza no futuro, E se for pizza, fazer com que se ajuste ao quanto de pessoas está na mesa, e ser entregue no meio dela.
        menu = self.settings.diner_menu

        # garante que existe uma lista vazia para cada pessoa sentada na mesa
        while len(self.order) < self.people_count:
            self.order.append([])

        # para cada pessoa na mesa, adiciona 'food_wanted' comidas novas sem repetir
        for person_orders in self.order:
            for i in range(food_wanted):
                # se a pessoa já pediu tudo o que existe no cardápio, para de sortear para ela
                if len(person_orders) >= len(menu):
                    break
                chosen_food = random.choice(menu)
                while chosen_food in person_orders:
                    chosen_food = random.choice(menu)
                person_orders.append(chosen_food)

        #TODO: tbm fazer com que, dependendo do nível, o pedido seja mais ou menos complexo. tipo, no nível 1, só pedir 1 comida. no nível 2, pedir 2 comidas. no nível 3, pedir 3 comidas. e assim por diante.
        #TODO: trocar na GUI tbm. se tiver pedido falso. botar um debug mode tbm.
        self.has_order = True
        self.status = "wants_to_order"
        self.patience_timer = 0.0

    def get_order(self):
        """Retorna o pedido que vai para o bloquinho."""
        return self.order

    def clear_order(self):
        """Limpa o pedido depois que TODOS foram entregue."""
        self.order = []
        self.has_order = False
        self.status = "eating"
        self.eat_timer = 0.0

    def draw(self):
        """Desenha a mesa, os clientes, o número dela e a barra de paciência."""
        self.screen.blit(self.image, self.rect)

        # os clientes sentados (só aparecem se a mesa não estiver vazia)
        if self.status != "empty":
            for i in range(self.people_count):
                x = self.rect.left + 24 + i * (self.rect.width - 48) // max(1, self.people_count - 1)
                self.screen.blit(self.client_image, self.client_image.get_rect(center=(x, self.rect.top + 24)))

        # Desenha o número da mesa ("Mesa 1", etc.)
        # a placa pergunta pra sabotagem qual número mostrar; o real_id (usado nas regras) nunca muda
        shown_number = self.sabotage.sign_number(self.real_id) if self.sabotage else self.real_id
        color = (255, 255, 255)
        if self.sabotage and self.sabotage.sign_flash > 0 and int(self.sabotage.sign_flash * 8) % 2 == 0:
            color = (255, 90, 90)  # pisca em vermelho quando as placas trocam
        label = self.font.render(f"Mesa {shown_number}", True, color)
        label_rect = label.get_rect(center=(self.rect.centerx, self.rect.centery + 16))
        self.screen.blit(label, label_rect)

        # Se tiver pedido ativo, desenha um aviso ("!") em cima da mesa
        if self.has_order:
            alert = self.font.render("!", True, (220, 40, 40))
            self.screen.blit(alert, alert.get_rect(center=(self.rect.centerx, self.rect.top - 14)))

        # barra de paciência embaixo da mesa: verde -> amarelo -> vermelho
        if self.status in ("wants_to_order", "waiting_for_food"):
            ratio = max(0.0, 1 - self.patience_timer / self.settings.patience_time)
            bar = pygame.Rect(self.rect.left, self.rect.bottom + 6, self.rect.width, 8)
            pygame.draw.rect(self.screen, (210, 210, 210), bar, border_radius=4)
            color = (90, 190, 90) if ratio > 0.5 else (230, 180, 40) if ratio > 0.25 else (220, 50, 50)
            fill = pygame.Rect(bar.x, bar.y, int(bar.width * ratio), bar.height)
            pygame.draw.rect(self.screen, color, fill, border_radius=4)
        #TODO: a cada partida, a ordem das mesas troca. então, você não pode decorar apenas sobre onde elas estão. ble.
