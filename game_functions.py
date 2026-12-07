import random

def game_over(stats):
    """Verifica se o jogo acabou: choque, tempo ou clientes demais indo embora."""
    if stats.gave_shock:
        return True
    if stats.time_left <= 0:
        return True
    if stats.lives <= 0:
        return True
    return False

def game_over_reason(stats):
    """Retorna a razão pela qual o jogo acabou (texto, código).

    O código também é o nome da imagem de fundo da tela de game over:
    sprites/gameover/<código>.png
    """
    # motivos para dar game over:
    # eletrificou alguém
    # tempo acabou
    # perdeu todas as vidas (clientes foram embora)
    if stats.gave_shock:
        return "Eletrizou alguém", "gave_someone_a_shock"
    if stats.time_left <= 0:
        return "Perdeu o tempo", "runned_out_of_time"
    if stats.lives <= 0:
        return "Muitos clientes foram embora", "too_many_wrong_orders"
    return None, None

def game_over_mocking_you(stats):
    """Retorna uma mensagem de game over aleatória."""
    reasons = {
        "gave_someone_a_shock": [
            "Você já pensou em ser mais calmo?",
            "Os outros não tem culpa pelas suas emoções. Se controle melhor.",
            "Respira, inspira, respira, inspira..."
        ],
        "runned_out_of_time": [ #TODO: você sempre perde.
            "Se você fosse mais organizado, teria terminado a tempo.",
            "*SNAP* *SNAP*! Você tem que ser mais rápido.",
            "Aqui somos mais que uma empresa, somos família. Você quer mesmo atrapalhar seus irmãos e irmãs?",
            "Já pensou em ser mais eficiente?"
        ],
        "too_many_wrong_orders": [
            "É para isso que serve a MEMÓRIA. Não sei se você ainda aprendeu isso.",
            "Talvez seja interessante ver se você tem dislexia. Sabia que 10% das pessoas do mundo possuem?",
            "Incrível como todo mundo consegue entregar no prazo, menos você.",
            "Ei, ei, tá me escutando? Alô... ei...?",
        ]
    }
    real_motive, in_game_motive = game_over_reason(stats)
    if in_game_motive in reasons:
        mocking_phrase = random.choice(reasons[in_game_motive])
        return real_motive, mocking_phrase
    return "Game Over!", "Tente novamente."
