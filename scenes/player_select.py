import pyxel
import config
import ui
from assets import audio, sprites
from core.match import Match


class PlayerSelectScene:
    """Selecciona cuantos participantes humanos jugaran esta partida."""
    def __init__(self, game, start_level=1):
        self.game = game
        self.count = 3
        self.start_level = start_level   # ronda por la que empieza (ELEGIR NIVEL)

    def update(self):
        if pyxel.btnp(pyxel.KEY_LEFT) or pyxel.btnp(pyxel.KEY_A):
            self.count = max(1, self.count - 1)
            audio.play("move")
        elif pyxel.btnp(pyxel.KEY_RIGHT) or pyxel.btnp(pyxel.KEY_D):
            self.count = min(3, self.count + 1)
            audio.play("move")
        elif pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
            audio.play("select")
            audio.stop_music()
            from scenes.game import GameScene
            match = Match(self.count)
            match.round = self.start_level
            self.game.change_scene(GameScene(self.game, match))
        elif pyxel.btnp(pyxel.KEY_ESCAPE):
            from scenes.menu import MenuScene
            self.game.change_scene(MenuScene(self.game))

    def draw(self):
        offset_y = (config.HEIGHT - 240) // 2
        first_x = (config.WIDTH - 172) // 2
        ui.synth_bg(horizon=102 + offset_y)
        ui.big_text_c(15 + offset_y, "JUGADORES", 3, (7, 12, 13), shadow=2)
        ui.text_c(48 + offset_y, "ELIGE CUANTOS VAN A JUGAR", 7)
        for n in range(1, 4):
            x = first_x + (n - 1) * 62
            selected = n == self.count
            ui.panel(x, 72 + offset_y, 48, 47, 10 if selected else 5)
            ui.big_text(x + 17, 79 + offset_y, str(n), 3, (10, 9) if selected else (6,))
            if selected:
                ui.text_c(127 + offset_y, "SELECCIONADO", 10)
            for i in range(n):
                sprites.draw_player(x + 8 + i * 11, 99 + offset_y, "idle", config.PLAYER_COLORS[i], player_id=i+1)
        ui.text_c(145 + offset_y, "FLECHAS IZQ / DER  CAMBIAR", 7)
        ui.text_c(158 + offset_y, "ENTER CONFIRMAR   ESC VOLVER", 12)
