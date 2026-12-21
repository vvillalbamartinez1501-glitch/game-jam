import pyxel
from assets import sprites


class Guard:
    WIDTH = sprites.GUARD_W
    HEIGHT = sprites.GUARD_H

    def __init__(self, x, y, min_x, max_x, speed=0.55):
        self.x, self.y = float(x), float(y)
        self.min_x, self.max_x = min_x, max_x
        self.speed = speed
        self.direction = 1
        self.phase = 0

    def update(self, difficulty=1.0, players=()):
        self.phase = (self.phase + 1) % 32
        threatened = [
            player for player in players
            if player.active and player.boost_threat_timer
            and abs(player.y - self.y) < 20
            and abs((player.x + player.WIDTH / 2) - (self.x + self.WIDTH / 2)) < 64
        ]
        if threatened:
            player = min(
                threatened,
                key=lambda target: abs((target.x + target.WIDTH / 2)
                                       - (self.x + self.WIDTH / 2)),
            )
            self.direction = -1 if self.x + self.WIDTH / 2 < player.x + player.WIDTH / 2 else 1
        self.x += self.speed * difficulty * self.direction
        if self.x <= self.min_x or self.x + self.WIDTH >= self.max_x:
            self.direction *= -1
            self.x = max(self.min_x, min(self.max_x - self.WIDTH, self.x))

    def hits(self, player):
        return (player.x < self.x + self.WIDTH and player.x + player.WIDTH > self.x
                and player.y < self.y + self.HEIGHT and player.y + player.HEIGHT > self.y)

    def draw(self):
        sprites.draw_guard(int(self.x), int(self.y), self.phase // 8, self.direction < 0)


class Spider:
    """Araña enemiga: patrulla una plataforma y dibuja su propio sprite pixel art."""
    WIDTH = 26
    HEIGHT = 21

    def __init__(self, x, y, min_x, max_x, speed=0.7):
        self.x, self.y = float(x), float(y)
        self.min_x, self.max_x = min_x, max_x
        self.speed = speed
        self.direction = 1
        self.phase = 0

    def update(self, difficulty=1.0, players=()):
        self.phase = (self.phase + 1) % 24
        threatened = [
            player for player in players
            if player.active and player.boost_threat_timer
            and abs(player.y - self.y) < 20
            and abs((player.x + player.WIDTH / 2) - (self.x + self.WIDTH / 2)) < 64
        ]
        if threatened:
            player = min(
                threatened,
                key=lambda target: abs((target.x + target.WIDTH / 2)
                                       - (self.x + self.WIDTH / 2)),
            )
            self.direction = -1 if self.x + self.WIDTH / 2 < player.x + player.WIDTH / 2 else 1
        self.x += self.speed * difficulty * self.direction
        if self.x <= self.min_x or self.x + self.WIDTH >= self.max_x:
            self.direction *= -1
            self.x = max(self.min_x, min(self.max_x - self.WIDTH, self.x))

    def hits(self, player):
        return (player.x < self.x + self.WIDTH and player.x + player.WIDTH > self.x
                and player.y < self.y + self.HEIGHT and player.y + player.HEIGHT > self.y)

    def draw(self):
        x, y = int(self.x), int(self.y)
        pulse = (pyxel.frame_count // 5) % 2
        # Ocho patas largas y angulosas, con articulaciones visibles.
        for side in (-1, 1):
            for i, row in enumerate((5, 9, 13, 17)):
                sx = x + (7 if side < 0 else 19)
                knee_x = x + (-2 - i if side < 0 else 28 + i)
                foot_x = x + (-7 - i if side < 0 else 33 + i)
                lift = (pulse * 2 if (i + pyxel.frame_count // 4) % 2 else 0)
                pyxel.line(sx, y + row, knee_x, y + row - 5 - lift, 1)
                pyxel.line(knee_x, y + row - 5 - lift, foot_x, y + row + 2, 5)
                pyxel.pset(knee_x, y + row - 5 - lift, 13)
        # Abdomen grande, caparazon segmentado y cabeza brillante.
        pyxel.ellipr(x + 5, y + 5, 17, 14, 1)
        pyxel.ellipr(x + 7, y + 3, 13, 13, 5)
        pyxel.ellipr(x + 9, y + 5, 9, 9, 8)
        pyxel.line(x + 10, y + 8, x + 17, y + 13, 1)
        pyxel.line(x + 17, y + 13, x + 12, y + 17, 1)
        # Seis ojos rojos, dos colmillos y reflejos blancos.
        for ex, ey in ((10,7),(15,6),(20,7),(11,11),(15,12),(19,11)):
            pyxel.circ(x + ex, y + ey, 2 if ey < 10 else 1, 8)
            pyxel.pset(x + ex, y + ey, 7)
        pyxel.line(x + 12, y + 14, x + 10, y + 19, 7)
        pyxel.line(x + 18, y + 14, x + 20, y + 19, 7)
        pyxel.line(x + 10, y + 19, x + 12, y + 17, 8)
        pyxel.line(x + 20, y + 19, x + 18, y + 17, 8)
