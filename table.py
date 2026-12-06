import pygame
import random
from pygame.sprite import Sprite

class Table(Sprite):
    """Representa uma mesa do restaurante que faz pedidos."""
    def __init__(self, screen, settings, real_id, x, y, people_count=2):
        super().__init__()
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
        #TODO: atualmente, o empty, e o wants_to_order, eating são os únicos implementados. o waiting_for_food e o done ainda não.
        self.status = "empty"

        # Cada item dessa lista é a lista de comidas de uma pessoa na mesa: ex: [['X'], ['Y', 'Z']]
        self.order = []
        self.font = pygame.font.SysFont(None, 28)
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

    def get_order(self):
        """Retorna o pedido que vai para o bloquinho."""
        return self.order

    def clear_order(self):
        """Limpa o pedido depois que TODOS foram entregue."""
        self.order = []
        self.has_order = False
        self.status = "eating"

    def draw(self):
        """Desenha a mesa e o número dela na tela."""
        self.screen.blit(self.image, self.rect)
        # Desenha o número da mesa ("Mesa 1", etc.)
        label = self.font.render(f"Mesa {self.real_id}", True, (255, 255, 255))
        label_rect = label.get_rect(center=self.rect.center)
        self.screen.blit(label, label_rect)

        # Se tiver pedido ativo, desenha um aviso ("!") em cima da mesa
        if self.has_order:
            alert = self.font.render("!", True, (220, 40, 40))
            self.screen.blit(alert, (self.rect.right - 20, self.rect.top + 8))
        #TODO: a cada partida, a ordem das mesas troca. então, você não pode decorar apenas sobre onde elas estão. ble.