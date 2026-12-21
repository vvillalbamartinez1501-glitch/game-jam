import pyxel


class Guard:
    WIDTH = 10
    HEIGHT = 11

    def __init__(self, x, y, min_x, max_x, speed=0.55):
        self.x, self.y = float(x), float(y)
        self.min_x, self.max_x = min_x, max_x
        self.speed = speed
        self.direction = 1
        self.phase = 0

    def update(self, difficulty=1.0):
        self.phase = (self.phase + 1) % 30
        self.x += self.speed * difficulty * self.direction
        if self.x <= self.min_x or self.x + self.WIDTH >= self.max_x:
            self.direction *= -1
            self.x = max(self.min_x, min(self.max_x - self.WIDTH, self.x))

    def hits(self, player):
        return (player.x < self.x + self.WIDTH and player.x + player.WIDTH > self.x
                and player.y < self.y + self.HEIGHT and player.y + player.HEIGHT > self.y)

    def draw(self):
        x, y = int(self.x), int(self.y)
        pyxel.rect(x + 2, y, 6, 3, 15)
        pyxel.rect(x, y + 3, 10, 6, 8)
        pyxel.rect(x + 2, y + 4, 2, 2, 7)
        pyxel.rect(x + 6, y + 4, 2, 2, 7)
        pyxel.rect(x + 1, y + 9, 3, 2, 5)
        pyxel.rect(x + 6, y + 9, 3, 2, 5)
