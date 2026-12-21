import pyxel
from assets import sprites


class PowerUp:
    SIZE = sprites.ITEM_SIZE

    def __init__(self, x, y, kind):
        self.x, self.y = x, y
        self.kind = kind
        self.collected = False
        self.phase = 0
        self.respawn_timer = 0

    def update(self):
        self.phase = (self.phase + 1) % 36
        if self.collected:
            self.respawn_timer -= 1
            if self.respawn_timer <= 0:
                self.collected = False

    def hits(self, player):
        return (not self.collected and player.x < self.x + self.SIZE
                and player.x + player.WIDTH > self.x and player.y < self.y + self.SIZE
                and player.y + player.HEIGHT > self.y)

    def draw(self):
        if self.collected:
            return
        bob = 1 if self.phase < 18 else 0
        x, y = self.x, self.y - bob
        pyxel.rect(x + 1, y + 1, 7, 7, 0)
        sprites.draw_item(x, y, self.kind)
