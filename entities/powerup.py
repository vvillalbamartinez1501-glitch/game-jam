import pyxel

import config


class PowerUp:
    TYPES = ("speed", "shield", "scramble")

    def __init__(self, x, y, kind="speed"):
        self.x = x
        self.y = y
        self.kind = kind
        self.width = 8
        self.height = 8
        self.collected = False
        self.phase = 0

    def overlaps(self, player):
        return (
            player.x < self.x + self.width
            and player.x + player.width > self.x
            and player.y < self.y + self.height
            and player.y + player.height > self.y
        )

    def update(self):
        self.phase = (self.phase + 1) % 30

    def draw(self):
        if self.collected:
            return
        colors = {
            "speed": config.COLORS["yellow"],
            "shield": config.COLORS["cyan"],
            "scramble": config.COLORS["pink"],
        }
        pyxel.rectb(self.x, self.y, self.width, self.height, colors[self.kind])
        pyxel.rect(self.x + 3, self.y + 2, 2, 4, colors[self.kind])
        if self.phase < 15:
            pyxel.pset(self.x + 1, self.y + 1, config.COLORS["white"])

