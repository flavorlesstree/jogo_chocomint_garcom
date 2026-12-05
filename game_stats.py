class GameStats:
    def __init__(self, settings):
        self.reset_stats(settings)
        self.game_active = True
        self.level = 1
        self.score = 0
        self.high_score = 0

    def reset_stats(self, settings):
        """Initialize statistics that can change during the game."""
        self.stress = 0
        self.gave_shock = False
        self.missed_orders = 0