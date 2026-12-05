import pygame
import random
from pygame.sprite import Sprite
class Table(Sprite):
    """Representa uma mesa do restaurante que faz pedidos."""

    def __init__(self, screen, settings, real_id, x, y, sabotage_fake_id=False, sabotage_fake_order=False): #sabotage vai ser importado externamente
        super().__init__()
        self.screen = screen
        self.settings = settings
        self.real_id = real_id
        #TODO: Visual placeholder da mesa (retângulo marrom claro de 140x90)
        #TODO: Depois você troca por: self.image = pygame.image.load('images/mesa.png')
        self.image = pygame.Surface((140, 90))
        self.image.fill((190, 140, 90))
        pygame.draw.rect(self.image, (110, 75, 45), (0, 0, 140, 90), 4)

        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y) 

        # Área um pouco maior em volta da mesa para o Chocomint conseguir interagir sem precisar entrar dentro dela
        self.interact_rect = self.rect.inflate(40, 40)
        self.sabotage_fake_id = sabotage_fake_id
        self.sabotage_fake_order = sabotage_fake_order

        #TODO: é uma ideia... mas, fazer com que cada cliente possa pedir mais de uma comida. então, o prato se ajusta para quantas comidas foram pedidas.
        self.has_order = False
        #estaos possíveis: "empty", "wants_to_order", "waiting_for_food", "eating", "done"
        #TODO: atualmente, o empty, e o wants_to_order, eating são os únicos implementados. o waiting_for_food e o done ainda não.
        self.status = "empty"
        self.order = []
        self.font = pygame.font.SysFont(None, 28)

    def generate_order(self):
        """Cria um novo pedido aleatório de 1 a 5 itens."""
        #TODO: ideia, novamente, mas fazer com que tenha tipo, várias variações. talvez até tipo, tipos diferentes de comidas dependendo do dia? talvez fazer no futuro.
        menu = ["Hambúrguer", "Batata Frita", "Refrigerante", "Panqueca", "Omelete"] #TODO: botar pizza no futuro, E se for pizza, fazer com que se ajuste ao quanto de pessoas está na mesa, e ser entregue no meio dela.
        amount = random.randint(1, 5)
        self.real_order = random.choices(menu, k=amount)
        if self.sabotage_fake_order:
            # se a sabotagem "fake" estiver ativa, substitua um item do pedido por um item aleatório do menu
            fake_order = random.choice(menu)
            if fake_order in self.real_order:
                # garante que o item falso não seja o mesmo que já está no pedido
                while fake_order in self.real_order:
                    fake_order = random.choice(menu)
            fake_index = random.randint(0, amount)
            self.order[fake_index] = fake_order
        #TODO: tbm fazer com que, dependendo do nível, o pedido seja mais ou menos complexo. tipo, no nível 1, só pedir 1 comida. no nível 2, pedir 2 comidas. no nível 3, pedir 3 comidas. e assim por diante.
        #TODO: trocar na GUI tbm. se tiver pedido falso. botar um debug mode tbm.
        self.has_order = True
        self.status = "wants_to_order"

    def clear_order(self):
        """Limpa o pedido depois que foi entregue."""
        self.order = []
        self.has_order = False
        self.status = "eating"

    def blitme(self):
        """Desenha a mesa e o número dela na tela."""
        self.screen.blit(self.image, self.rect)
        # Desenha o número da mesa ("Mesa 1", etc.)
        if self.sabotage_fake_id:
            fake_id = random.randint(1, 4)  # Gera um número aleatório entre 1 e 4
            if fake_id == self.real_id:
                # Garante que o número falso não seja o mesmo que o real
                while fake_id == self.real_id:
                    fake_id = random.randint(1, 4)
            label = self.font.render(f"Mesa {self.fake_id}", True, (255, 255, 255))
        else:
            label = self.font.render(f"Mesa {self.real_id}", True, (255, 255, 255))
        label_rect = label.get_rect(center=self.rect.center)
        self.screen.blit(label, label_rect)

        # Se tiver pedido ativo, desenha um aviso ("!") em cima da mesa
        if self.has_order:
            alert = self.font.render("!", True, (220, 40, 40))
            self.screen.blit(alert, (self.rect.right - 20, self.rect.top + 8))
        #TODO: a cada partida, a ordem das mesas troca. então, você não pode decorar apenas sobre onde elas estão.