import pyxel
import config
import ui
import levels
from assets import audio


class LevelSelectScene:
    """Elige el siguiente nivel, o una eleccion aleatoria."""
    def __init__(self, game, player_count=None, match=None, initial_level=1):
        self.game = game
        self.player_count = player_count
        self.match = match
        self.level = initial_level
        self.names = [level["name"] for level in levels.LEVELS] + ["ALEATORIO"]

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
            selected_level = (
                pyxel.rndi(1, len(levels.LEVELS))
                if self.level == len(self.names) else self.level
            )
            if self.match is not None:
                from scenes.game import GameScene
                audio.stop_music()
                self.game.change_scene(
                    GameScene(self.game, self.match, level_index=selected_level)
                )
            elif self.player_count is None:
                from scenes.player_select import PlayerSelectScene
                self.game.change_scene(
                    PlayerSelectScene(self.game, selected_level)
                )
            else:
                from core.match import Match
                from scenes.game import GameScene
                audio.stop_music()
                match = Match(self.player_count)
                match.round = selected_level
                self.game.change_scene(
                    GameScene(self.game, match, level_index=selected_level)
                )
        elif pyxel.btnp(pyxel.KEY_ESCAPE):
            from scenes.menu import MenuScene
            self.game.change_scene(MenuScene(self.game))

    def draw(self):
        offset_y = (config.HEIGHT - 240) // 2
        panel_x = (config.WIDTH - 244) // 2
        ui.synth_bg(horizon=105 + offset_y)
        ui.big_text_c(15 + offset_y, "SELECCIONA NIVEL", 3, (7, 12, 13), shadow=2)
        for i, name in enumerate(self.names):
            y = 44 + offset_y + i * 19
            if self.level == i + 1:
                ui.panel(panel_x, y - 3, 244, 20, 10)
                ui.text(panel_x + 10, y, ">", 8)
                ui.text(panel_x + 24, y, str(i+1) + ". " + name, 10)
            else:
                ui.text(panel_x + 24, y, str(i+1) + ". " + name, 7)
        ui.text_c(168 + offset_y, "W/S ELEGIR   ENTER CONFIRMAR", 7)
        ui.text_c(184 + offset_y, "ESC VOLVER AL MENU", 12)
