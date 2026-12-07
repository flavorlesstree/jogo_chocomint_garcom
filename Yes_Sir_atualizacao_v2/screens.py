import pygame
import game_functions as gf
from assets import image_exists, load_image
from button import Button


def wrap_text(font, text, max_width):
    """Quebra um texto longo em várias linhas que cabem na largura dada."""
    lines = []
    current = ""
    for word in text.split():
        test = (current + " " + word).strip()
        if font.size(test)[0] <= max_width:
            current = test
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


class MenuScreen:
    """Tela inicial: título e botões Jogar / Sair."""

    def __init__(self, screen, settings):
        self.screen = screen
        self.settings = settings
        center_x = settings.screen_width // 2
        self.title_font = pygame.font.Font(None, 150)
        self.subtitle_font = pygame.font.Font(None, 48)
        self.help_font = pygame.font.Font(None, 28)
        self.play_button = Button("Jogar", (center_x, 430))
        self.quit_button = Button("Sair", (center_x, 520))

    def handle_event(self, event):
        """Devolve "play", "quit" ou None."""
        if self.play_button.is_clicked(event):
            return "play"
        if self.quit_button.is_clicked(event):
            return "quit"
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            return "play"
        return None

    def draw(self):
        center_x = self.settings.screen_width // 2
        self.screen.fill(self.settings.bg_color)

        title = self.title_font.render("Yes, Sir!", True, (70, 130, 230))
        self.screen.blit(title, title.get_rect(center=(center_x, 190)))
        subtitle = self.subtitle_font.render("Chocomint Simulator", True, (110, 110, 110))
        self.screen.blit(subtitle, subtitle.get_rect(center=(center_x, 280)))

        self.play_button.draw(self.screen)
        self.quit_button.draw(self.screen)

        controls = [
            "WASD / Setas: andar     Shift: ligar/desligar patins",
            "E: anotar pedido da mesa / entregar pedido na cozinha     F: pegar comida no balcão",
            "Espaço (segure): arremessar comida na direção em que você anda",
        ]
        for i, text in enumerate(controls):
            line = self.help_font.render(text, True, (90, 90, 90))
            self.screen.blit(line, line.get_rect(center=(center_x, 640 + i * 32)))


class GameOverScreen:
    """Tela de fim de jogo, com um fundo diferente para cada motivo.

    Para usar um desenho seu, salve a imagem com o nome do motivo em sprites/gameover/:
      gave_someone_a_shock.png, runned_out_of_time.png, too_many_wrong_orders.png
    Se a imagem não existir, usa uma cor de fundo.
    """
    BACKGROUND_COLORS = {
        "gave_someone_a_shock": (110, 95, 20),
        "runned_out_of_time": (30, 60, 110),
        "too_many_wrong_orders": (110, 35, 40),
    }

    def __init__(self, screen, settings):
        self.screen = screen
        self.settings = settings
        center_x = settings.screen_width // 2
        self.title_font = pygame.font.Font(None, 90)
        self.phrase_font = pygame.font.Font(None, 40)
        self.score_font = pygame.font.Font(None, 44)
        self.retry_button = Button("Jogar novamente", (center_x - 170, 660), size=(310, 64))
        self.menu_button = Button("Menu", (center_x + 170, 660), size=(310, 64))
        self.background = None
        self.background_color = (40, 40, 60)
        self.motive = ""
        self.phrase = ""
        self.score = 0
        self.high_score = 0

    def set_result(self, stats):
        """Chamada uma vez, quando o jogo acaba: descobre motivo, frase e fundo."""
        self.motive, self.phrase = gf.game_over_mocking_you(stats)
        code = gf.game_over_reason(stats)[1]
        self.score = stats.score
        self.high_score = stats.high_score
        self.background_color = self.BACKGROUND_COLORS.get(code, (40, 40, 60))
        self.background = None
        if code and image_exists("sprites", "gameover", code + ".png"):
            size = (self.settings.screen_width, self.settings.screen_height)
            self.background = load_image("gameover/" + code + ".png", size)

    def handle_event(self, event):
        """Devolve "retry", "menu" ou None."""
        if self.retry_button.is_clicked(event):
            return "retry"
        if self.menu_button.is_clicked(event):
            return "menu"
        return None

    def draw(self):
        width, height = self.settings.screen_width, self.settings.screen_height
        center_x = width // 2
        if self.background:
            self.screen.blit(self.background, (0, 0))
        else:
            self.screen.fill(self.background_color)

        # painel escuro e transparente atrás do texto, pra ele ler bem em qualquer fundo
        panel = pygame.Surface((860, 420), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 150))
        self.screen.blit(panel, panel.get_rect(center=(center_x, 360)))

        title = self.title_font.render(self.motive, True, (255, 255, 255))
        self.screen.blit(title, title.get_rect(center=(center_x, 215)))

        for i, line in enumerate(wrap_text(self.phrase_font, self.phrase, 780)):
            text = self.phrase_font.render(line, True, (235, 235, 235))
            self.screen.blit(text, text.get_rect(center=(center_x, 305 + i * 42)))

        score = self.score_font.render(
            f"Pontos: {self.score}     Recorde: {self.high_score}", True, (255, 220, 120))
        self.screen.blit(score, score.get_rect(center=(center_x, 490)))

        self.retry_button.draw(self.screen)
        self.menu_button.draw(self.screen)
