import pyxel

import config


class InstructionsScene:
    def __init__(self, game):
        self.game = game

    def update(self):
        if pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_ESCAPE):
            from scenes.menu import MenuScene

            self.game.change_scene(MenuScene(self.game))

    def draw(self):
        pyxel.text(54, 10, "CONTROLES", config.COLORS["yellow"])
        pyxel.text(8, 26, "P1: W/A/S/D  Q - PODER  E - PODER", config.COLORS["lime"])
        pyxel.text(8, 40, "P2: J/L/U/K  U - PODER  O - PODER", config.COLORS["cyan"])
        pyxel.text(8, 54, "P3: 8/4/5/6  7 - PODER  9 - PODER", config.COLORS["pink"])
        pyxel.text(8, 72, "SUBE A LA PLATAFORMA SUPERIOR.", config.COLORS["white"])
        pyxel.text(8, 82, "EVITA GUARDIAS Y ROBA POWER UPS.", config.COLORS["white"])
        pyxel.text(8, 92, "EL PRIMER EN LLEGAR SUMA PUNTOS.", config.COLORS["white"])
        pyxel.text(8, 102, "LOS ENEMIGOS RESTAN PUNTOS.", config.COLORS["white"])
        pyxel.text(38, 124, "ENTER / ESC - VOLVER", config.COLORS["yellow"])

