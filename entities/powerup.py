import pyxel

import config


class PowerUp:
    SIZE = 9
    TYPES = ("energy", "heart", "zap")

    def __init__(self, x, y, kind="energy"):
        self.x = x
        self.y = y
        self.kind = kind
        self.width = self.SIZE
        self.height = self.SIZE
        self.collected = False
        self.phase = 0

    def overlaps(self, player):
        if self.collected:
            return False
        return (
            player.x < self.x + self.width
            and player.x + player.width > self.x
            and player.y < self.y + self.height
            and player.y + player.height > self.y
        )

    def update(self):
        self.phase = (self.phase + 1) % 36

    def draw(self):
        if self.collected:
            return
        bob = 1 if self.phase < 18 else 0
        x, y = self.x, self.y - bob
        color = {
            "energy": config.COLORS["yellow"],
            "heart": config.COLORS["red"],
            "zap": config.COLORS["cyan"],
        }[self.kind]
        pyxel.rect(x + 1, y + 1, 7, 7, config.COLORS["black"])
        pyxel.rectb(x, y, 9, 9, color)
        if self.kind == "energy":
            pyxel.line(x + 4, y + 1, x + 2, y + 5, color)
            pyxel.line(x + 2, y + 5, x + 5, y + 5, color)
            pyxel.line(x + 5, y + 5, x + 3, y + 8, color)
        elif self.kind == "heart":
            pyxel.pset(x + 2, y + 3, color)
            pyxel.pset(x + 6, y + 3, color)
            pyxel.rect(x + 2, y + 3, 5, 3, color)
            pyxel.tri(x + 2, y + 5, x + 7, y + 5, x + 4, y + 8, color)
        else:
            pyxel.line(x + 5, y + 1, x + 3, y + 5, color)
            pyxel.line(x + 3, y + 5, x + 6, y + 5, color)
            pyxel.line(x + 6, y + 5, x + 4, y + 8, color)

