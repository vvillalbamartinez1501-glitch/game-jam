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
        pyxel.cls(1)
        pyxel.text(83, 10, "FUGA DIGITAL", 10)
        pyxel.text(8, 29, "LLEGA A LA PUERTA DE ARRIBA.", 7)
        pyxel.text(8, 41, "ESQUIVA GUARDIAS Y ATRAPA ITEMS.", 7)
        pyxel.text(8, 58, "P1  WASD  Q DASH  E ESCUDO", 11)
        pyxel.text(8, 72, "P2  JLIK  U DASH  O ESCUDO", 12)
        pyxel.text(8, 86, "P3  8456  7 DASH  9 ESCUDO", 14)
        pyxel.text(8, 107, "DASH: IMPULSO RAPIDO. RECARGA.", 10)
        pyxel.text(8, 119, "ESCUDO: BLOQUEA UN GOLPE.", 10)
        pyxel.text(8, 139, "3 VIDAS. EL PRIMERO QUE ESCAPA GANA.", 7)
        pyxel.text(49, 162, "ENTER / ESC VOLVER", 12)
