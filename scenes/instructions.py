import pyxel
import config
import ui
from assets import sprites, audio

# Columnas de la tabla de controles; los nombres de las teclas salen de config.py.
COLUMNS = ["MOVER", "SALTO", "BAJAR", "DASH", "BOOST", "TROLL"]
COLUMN_X = [40, 72, 104, 136, 168, 200]

RULES = [
    ("RONDA", 10),
    ("EL PRIMERO EN TOCAR LA PUERTA EXIT GANA LA RONDA.", 7),
    ("CADA RONDA: MAS GUARDIAS, MAS RAPIDOS, MENOS TIEMPO.", 7),
    ("CADA PRESO TIENE " + str(config.START_LIVES) + " VIDAS POR RONDA.", 7),
    ("SI TODOS PIERDEN SUS VIDAS: GAME OVER.", 7),
    ("PUNTOS", 10),
    ("+50    POR CADA PISO NUEVO QUE ALCANZAS", 7),
    ("+1000  AL ESCAPAR, +10 POR CADA SEGUNDO QUE SOBRE", 7),
    ("-100   SI TE PILLA UN GUARDIA", 7),
    ("EMPATE A PUNTOS: GANA QUIEN MAS VECES HAYA ESCAPADO", 7),
    ("MOVIMIENTO", 10),
    ("ESCALERA: SALTO SUBE, BAJAR BAJA, IZQ/DER LA SUELTA", 7),
    ("BAJAR SOBRE UNA PLATAFORMA FINA LA ATRAVIESA", 7),
    ("DASH: IMPULSO CORTO. BARRA AMARILLA = LISTO", 7),
    ("BARRA AZUL = EFECTO DE POWER-UP ACTIVO", 7),
]


class InstructionsScene:
    PAGES = 2

    def __init__(self, game):
        self.game = game
        self.page = 0

    def update(self):
        if pyxel.btnp(pyxel.KEY_ESCAPE):
            self.back()
        elif (pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE)
                or pyxel.btnp(pyxel.KEY_RIGHT)):
            if self.page < self.PAGES - 1:
                self.page += 1
                audio.play("move")
            else:
                self.back()
        elif pyxel.btnp(pyxel.KEY_LEFT) and self.page > 0:
            self.page -= 1
            audio.play("move")

    def back(self):
        from scenes.menu import MenuScene
        audio.play("select")
        self.game.change_scene(MenuScene(self.game))

    def draw(self):
        pyxel.cls(1)
        pyxel.rect(0, 0, config.WIDTH, 12, 0)
        title = "CONTROLES" if self.page == 0 else "REGLAS"
        ui.text_c(3, title + "  " + str(self.page + 1) + "/" + str(self.PAGES), 10)
        if self.page == 0:
            self.draw_controls()
        else:
            self.draw_rules()
        last = self.page == self.PAGES - 1
        ui.text_c(169, ("ENTER VOLVER" if last else "ENTER SIGUIENTE") + "   ESC MENU", 6)

    def draw_controls(self):
        ui.text_c(17, "LLEGA A LA PUERTA EXIT ANTES QUE LOS DEMAS.", 7)
        ui.text_c(26, str(config.MAX_ROUNDS) + " RONDAS. LAS PUNTUACIONES SE ACUMULAN.", 7)
        for name, x in zip(COLUMNS, COLUMN_X):
            ui.text(x, 37, name, 6)
        for i, labels in enumerate(config.PLAYER_KEY_LABELS):
            y = 49 + i * 14
            color = config.PLAYER_COLORS[i]
            sprites.draw_player(8, y - 4, "idle", color, player_id=i + 1)
            ui.text(24, y, "P" + str(i + 1), color)
            for label, x in zip(labels, COLUMN_X):
                ui.text(x, y, label, 7)
        ui.text(8, 92, "BOOST Y TROLL: UN SLOT INDEPENDIENTE", 10)
        legend = [
            ("boost", "BOOST: TE MEJORA A TI " + str(config.BOOST_DURATION_SECONDS) + " SEGUNDOS"),
            ("troll", "TROLL: PERJUDICA A LOS RIVALES " + str(config.TROLL_DURATION_SECONDS) + " SEGUNDOS"),
        ]
        for i, (kind, desc) in enumerate(legend):
            y = 103 + i * 12
            pyxel.rect(9, y, 9, 9, 0)
            sprites.draw_item(8, y - 1, kind)
            ui.text(24, y + 1, desc, 7)
        ui.text(8, 131, "RECOGELO TOCANDOLO; USALO CON SU TECLA.", 10)
        sprites.draw_guard(8, 143, 0)
        ui.text(24, 145, "GUARDIA: -1 VIDA Y -100 PTS", 8)
        ui.text(8, 157, "APARECE UN POWER-UP CADA " + str(config.POWERUP_SPAWN_SECONDS) + " S.  P PAUSA", 12)

    def draw_rules(self):
        y = 18
        for line, color in RULES:
            if color == 10 and y > 18:
                y += 3                      # aire antes de cada apartado
            ui.text(8, y, line, color)
            y += 9
