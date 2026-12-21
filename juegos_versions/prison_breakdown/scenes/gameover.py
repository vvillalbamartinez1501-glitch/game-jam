import pyxel
import config


class GameOverScene:
    def __init__(self, game, winner, players, reason=""):
        self.game = game
        self.winner = winner
        self.players = players
        self.reason = reason

    def update(self):
        if pyxel.btnp(pyxel.KEY_R) or pyxel.btnp(pyxel.KEY_RETURN):
            from scenes.game import GameScene
            self.game.change_scene(GameScene(self.game))
        elif pyxel.btnp(pyxel.KEY_M):
            from scenes.menu import MenuScene
            self.game.change_scene(MenuScene(self.game))

    def draw(self):
        pyxel.cls(1)
        pyxel.rect(0, 0, config.WIDTH, 8, 0)
        pyxel.text(91, 12, "RESULTADOS", 10)
        pyxel.rect(22, 34, 196, 36, 0)
        pyxel.rectb(22, 34, 196, 36, 12)
        if self.winner:
            pyxel.text(57, 45, "PRESO " + str(self.winner.index) + " ESCAPA!", 11)
            pyxel.text(61, 57, "LIBERTAD CONSEGUIDA", 7)
        else:
            pyxel.text(70, 47, "NADIE ESCAPO", 8)
        ranking = sorted(self.players, key=lambda p: p.score, reverse=True)
        for i, p in enumerate(ranking):
            pyxel.text(70, 83 + i * 13, "P" + str(p.index) + "   " + str(p.score) + " PTS", p.color)
            pyxel.text(155, 83 + i * 13, "V:" + str(p.lives), 7)
        pyxel.text(64, 139, "R / ENTER  REINTENTAR", 10)
        pyxel.text(83, 151, "M  MENU", 12)
        pyxel.text(51, 168, "INSERT COIN // PLAY AGAIN", 6)
