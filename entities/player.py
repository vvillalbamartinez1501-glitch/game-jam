import pyxel

import config


class Player:
    def __init__(self, index, x, y, controls, color):
        self.index = index
        self.x = float(x)
        self.y = float(y)
        self.spawn_x = x
        self.spawn_y = y
        self.width = 6
        self.height = 8
        self.vx = 0.0
        self.vy = 0.0
        self.controls = controls
        self.color = color
        self.score = 0
        self.active = True
        self.on_ground = False
        self.boost_timer = 0

    def reset(self):
        self.x = float(self.spawn_x)
        self.y = float(self.spawn_y)
        self.vx = 0.0
        self.vy = 0.0
        self.score = 0
        self.active = True
        self.boost_timer = 0

    def update(self, platforms):
        if not self.active:
            return

        left, right, up, down, action_a, action_b = self.controls
        speed = 1.6
        if self.is_pressed(left):
            self.vx = -speed
        elif self.is_pressed(right):
            self.vx = speed
        else:
            self.vx *= 0.65

        if self.is_pressed(up, just_pressed=True) and self.on_ground:
            self.vy = -3.2

        if self.is_pressed(down) and self.on_ground:
            self.vy = 0.5

        self.vy = min(self.vy + 0.18, 3.5)
        self.x += self.vx
        self.resolve_horizontal(platforms)
        self.y += self.vy
        self.on_ground = False
        self.resolve_vertical(platforms)

        self.x = max(0, min(config.WIDTH - self.width, self.x))
        if self.y > config.HEIGHT:
            self.reset()
            self.score = max(0, self.score - 100)

        if self.boost_timer > 0:
            self.boost_timer -= 1

    @staticmethod
    def is_pressed(keys, just_pressed=False):
        if not isinstance(keys, tuple):
            keys = (keys,)
        return any(pyxel.btnp(key) if just_pressed else pyxel.btn(key) for key in keys)

    def resolve_horizontal(self, platforms):
        for platform in platforms:
            if self.overlaps(platform):
                if self.vx > 0:
                    self.x = platform["x"] - self.width
                elif self.vx < 0:
                    self.x = platform["x"] + platform["w"]
                self.vx = 0

    def resolve_vertical(self, platforms):
        for platform in platforms:
            if self.overlaps(platform):
                if self.vy > 0:
                    self.y = platform["y"] - self.height
                    self.vy = 0
                    self.on_ground = True
                elif self.vy < 0:
                    self.y = platform["y"] + platform["h"]
                    self.vy = 0

    def overlaps(self, rect):
        return (
            self.x < rect["x"] + rect["w"]
            and self.x + self.width > rect["x"]
            and self.y < rect["y"] + rect["h"]
            and self.y + self.height > rect["y"]
        )

    def draw(self):
        if not self.active:
            return
        x = int(self.x)
        y = int(self.y)
        pyxel.rect(x + 1, y, self.width - 2, 3, self.color)
        pyxel.rect(x, y + 3, self.width, 4, config.COLORS["light_gray"])
        pyxel.rect(x + 1, y + 7, 2, 1, config.COLORS["white"])
        pyxel.rect(x + 3, y + 7, 2, 1, config.COLORS["white"])

