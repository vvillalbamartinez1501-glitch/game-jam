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
