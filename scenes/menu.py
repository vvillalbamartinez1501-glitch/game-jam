import pyxel
import config
import ui
from assets import audio, sprites
from core import hiscore
from core.match import Match

OPTIONS = ["JUGAR", "ELEGIR NIVEL", "HISTORIA", "CONTROLES", "SALIR"]


class MenuScene:
    def __init__(self, game):
        self.game = game
        self.cursor = 0
        self.hiscore = hiscore.load()
        self.confirm_exit = False
        audio.play_music("menu")

    def update(self):
        if self.confirm_exit:
            if pyxel.btnp(pyxel.KEY_Y) or pyxel.btnp(pyxel.KEY_RETURN):
                pyxel.quit()
            elif pyxel.btnp(pyxel.KEY_N) or pyxel.btnp(pyxel.KEY_ESCAPE):
                self.confirm_exit = False
                audio.play("select")
            return
        if pyxel.btnp(pyxel.KEY_DOWN) or pyxel.btnp(pyxel.KEY_S):
            self.cursor = (self.cursor + 1) % len(OPTIONS)
            audio.play("move")
        elif pyxel.btnp(pyxel.KEY_UP) or pyxel.btnp(pyxel.KEY_W):
            self.cursor = (self.cursor - 1) % len(OPTIONS)
            audio.play("move")
        elif pyxel.btnp(pyxel.KEY_I):
            self.open(2)
        elif pyxel.btnp(pyxel.KEY_H):
            self.open(1)
        elif pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
            self.open(self.cursor)
        elif pyxel.btnp(pyxel.KEY_ESCAPE):
            self.confirm_exit = True

    def open(self, index):
        audio.play("select")
        if index == 0:
            from scenes.player_select import PlayerSelectScene
            self.game.change_scene(PlayerSelectScene(self.game))
        elif index == 1:
            from scenes.level_select import LevelSelectScene
            self.game.change_scene(LevelSelectScene(self.game))
        elif index == 2:
            from scenes.lore import LoreScene
            self.game.change_scene(LoreScene(self.game))
        elif index == 3:
            from scenes.instructions import InstructionsScene
            self.game.change_scene(InstructionsScene(self.game))
        else:
            self.confirm_exit = True

    def draw(self):
        offset_y = (config.HEIGHT - 240) // 2
        panel_width = 190
        panel_x = (config.WIDTH - panel_width) // 2
        ui.synth_bg(horizon=100 + offset_y)
        ui.text_c(4 + offset_y, "ARCADE SYSTEM // 1984", 12)
        ui.big_text_c(14 + offset_y, "PRISON", 3, (7, 7, 12, 12, 13, 13), shadow=2)
        ui.big_text_c(34 + offset_y, "BREAKDOWN", 3, (10, 10, 9, 9, 8, 8), shadow=2)
        ui.text_c(56 + offset_y, "1-3 PLAYER ESCAPE RACE", 14)
        # Los tres presos corriendo por el menu.
        for i, color in enumerate(config.PLAYER_COLORS):
            x = (pyxel.frame_count // 2 + i * 70) % (config.WIDTH + 40) - 20
            frame = "walk1" if (pyxel.frame_count // 5) % 2 == 0 else "walk2"
            sprites.draw_player(x, 70 + offset_y, frame, color)
        ui.panel(panel_x, 86 + offset_y, panel_width, 118, 10)
        for i, name in enumerate(OPTIONS):
            y = 93 + offset_y + i * 20
            if i == self.cursor:
                ui.big_text(panel_x + 12, y, ">", 2, (8 if ui.blink(20, 12) else 10,))
                ui.big_text(panel_x + 32, y, name, 2, (10,))
            else:
                ui.big_text(panel_x + 32, y, name, 2, (7,))
        ui.big_text_c(214 + offset_y, "W/S O FLECHAS + ENTER", 2, (6,))
        ui.big_text_c(236 + offset_y, "HI-SCORE " + str(self.hiscore).zfill(5), 2, (10,))
        if ui.blink(30, 20):
            ui.big_text_c(258 + offset_y, "INSERT COIN", 2, (8,))
        if self.confirm_exit:
            ui.panel((config.WIDTH - 170) // 2, 68 + offset_y, 170, 45, 8)
            ui.text_c(78 + offset_y, "QUIERES SALIR DEL JUEGO?", 7)
            ui.text_c(94 + offset_y, "Y / ENTER  SI     N / ESC  NO", 10)
