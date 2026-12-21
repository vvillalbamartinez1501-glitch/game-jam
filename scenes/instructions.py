import pyxel
import config
import ui
from assets import sprites, audio

CONTROLS = [
    "A/D MOV W SALT S BAJ Q DASH F BOOST E TROLL",
    "J/L MOV I SALT K BAJ U DASH H BOOST O TROLL",
    "FLECHAS MOV - DASH ENTER BOOST RSHIFT TROLL",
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
        pyxel.cls(1)
        pyxel.rect(0, 0, config.WIDTH, 12, 0)
        ui.text_c(3, "CONTROLES E INSTRUCCIONES", 10)
        ui.text_c(17, "LLEGA A LA PUERTA EXIT ANTES QUE LOS DEMAS.", 7)
        ui.text_c(26, "3 RONDAS. LAS PUNTUACIONES SE ACUMULAN.", 7)
        for i, line in enumerate(CONTROLS):
            y = 41 + i * 16
            sprites.draw_player(8, y - 3, "idle", config.PLAYER_COLORS[i])
            ui.text(24, y, "P" + str(i + 1), config.PLAYER_COLORS[i])
            ui.text(40, y, line, 7)
        ui.text(8, 92, "BOOST Y TROLL: UN SLOT INDEPENDIENTE", 10)
        legend = [
            ("boost", "BOOST: TE MEJORA A TI"),
            ("troll", "TROLL: PERJUDICA A LOS RIVALES"),
        ]
        for i, (kind, desc) in enumerate(legend):
            y = 103 + i * 12
            pyxel.rect(9, y, 9, 9, 0)
            sprites.draw_item(8, y - 1, kind)
            ui.text(24, y + 1, desc, 7)
        ui.text(8, 131, "BOOST: F/H/ENTER   TROLL: E/O/RSHIFT", 10)
        sprites.draw_guard(8, 143, 0)
        ui.text(24, 145, "GUARDIA: -1 VIDA Y -100 PTS", 8)
        ui.text(8, 157, "EFECTOS TEMPORALES; APARECEN CADA 10 S.", 12)
        ui.text_c(169, "P PAUSA   ENTER / ESC VOLVER", 6)
