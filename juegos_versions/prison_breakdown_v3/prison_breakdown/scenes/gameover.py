import pyxel
import config
import ui
from assets import audio
from core import hiscore
from core.match import Match


class GameOverScene:
    def __init__(self, game, match):
        self.game = game
        self.match = match
        self.players = match.players
        self.victory = not match.game_over
        self.ranking = sorted(self.players, key=lambda p: p.score, reverse=True)
        best = self.ranking[0].score
        self.new_record = best > hiscore.load()
        if self.new_record:
            hiscore.save(best)
        self.hiscore = max(best, hiscore.load())

    def update(self):
        if pyxel.btnp(pyxel.KEY_R) or pyxel.btnp(pyxel.KEY_RETURN):
            from scenes.game import GameScene
            audio.play("select")
            audio.stop_music()
            self.game.change_scene(GameScene(self.game, Match()))
        elif pyxel.btnp(pyxel.KEY_M) or pyxel.btnp(pyxel.KEY_ESCAPE):
            from scenes.menu import MenuScene
            self.game.change_scene(MenuScene(self.game))

    def draw(self):
        ui.synth_bg(horizon=60)
        if self.victory:
            ui.big_text_c(6, "VICTORIA", 4, (10, 10, 9, 9, 8, 8), shadow=2)
        else:
            ui.big_text_c(6, "GAME OVER", 4, (8, 8, 2, 2, 2, 2), shadow=1)
        ui.panel(30, 38, 180, 98, 12)
        champion = self.ranking[0]
        if self.victory:
            ui.text_c(44, "PRESO " + str(champion.index) + " CAMPEON DE LA FUGA", champion.color)
        else:
            ui.text_c(44, "LOS GUARDIAS GANAN ESTA NOCHE", 8)
        ui.text(44, 58, "PRESO", 6)
        ui.text(98, 58, "PUNTOS", 6)
        ui.text(160, 58, "ESCAPES", 6)
        for i, p in enumerate(self.ranking):
            y = 70 + i * 13
            ui.text(36, y, str(i + 1) + ".", 7)
            ui.text(44, y, "P" + str(p.index), p.color)
            ui.text(98, y, str(p.score).zfill(5), 7)
            ui.text(172, y, str(self.match.escapes[p.index - 1]), 7)
        ui.text_c(114, "HI-SCORE " + str(self.hiscore).zfill(5), 10)
        if self.new_record and ui.blink(20, 12):
            ui.text_c(125, "NUEVO RECORD!", 8)
        ui.text_c(146, "ENTER / R  JUGAR DE NUEVO", 10)
        ui.text_c(157, "M  MENU", 12)
        if ui.blink(30, 20):
            ui.text_c(169, "INSERT COIN", 8)
