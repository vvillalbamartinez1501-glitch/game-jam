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
        pyxel.text(8, 26, config.PLAYER_CONTROL_LABELS[0], config.COLORS["lime"])
        pyxel.text(8, 38, config.PLAYER_CONTROL_LABELS[1], config.COLORS["cyan"])
        pyxel.text(8, 50, config.PLAYER_CONTROL_LABELS[2], config.COLORS["pink"])
        pyxel.text(8, 62, config.PLAYER_CONTROL_LABELS[3], config.COLORS["pink"])
        pyxel.text(8, 82, "SUBE A LA PLATAFORMA SUPERIOR.", config.COLORS["white"])
        pyxel.text(8, 92, "EVITA GUARDIAS Y ROBA POWER UPS.", config.COLORS["white"])
        pyxel.text(8, 102, "EL PRIMERO EN LLEGAR SUMA PUNTOS.", config.COLORS["white"])
        pyxel.text(8, 112, "LOS ENEMIGOS RESTAN PUNTOS.", config.COLORS["white"])
        pyxel.text(38, 128, "ENTER / ESC - VOLVER", config.COLORS["yellow"])

