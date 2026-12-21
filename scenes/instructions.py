import pyxel
import config
import ui
from assets import sprites, audio

CONTROLS = [
    "A/D MOV W SALT S BAJ Q DASH/BOOST E TROLL",
    "J/L MOV I SALT K BAJ U DASH/BOOST O TROLL",
    "FLECHAS MOV - DASH/BOOST RSHIFT TROLL",
]


class InstructionsScene:
    def __init__(self, game):
        self.game = game

    def update(self):
        if (pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_ESCAPE)
                or pyxel.btnp(pyxel.KEY_SPACE)):
            from scenes.menu import MenuScene
            audio.play("select")
            self.game.change_scene(MenuScene(self.game))

    def draw(self):
        offset_y = (config.HEIGHT - 240) // 2
        pyxel.cls(1)
        pyxel.rect(0, 0, config.WIDTH, 12, 0)
        ui.text_c(3 + offset_y, "CONTROLES E INSTRUCCIONES", 10)
        ui.text_c(17 + offset_y, "LLEGA A LA PUERTA EXIT ANTES QUE LOS DEMAS.", 7)
        ui.text_c(26 + offset_y, "3 RONDAS. LAS PUNTUACIONES SE ACUMULAN.", 7)
        for i, line in enumerate(CONTROLS):
            y = 41 + offset_y + i * 16
            sprites.draw_player(8, y - 3, "idle", config.PLAYER_COLORS[i])
            ui.text(24, y, "P" + str(i + 1), config.PLAYER_COLORS[i])
            ui.text(40, y, line, 7)
        ui.text(8, 92 + offset_y, "UN EFECTO ALEATORIO EN CADA PODER", 10)
        legend = [
            ("boost", "BOOST: 6 EFECTOS; INCLUYE TELEPORT Y CHECKPOINT"),
            ("troll", "TROLL: 7 EFECTOS; INCLUYE ATAQUES Y TELEPORT"),
        ]
        for i, (kind, desc) in enumerate(legend):
            y = 103 + offset_y + i * 12
            pyxel.rect(9, y, 9, 9, 0)
            sprites.draw_item(8, y - 1, kind)
            ui.text(24, y + 1, desc, 7)
        ui.text(8, 131 + offset_y, "Q/U/-: DASH+BOOST   E/O/RSHIFT: TROLL", 10)
        sprites.draw_guard(8, 143 + offset_y, 0)
        ui.text(24, 145 + offset_y, "GUARDIA: -1 VIDA Y -100 PTS", 8)
        ui.text(8, 157 + offset_y, "MIRA EL AVISO; ALGUNOS EFECTOS SON INSTANTANEOS.", 12)
        ui.text_c(169 + offset_y, "P PAUSA   ENTER / ESC VOLVER", 6)
