import pyxel
import config
import ui
from assets import audio, sprites
from core import hiscore
from core.match import Match

OPTIONS = ["JUGAR", "HISTORIA", "CONTROLES", "SALIR"]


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
            from scenes.lore import LoreScene
            self.game.change_scene(LoreScene(self.game))
        elif index == 2:
            from scenes.instructions import InstructionsScene
            self.game.change_scene(InstructionsScene(self.game))
        else:
            self.confirm_exit = True

    def draw(self):
        ui.synth_bg(horizon=100)
        # Silueta de la prisión al fondo: torres, muro y focos.
        pyxel.rect(0, 61, 240, 18, 1)
        for tx in (8, 208):
            pyxel.rect(tx, 39, 23, 42, 5)
            pyxel.rect(tx + 4, 31, 15, 9, 1)
            pyxel.rect(tx + 7, 26, 9, 6, 10)
            pyxel.rect(tx + 9, 44, 3, 9, 8)
        pyxel.line(0, 79, 240, 79, 13)
        ui.text_c(4, "ARCADE ESCAPE // 16-BIT", 12)
        ui.big_text_c(14, "PRISON", 3, (7, 7, 12, 12, 13, 13), shadow=2)
        ui.big_text_c(34, "BREAKDOWN", 3, (10, 10, 9, 9, 8, 8), shadow=2)
        ui.text_c(56, "UNA FUGA. TRES PRESOS. CERO PIEDAD.", 14)
        # Los tres presos corriendo por el menu.
        for i, color in enumerate(config.PLAYER_COLORS):
            x = (pyxel.frame_count // 2 + i * 70) % (config.WIDTH + 40) - 20
            frame = "walk1" if (pyxel.frame_count // 5) % 2 == 0 else "walk2"
            sprites.draw_player(x, 70, frame, color)
        ui.panel(72, 89, 96, 55, 10)
        pyxel.rectb(74, 91, 92, 51, 13)
        for i, name in enumerate(OPTIONS):
            y = 96 + i * 12
            if i == self.cursor:
                ui.text(80, y, ">", 8 if ui.blink(20, 12) else 10)
                ui.text(91, y, name, 10)
            else:
                ui.text(91, y, name, 7)
        ui.text_c(150, "W/S O FLECHAS + ENTER", 6)
        ui.text_c(160, "HI-SCORE " + str(self.hiscore).zfill(5), 10)
        if ui.blink(30, 20):
            ui.text_c(171, "INSERT COIN", 8)
        if self.confirm_exit:
            ui.panel(35, 68, 170, 45, 8)
            ui.text_c(78, "QUIERES SALIR DEL JUEGO?", 7)
            ui.text_c(94, "Y / ENTER  SI     N / ESC  NO", 10)
