"""Estado de una partida completa (varias rondas) compartido entre escenas."""
import config
from entities.player import Player


class Match:
    def __init__(self):
        self.round = 1
        self.max_rounds = config.MAX_ROUNDS
        self.players = [Player(1, 18, 149), Player(2, 115, 149), Player(3, 211, 149)]
        self.escapes = [0, 0, 0]
        self.game_over = False   # True si los 3 presos caen en una ronda
