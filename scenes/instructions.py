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
    ("ENTRE RONDAS: ELIGE NIVEL O ALEATORIO.", 7),
    ("CADA PRESO TIENE " + str(config.START_LIVES) + " VIDAS POR RONDA.", 7),
    ("SI TODOS PIERDEN SUS VIDAS: GAME OVER.", 7),
    ("FIN DE PARTIDA: W/S ELIGE, R REINTENTA, L NIVEL, M MENU", 7),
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
    ("LA TECLA DE DASH TAMBIEN USA EL BOOST", 7),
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
        offset_y = (config.HEIGHT - 240) // 2
        offset_x = (config.WIDTH - 320) // 2
        pyxel.cls(1)
        pyxel.rect(0, 0, config.WIDTH, 12, 0)
        title = "CONTROLES" if self.page == 0 else "REGLAS"
        ui.text_c(3 + offset_y, title + "  " + str(self.page + 1) + "/" + str(self.PAGES), 10)
        if self.page == 0:
            self.draw_controls(offset_x, offset_y)
        else:
            self.draw_rules(offset_x, offset_y)
        last = self.page == self.PAGES - 1
        ui.text_c(169 + offset_y, ("ENTER VOLVER" if last else "ENTER SIGUIENTE") + "   ESC MENU", 6)

    def draw_controls(self, offset_x, offset_y):
        ui.text_c(17 + offset_y, "LLEGA A LA PUERTA EXIT ANTES QUE LOS DEMAS.", 7)
        ui.text_c(26 + offset_y, str(config.MAX_ROUNDS) + " RONDAS. LAS PUNTUACIONES SE ACUMULAN.", 7)
        for name, x in zip(COLUMNS, COLUMN_X):
            ui.text(offset_x + x, 37 + offset_y, name, 6)
        for i, labels in enumerate(config.PLAYER_KEY_LABELS):
            y = 49 + offset_y + i * 14
            color = config.PLAYER_COLORS[i]
            sprites.draw_player(offset_x + 8, y - 4, "idle", color, player_id=i + 1)
            ui.text(offset_x + 24, y, "P" + str(i + 1), color)
            for label, x in zip(labels, COLUMN_X):
                ui.text(offset_x + x, y, label, 7)
        ui.text(offset_x + 8, 92 + offset_y, "UN EFECTO ALEATORIO EN CADA PODER", 10)
        legend = [
            ("boost", "BOOST: 6 EFECTOS; INCLUYE TELEPORT Y CHECKPOINT"),
            ("troll", "TROLL: 7 EFECTOS; INCLUYE ATAQUES Y TELEPORT"),
        ]
        for i, (kind, desc) in enumerate(legend):
            y = 103 + offset_y + i * 12
            pyxel.rect(offset_x + 9, y, 9, 9, 0)
            sprites.draw_item(offset_x + 8, y - 1, kind)
            ui.text(offset_x + 24, y + 1, desc, 7)
        ui.text(offset_x + 8, 131 + offset_y, "RECOGELO TOCANDOLO; USALO CON SU TECLA.", 10)
        sprites.draw_guard(offset_x + 8, 143 + offset_y, 0)
        ui.text(offset_x + 24, 145 + offset_y, "GUARDIA: -1 VIDA Y -100 PTS", 8)
        ui.text(offset_x + 8, 157 + offset_y, "HAY UNO EN CADA PLATAFORMA; APARECE OTRO CADA " + str(config.POWERUP_SPAWN_SECONDS) + " S.  P PAUSA", 12)

    def draw_rules(self, offset_x, offset_y):
        y = 18 + offset_y
        for line, color in RULES:
            if color == 10 and y > 18:
                y += 3                      # aire antes de cada apartado
            ui.text(offset_x + 8, y, line, color)
            y += 9
