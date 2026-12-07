import random


class OrderSpawner:
    """Faz as mesas pedirem sozinhas, de tempos em tempos."""

    def __init__(self, settings):
        self.settings = settings
        self.timer = 1.0  # o primeiro pedido chega logo no começo

    def update(self, dt, tables):
        self.timer -= dt
        if self.timer > 0:
            return

        # sorteia quando vai ser o próximo pedido (um pouco aleatório, pra não ficar mecânico)
        self.timer = self.settings.order_interval * random.uniform(0.7, 1.3)

        # só conta como "ativa" a mesa que ainda está esperando algo
        active = [t for t in tables if t.status in ("wants_to_order", "waiting_for_food")]
        if len(active) >= self.settings.maximum_active_tables:
            return

        free = [t for t in tables if t.status == "empty"]
        if free:
            random.choice(free).generate_order()
