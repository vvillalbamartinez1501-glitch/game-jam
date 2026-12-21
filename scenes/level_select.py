import pyxel
import config
import ui
import levels
from assets import audio


class LevelSelectScene:
    """Elige por que nivel empieza la partida; los nombres salen de levels/."""
    def __init__(self, game):
        self.game = game
        self.level = 1
        self.names = [level["name"] for level in levels.LEVELS]

    def update(self):
        total = len(self.names)
        if pyxel.btnp(pyxel.KEY_DOWN) or pyxel.btnp(pyxel.KEY_S):
            self.level = self.level % total + 1
            audio.play("move")
        elif pyxel.btnp(pyxel.KEY_UP) or pyxel.btnp(pyxel.KEY_W):
            self.level = (self.level - 2) % total + 1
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
                ui.panel(38, y - 4, config.WIDTH - 76, 24, 10)
                ui.text(48, y, ">", 8)
                ui.text(62, y, str(i + 1) + ". " + name, 10)
            else:
                ui.text(62, y, str(i + 1) + ". " + name, 7)
        ui.text_c(174, "W/S ELEGIR   ENTER CONFIRMAR", 7)
        ui.text_c(190, "ESC VOLVER AL MENU", 12)
