import pyxel

import config


class GameOverScene:
    def __init__(self, game, winner, players):
        self.game = game
        self.winner = winner
        self.players = players

    def update(self):
        if pyxel.btnp(pyxel.KEY_R):
            from scenes.game import GameScene

            self.game.change_scene(GameScene(self.game))
        if pyxel.btnp(pyxel.KEY_M):
            from scenes.menu import MenuScene

            self.game.change_scene(MenuScene(self.game))

    def draw(self):
        pyxel.text(58, 18, "RESULTADOS", config.COLORS["yellow"])
        if self.winner:
            pyxel.text(44, 34, "GANADOR: JUGADOR " + str(self.winner.index), config.COLORS["lime"])
        else:
            pyxel.text(48, 34, "EMPATE SIN GANADOR", config.COLORS["pink"])

        for index, player in enumerate(self.players):
            pyxel.text(56, 54 + index * 12, "P" + str(player.index) + "  " + str(player.score), player.color)

        pyxel.text(42, 102, "R - REINTENTAR", config.COLORS["cyan"])
        pyxel.text(42, 112, "M - MENU", config.COLORS["cyan"])
        pyxel.text(28, 130, "PRIMERA ESCENA COMPLETADA", config.COLORS["light_gray"])
