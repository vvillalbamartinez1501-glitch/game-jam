import pyxel

import config


class MenuScene:
    def __init__(self, game):
        self.game = game

    def update(self):
        if pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
            from scenes.game import GameScene

            self.game.change_scene(GameScene(self.game))
        if pyxel.btnp(pyxel.KEY_I):
            from scenes.instructions import InstructionsScene

            self.game.change_scene(InstructionsScene(self.game))

    def draw(self):
        pyxel.text(45, 18, "PRISON BREAKDOWN", config.COLORS["yellow"])
        pyxel.text(42, 34, "UN MULTIJUGADOR ARCADE", config.COLORS["cyan"])
        pyxel.rect(20, 52, 120, 28, config.COLORS["gray"])
        pyxel.rectb(20, 52, 120, 28, config.COLORS["light_gray"])
        pyxel.text(26, 58, "ERAIS SOCIOS Y INTENTAIS", config.COLORS["white"])
        pyxel.text(26, 66, "ROBAR UN BANCO. OS FALLA.", config.COLORS["white"])
        pyxel.text(26, 74, "AHORA HUID DE LA CARCEL.", config.COLORS["white"])
        pyxel.text(38, 98, "ENTER - EMPEZAR", config.COLORS["lime"])
        pyxel.text(38, 108, "I - CONTROLES", config.COLORS["lime"])
        pyxel.text(37, 128, "3 JUGADORES | SOLO UNO GANA", config.COLORS["pink"])

