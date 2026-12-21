"""Estado de una partida completa (varias rondas) compartido entre escenas."""
import config
from entities.player import Player


class Match:
    def __init__(self, player_count=3):
        self.round = 1
        self.max_rounds = config.MAX_ROUNDS
        self.player_count = max(1, min(3, int(player_count)))
        spawn_y = config.HEIGHT - 34 - Player.HEIGHT
        spawns = [(48, spawn_y), (config.WIDTH // 2, spawn_y),
                  (config.WIDTH - 58, spawn_y)]
        self.players = [Player(i + 1, *spawns[i]) for i in range(self.player_count)]
        self.escapes = [0, 0, 0]
        self.game_over = False   # True si los 3 presos caen en una ronda
