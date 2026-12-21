import pyxel


class PowerUp:
    SIZE = 9

    def __init__(self, x, y, kind):
        self.x, self.y = x, y
        self.kind = kind
        self.collected = False
        self.phase = 0

    def update(self):
        self.phase = (self.phase + 1) % 36

    def hits(self, player):
        return (not self.collected and player.x < self.x + self.SIZE
                and player.x + player.WIDTH > self.x and player.y < self.y + self.SIZE
                and player.y + player.HEIGHT > self.y)

    def draw(self):
        if self.collected:
            return
        bob = 1 if self.phase < 18 else 0
        x, y = self.x, self.y - bob
        color = {"energy": 10, "heart": 8, "zap": 12}[self.kind]
        pyxel.rect(x + 1, y + 1, 7, 7, 0)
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
