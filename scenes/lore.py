import pyxel
import config
import ui
from assets import audio

PAGES = [
    [
        "1984. CARCEL DE MAXIMA SEGURIDAD",
        "'EL PIXEL NEGRO'.",
        "",
        "UNA NOCHE DE TORMENTA SE FUNDE",
        "EL GENERADOR PRINCIPAL Y TODAS",
        "LAS CELDAS SE ABREN A LA VEZ.",
        "",
        "TRES PRESOS COMPARTEN UN UNICO",
        "PLAN: SUBIR PISO A PISO HASTA LA",
        "PUERTA DE SALIDA DEL TEJADO.",
    ],
    [
        "PERO SOLO UNO PUEDE CRUZARLA:",
        "EL PORTON SE SELLA EN CUANTO",
        "PASA EL PRIMERO.",
        "",
        "LOS GUARDIAS HACEN RONDAS CADA",
        "VEZ MAS RAPIDAS Y EL RELOJ NO",
        "PERDONA. NO CONFIES EN NADIE.",
        "",
        "TRES NOCHES. TRES RONDAS.",
        "UNA LEYENDA DE LAS RECREATIVAS.",
    ],
]


class LoreScene:
    def __init__(self, game):
        self.game = game
        self.page = 0
        self.chars = 0.0

    def total(self):
        return sum(len(line) for line in PAGES[self.page])

    def update(self):
        if pyxel.btnp(pyxel.KEY_ESCAPE):
            self.back()
            return
        if self.chars < self.total():
            self.chars += 1.2
            if int(self.chars) % 3 == 0 and self.chars < self.total():
                audio.play("move")
        if pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
            if self.chars < self.total():
                self.chars = self.total()
            elif self.page < len(PAGES) - 1:
                self.page += 1
                self.chars = 0.0
                audio.play("select")
            else:
                self.back()

    def back(self):
        from scenes.menu import MenuScene
        self.game.change_scene(MenuScene(self.game))

    def draw(self):
        offset_y = (config.HEIGHT - 180) // 2
        pyxel.cls(0)
        for y in range(0, config.HEIGHT, 3):           # lineas de monitor CRT
            pyxel.line(0, y, config.WIDTH, y, 1)
        ui.panel((config.WIDTH - 220) // 2, 8 + offset_y, 220, 160, 12)
        ui.text_c(14 + offset_y, "- HISTORIA " + str(self.page + 1) + "/" + str(len(PAGES)) + " -", 10)
        remaining = int(self.chars)
        for i, line in enumerate(PAGES[self.page]):
            shown = line[:max(0, remaining)]
            remaining -= len(line)
            ui.text((config.WIDTH - 172) // 2, 34 + offset_y + i * 11, shown, 11 if i == 0 and self.page == 0 else 7)
        done = self.chars >= self.total()
        if done and ui.blink(30, 20):
            last = self.page == len(PAGES) - 1
            ui.text_c(152 + offset_y, "ENTER: " + ("VOLVER" if last else "SIGUIENTE"), 10)
        elif not done:
            ui.text_c(152 + offset_y, "ENTER: SALTAR", 6)
