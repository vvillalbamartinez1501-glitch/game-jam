import pyxel
import ui
from assets import audio

class LevelSelectScene:
    def __init__(self, game):
        self.game = game
        self.level = 1
        self.names = ["PATIO DE PRISION", "BLOQUE DE MAXIMA", "TORRE NOCTURNA", "NIDO DE ARANAS"]

    def update(self):
        if pyxel.btnp(pyxel.KEY_DOWN) or pyxel.btnp(pyxel.KEY_S):
            self.level = self.level % 4 + 1
            audio.play("move")
        elif pyxel.btnp(pyxel.KEY_UP) or pyxel.btnp(pyxel.KEY_W):
            self.level = (self.level - 2) % 4 + 1
            audio.play("move")
        elif pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
            audio.play("select")
            from scenes.player_select import PlayerSelectScene
            self.game.change_scene(PlayerSelectScene(self.game, self.level))
        elif pyxel.btnp(pyxel.KEY_ESCAPE):
            from scenes.menu import MenuScene
            self.game.change_scene(MenuScene(self.game))

    def draw(self):
        ui.synth_bg(horizon=105)
        ui.big_text_c(15, "SELECCIONA NIVEL", 3, (7, 12, 13), shadow=2)
        for i, name in enumerate(self.names):
            y = 52 + i * 23
            if self.level == i + 1:
                ui.panel(38, y - 4, 244, 24, 10)
                ui.text(48, y, ">", 8)
                ui.text(62, y, str(i+1) + ". " + name, 10)
            else:
                ui.text(62, y, str(i+1) + ". " + name, 7)
        ui.text_c(174, "W/S ELEGIR   ENTER CONFIRMAR", 7)
        ui.text_c(190, "ESC VOLVER AL MENU", 12)
