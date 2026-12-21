import pyxel

import config
from entities.player import Player
from entities.enemy import Enemy
from entities.powerup import PowerUp


class GameScene:
    def __init__(self, game):
        self.game = game
        self.timer = 30 * 60
        self.level_complete = False
        self.platforms = [
            {"x": 0, "y": 132, "w": 160, "h": 12},
            {"x": 0, "y": 104, "w": 72, "h": 6},
            {"x": 88, "y": 104, "w": 72, "h": 6},
            {"x": 18, "y": 76, "w": 92, "h": 6},
            {"x": 126, "y": 76, "w": 34, "h": 6},
            {"x": 0, "y": 48, "w": 78, "h": 6},
            {"x": 94, "y": 48, "w": 66, "h": 6},
            {"x": 42, "y": 24, "w": 118, "h": 6},
        ]
        self.players = [
            Player(1, 8, 124, (pyxel.KEY_A, pyxel.KEY_D, pyxel.KEY_W, pyxel.KEY_S, pyxel.KEY_Q, pyxel.KEY_E), config.COLORS["lime"]),
            Player(2, 18, 124, (pyxel.KEY_J, pyxel.KEY_L, pyxel.KEY_U, pyxel.KEY_K, pyxel.KEY_U, pyxel.KEY_O), config.COLORS["cyan"]),
            Player(3, 28, 124, (pyxel.KEY_4, pyxel.KEY_6, pyxel.KEY_8, pyxel.KEY_5, pyxel.KEY_7, pyxel.KEY_9), config.COLORS["pink"]),
        ]
        self.enemies = [
            Enemy(48, 97, 0, 72, 0.55),
            Enemy(106, 69, 18, 160, 0.75),
            Enemy(62, 41, 0, 78, 0.65),
        ]
        self.powerups = [
            PowerUp(22, 96, "shield"),
            PowerUp(132, 68, "speed"),
            PowerUp(70, 40, "scramble"),
        ]
        self.winner = None

    def update(self):
        if self.level_complete:
            if pyxel.btnp(pyxel.KEY_RETURN):
                from scenes.gameover import GameOverScene

                self.game.change_scene(GameOverScene(self.game, self.winner, self.players))
            return

        self.timer -= 1
        if self.timer <= 0:
            self.finish(None)
            return

        for player in self.players:
            if not player.active:
                continue
            player.update(self.platforms)
            for enemy in self.enemies:
                enemy.update()
                if enemy.overlaps(player):
                    player.reset()
                    player.score = max(0, player.score - 150)
                    player.boost_timer = 45
            for powerup in self.powerups:
                powerup.update()
                if not powerup.collected and powerup.overlaps(player):
                    powerup.collected = True
                    player.score += 250
                    if powerup.kind == "speed":
                        player.boost_timer = 300
            if player.y <= 30:
                player.score += 1000
                self.finish(player)
                break

    def finish(self, winner):
        self.level_complete = True
        self.winner = winner
        for player in self.players:
            if player is not winner:
                player.active = False

    def draw(self):
        pyxel.rect(0, 24, config.WIDTH, 2, config.COLORS["yellow"])
        pyxel.text(2, 2, "NIVEL 1: CARCEL", config.COLORS["white"])
        pyxel.text(112, 2, "TIEMPO " + str(max(0, self.timer // 30)), config.COLORS["white"])

        for platform in self.platforms:
            pyxel.rect(platform["x"], platform["y"], platform["w"], platform["h"], config.COLORS["gray"])
            pyxel.rect(platform["x"], platform["y"], platform["w"], 1, config.COLORS["light_gray"])

        for enemy in self.enemies:
            enemy.draw()
        for powerup in self.powerups:
            powerup.draw()
        for player in self.players:
            player.draw()
            pyxel.text(player.spawn_x, 10 + player.index * 8, "P" + str(player.index) + " " + str(player.score), player.color)

        if self.level_complete:
            pyxel.rect(18, 114, 124, 20, config.COLORS["black"])
            if self.winner:
                pyxel.text(44, 120, "JUGADOR " + str(self.winner.index) + " ESCAPA", config.COLORS["yellow"])
            else:
                pyxel.text(48, 120, "SE ACABA EL TIEMPO", config.COLORS["red"])
            pyxel.text(43, 128, "ENTER - CONTINUAR", config.COLORS["white"])

