class GameStats:
    """Guarda os números da partida (pontos, vidas, tempo) e em que tela o jogo está."""

    def __init__(self, settings):
        self.settings = settings
        self.game_active = True   # False = fecha o programa
        self.state = "menu"       # "menu", "playing" ou "game_over"
        self.level = 1
        self.high_score = 0
        self.reset_stats()

    def reset_stats(self):
        """Zera o que muda a cada partida (o recorde fica)."""
        self.score = 0
        self.lives = self.settings.max_lives
        self.time_left = self.settings.game_duration
        self.gave_shock = False
        self.delivered_orders = 0

    def update_high_score(self):
        if self.score > self.high_score:
            self.high_score = self.score
