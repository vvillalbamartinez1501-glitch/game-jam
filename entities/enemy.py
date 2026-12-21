import pyxel

import config


class Enemy:
    def __init__(self, x, y, min_x, max_x, speed=0.55):
        self.x = float(x)
        self.y = float(y)
        self.min_x = min_x
        self.max_x = max_x
        self.speed = speed
        self.direction = 1
        self.width = 7
        self.height = 7

    def update(self, difficulty=1.0):
        self.x += self.speed * difficulty * self.direction
        if self.x <= self.min_x or self.x + self.width >= self.max_x:
            self.direction *= -1

    def overlaps(self, player):
        return (
            player.x < self.x + self.width
            and player.x + player.width > self.x
            and player.y < self.y + self.height
            and player.y + player.height > self.y
        )

    def draw(self):
        x = int(self.x)
        y = int(self.y)
        pyxel.rect(x, y + 1, self.width, 5, config.COLORS["purple"])
        pyxel.rect(x + 1, y, 2, 2, config.COLORS["red"])
        pyxel.rect(x + 4, y, 2, 2, config.COLORS["red"])
        pyxel.rect(x + 1, y + 6, 2, 1, config.COLORS["gray"])
        pyxel.rect(x + 4, y + 6, 2, 1, config.COLORS["gray"])

