import random


class Sabotage:
    """As "mentiras" que o jogo conta ao jogador, de tempos em tempos.

    REGRA DE OURO: os dados de verdade (real_id da mesa, o pedido real, as anotações do
    Chocomint) NUNCA mudam. A sabotagem só muda o que a TELA MOSTRA. Quem desenha
    (a mesa e o HUD) pergunta pra cá "que número eu mostro?" / "que comida eu mostro?".
    Quando não tem sabotagem ativa, as perguntas devolvem o valor de verdade.
    A entrega sempre confere pelo real_id, então decorar a posição das mesas protege.

    Sabotagens:
      - signs: as placas das mesas trocam de número entre si
      - note_numbers: o número de cada mesa, no bloquinho, troca
      - note_food: uma comida do bloquinho aparece trocada por outra
    """

    def __init__(self, settings):
        self.settings = settings
        self.sign_numbers = {}   # {id_real: número mostrado na placa}
        self.note_numbers = {}   # {id_real: número mostrado no bloquinho}
        self.note_swaps = {}     # {id_real: (comida_verdadeira, comida_mostrada)}
        self.timer = settings.sabotage_first_delay
        self.sign_flash = 0.0    # tempo restante piscando (a "pista" pro jogador)
        self.note_flash = 0.0

    # ---------- o que a tela pergunta ----------
    def sign_number(self, real_id):
        return self.sign_numbers.get(real_id, real_id)

    def note_number(self, real_id):
        return self.note_numbers.get(real_id, real_id)

    def orders_in_note(self, real_id, orders):
        """Devolve o que mostrar no bloquinho: uma CÓPIA com a comida trocada, ou o original."""
        swap = self.note_swaps.get(real_id)
        if not swap:
            return orders
        real_food, shown_food = swap
        shown = [list(person) for person in orders]  # copia, pra não estragar o pedido de verdade
        for person in shown:
            if real_food in person:
                person[person.index(real_food)] = shown_food
                return shown
        return orders  # a comida original já não está no bloquinho

    # ---------- as sabotagens ----------
    def _shuffled(self, ids):
        """Embaralha os números sem repetir, e de modo que nenhuma mesa fique com o próprio."""
        ids = list(ids)
        shown = ids[:]
        for _ in range(30):
            random.shuffle(shown)
            if all(real != fake for real, fake in zip(ids, shown)):
                break
        return dict(zip(ids, shown))

    def shuffle_signs(self, ids):
        self.sign_numbers = self._shuffled(ids)
        self.sign_flash = self.settings.sabotage_flash

    def shuffle_note_numbers(self, ids):
        self.note_numbers = self._shuffled(ids)
        self.note_flash = self.settings.sabotage_flash

    def change_note_food(self, notes, menu):
        """Troca UMA comida das anotações por outra do cardápio. Devolve False se não tinha o que trocar."""
        candidates = [real_id for real_id, orders in notes.items() if any(orders)]
        if not candidates:
            return False
        real_id = random.choice(candidates)
        real_food = random.choice([food for person in notes[real_id] for food in person])
        shown_food = random.choice([food for food in menu if food != real_food])
        self.note_swaps[real_id] = (real_food, shown_food)
        self.note_flash = self.settings.sabotage_flash
        return True

    def clear(self):
        """Desliga todas as sabotagens."""
        self.sign_numbers.clear()
        self.note_numbers.clear()
        self.note_swaps.clear()

    # ---------- a cada frame ----------
    def update(self, dt, tables, chocomint):
        self.sign_flash = max(0.0, self.sign_flash - dt)
        self.note_flash = max(0.0, self.note_flash - dt)

        # se a mesa já recebeu tudo e o bloquinho dela esvaziou, a troca de comida some junto
        for real_id in list(self.note_swaps):
            if not any(chocomint.notes.get(real_id, [])):
                del self.note_swaps[real_id]

        if not self.settings.sabotage_enabled:
            return
        self.timer -= dt
        if self.timer > 0:
            return
        self.timer = self.settings.sabotage_interval * random.uniform(0.75, 1.25)

        ids = [table.real_id for table in tables]
        has_notes = any(any(orders) for orders in chocomint.notes.values())
        kinds = ["signs"]
        if has_notes:  # as do bloquinho só fazem sentido se tem alguma coisa anotada
            kinds += ["note_numbers", "note_food"]
        kind = random.choice(kinds)
        if kind == "signs":
            self.shuffle_signs(ids)
        elif kind == "note_numbers":
            self.shuffle_note_numbers(ids)
        else:
            self.change_note_food(chocomint.notes, self.settings.diner_menu)
