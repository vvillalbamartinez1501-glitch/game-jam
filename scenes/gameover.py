import pyxel
import config
import ui
from assets import audio
from core import hiscore
from core.match import Match
import levels


class GameOverScene:
    def __init__(self, game, match):
        self.game = game
        self.match = match
        self.selection = 0
        self.players = match.players
        self.victory = not match.game_over
        # Gana quien tenga mas puntos; si empatan, quien haya escapado mas veces.
        self.ranking = sorted(self.players, key=self.rank_key, reverse=True)
        self.tie = (len(self.ranking) > 1
                    and self.rank_key(self.ranking[0]) == self.rank_key(self.ranking[1]))
        best = self.ranking[0].score
        self.new_record = best > hiscore.load()
        if self.new_record:
            hiscore.save(best)
        self.hiscore = max(best, hiscore.load())

    def rank_key(self, player):
        return (player.score, self.match.escapes[player.index - 1])

    def update(self):
        if pyxel.btnp(pyxel.KEY_DOWN) or pyxel.btnp(pyxel.KEY_S):
            self.selection = (self.selection + 1) % 3
            audio.play("move")
        elif pyxel.btnp(pyxel.KEY_UP) or pyxel.btnp(pyxel.KEY_W):
            self.selection = (self.selection - 1) % 3
            audio.play("move")
        elif pyxel.btnp(pyxel.KEY_R):
            self.retry_level()
        elif pyxel.btnp(pyxel.KEY_L):
            self.select_level()
        elif pyxel.btnp(pyxel.KEY_M) or pyxel.btnp(pyxel.KEY_ESCAPE):
            self.to_menu()
        elif pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
            if self.selection == 0:
                self.retry_level()
            elif self.selection == 1:
                self.select_level()
            else:
                self.to_menu()

    def retry_level(self):
        from scenes.game import GameScene
        audio.play("select")
        audio.stop_music()
        match = Match(self.match.player_count)
        match.round = self.match.round
        level_index = getattr(self.match, "level_index", self.match.round)
        self.game.change_scene(
            GameScene(self.game, match, level_index=level_index)
        )

    def select_level(self):
        from scenes.level_select import LevelSelectScene
        audio.play("select")
        audio.play_music("menu")
        self.game.change_scene(
            LevelSelectScene(
                self.game,
                player_count=self.match.player_count,
                initial_level=(
                    getattr(self.match, "level_index", self.match.round)
                    % len(levels.LEVELS) + 1
                ),
            )
        )

    def to_menu(self):
        from scenes.menu import MenuScene
        audio.play("select")
        self.game.change_scene(MenuScene(self.game))

    def draw(self):
        offset_y = (config.HEIGHT - 240) // 2
        panel_x = (config.WIDTH - 180) // 2
        ui.synth_bg(horizon=60 + offset_y)
        if self.victory:
            ui.big_text_c(6 + offset_y, "VICTORIA", 4, (10, 10, 9, 9, 8, 8), shadow=2)
        else:
            ui.big_text_c(6 + offset_y, "GAME OVER", 4, (8, 8, 2, 2, 2, 2), shadow=1)
        ui.panel(panel_x, 38 + offset_y, 180, 98, 12)
        champion = self.ranking[0]
        if self.victory and self.tie:
            ui.text_c(44 + offset_y, "EMPATE A PUNTOS Y A ESCAPES", 10)
        elif self.victory:
            ui.text_c(44 + offset_y, "PRESO " + str(champion.index) + " CAMPEON DE LA FUGA", champion.color)
        else:
            ui.text_c(44 + offset_y, "LOS GUARDIAS GANAN ESTA NOCHE", 8)
        ui.text(panel_x + 14, 58 + offset_y, "PRESO", 6)
        ui.text(panel_x + 68, 58 + offset_y, "PUNTOS", 6)
        ui.text(panel_x + 130, 58 + offset_y, "ESCAPES", 6)
        for i, p in enumerate(self.ranking):
            y = 70 + offset_y + i * 13
            ui.text(panel_x + 6, y, str(i + 1) + ".", 7)
            ui.text(panel_x + 14, y, "P" + str(p.index), p.color)
            ui.text(panel_x + 68, y, str(p.score).zfill(5), 7)
            ui.text(panel_x + 142, y, str(self.match.escapes[p.index - 1]), 7)
        ui.text_c(114 + offset_y, "HI-SCORE " + str(self.hiscore).zfill(5), 10)
        if self.new_record and ui.blink(20, 12):
            ui.text_c(125 + offset_y, "NUEVO RECORD!", 8)
        actions = (
            ("R  REINTENTAR NIVEL", 10),
            ("L  ELEGIR OTRO NIVEL", 7),
            ("M  MENU PRINCIPAL", 12),
        )
        for i, (label, color) in enumerate(actions):
            marker = "> " if self.selection == i else "  "
            ui.text_c(146 + offset_y + i * 11, marker + label, color)
        ui.text_c(182 + offset_y, "W/S ELEGIR   ENTER CONFIRMAR", 7)
