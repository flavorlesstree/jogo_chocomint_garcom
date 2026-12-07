class Settings:
    """Ideias de sabotação:
    -Na memória da tela, trocar os sprites de comida por outros aleatórios (shuffle)
    - Trocar a posição dos números das mesas (shuffle), ou seja, vc recebe o item da mesa 1, mas na tela está escrito mesa 2
    - Quando estiver de patins, o jogo por alguns segundos não te responde aos controles (freeze)
    - Aumenta a velocidade DO NADA (e você pode bater de cara com a parede)
    - Aumento do número de clientes do nada (rush hour)
    - Apaga alguns itens/Troca por outros (memory_wipe)
    - Borrar a tela (blur), quanto mais estressado fica (no geral)
    """
    def __init__(self):
        #TODO: fazer alterações na tela quando ele estiver estressado demais, tipo borrando a tela, ou invertendo controles, etc.
        #TODO: quando ele estiver em pós-estresse, ficar mais lento, com mais chance dos comandos não responderem.
        self.FPS = 60
        self.screen_width = 1200
        self.screen_height = 800
        self.bg_color = (240, 235, 225) # Um bege claro de piso de restaurante

        #chocomint em si
        self.speed = 5
        self.interact_distance = 70 #quanto de distância o chocomint consegue interagir com objetos
        self.speed_multiplier = 1.8 #quanto mais rápido o chocomint vai com patins
        self.throw_delay = 0.3

        #estresse, choque
        self.max_stress = 100
        self.stress_passive_rate = 2.0  # quanto sobe por segundo só de existir
        self.stress_wrong_food = 30     # penalidade por entregar prato errado
        self.stress_relief_food = 20    # quanto alivia ao acertar o pedido
        self.shock_radius = 150         # tamanho da área do choque
        self.shock_duration = 5       # tempo (em segundos) que o choque fica ativo
        self.hit_timer = 0.0  # Tempo piscando após bater


        self.game_duration = 90         # duração do jogo em segundos
        self.max_missed_orders = 4      # (não usado mais: agora o fim é por vidas)

        # partida
        self.max_lives = 3              # vidas: perde uma quando um cliente cansa de esperar e vai embora
        self.patience_time = 45         # quanto tempo (s) um cliente aguenta esperar
        self.eat_time = 4               # quanto tempo (s) a mesa fica comendo antes de liberar
        self.order_interval = 8         # tempo médio (s) entre um pedido novo e outro
        self.score_per_food = 10        # pontos por prato certo
        self.score_per_order = 20       # pontos extras por completar o pedido da mesa
        self.time_penalty_wrong = 5     # segundos perdidos ao errar um prato
        self.time_bonus_per_order = 4   # segundos ganhos ao completar um pedido

        # sabotagens
        self.sabotage_enabled = True    # False desliga todas (bom pra testar o resto do jogo)
        self.sabotage_first_delay = 15  # segundos até a primeira sabotagem
        self.sabotage_interval = 18     # tempo médio (s) entre uma sabotagem e a próxima
        self.sabotage_flash = 1.2       # segundos que o que foi sabotado pisca (a pista pro jogador)
        self.time_to_do_food = 1500

        self.diner_menu = ["Hambúrguer", "Batata Frita", "Refrigerante", "Panqueca", "Omelete"]
        #quantas estão conseguindo pedindo coisas ao mesmo tempo.
        self.maximum_active_tables = 2
        #o total de mesas
        self.total_tables = 4
        self.is_in_post_stress = False #
        self.levels = {
            1: {"tables": 2, "goal": 3, "time": 45, "sabotage": "none"},
            2: {"tables": 3, "goal": 4, "time": 50, "sabotage": "shuffle"},
            3: {"tables": 3, "goal": 5, "time": 55, "sabotage": "blur"},
            4: {"tables": 4, "goal": 5, "time": 60, "sabotage": "flip"},
            5: {"tables": 4, "goal": 6, "time": 60, "sabotage": "fake"},
            6: {"tables": 5, "goal": 6, "time": 65, "sabotage": "moving_only"},
            7: {"tables": 5, "goal": 8, "time": 75, "sabotage": "chaos"}
        }

