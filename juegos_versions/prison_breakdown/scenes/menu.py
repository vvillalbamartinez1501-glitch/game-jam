import pyxel
import config


class MenuScene:
    def __init__(self, game):
        self.game = game

    def update(self):
        if pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
            from scenes.game import GameScene
            self.game.change_scene(GameScene(self.game))
        elif pyxel.btnp(pyxel.KEY_I):
            from scenes.instructions import InstructionsScene
            self.game.change_scene(InstructionsScene(self.game))

    def draw(self):
        pyxel.cls(1)
        # Rejilla de prisión y luces de alarma
        for x in range(8, config.WIDTH, 16):
            pyxel.line(x, 0, x, config.HEIGHT, 2)
        for y in range(12, config.HEIGHT, 16):
            pyxel.line(0, y, config.WIDTH, y, 2)
        pyxel.rect(0, 0, config.WIDTH, 7, 0)
        pyxel.text(77, 9, "ARCADE SYSTEM // 1981", 12)
        pyxel.rect(22, 34, 196, 44, 0)
        pyxel.rectb(20, 32, 200, 48, 10)
        pyxel.text(48, 43, "PRISON", 7)
        pyxel.text(48, 55, "BREAKDOWN", 10)
        pyxel.text(51, 70, "3 PLAYER ESCAPE RACE", 12)
        # Mini personajes
        for x, c in [(75, 11), (115, 12), (155, 14)]:
            pyxel.rect(x + 2, 91, 6, 6, 15)
            pyxel.rect(x, 97, 10, 11, c)
            pyxel.rect(x + 2, 108, 3, 3, 6)
            pyxel.rect(x + 6, 108, 3, 3, 6)
        pyxel.text(78, 126, "ENTER  START", 10)
        pyxel.text(82, 138, "I  CONTROLES", 12)
        pyxel.text(41, 162, "3 PRESOS. UNA SOLA SALIDA.", 7)
        if pyxel.frame_count % 30 < 20:
            pyxel.text(91, 151, "PRESS START", 8)
