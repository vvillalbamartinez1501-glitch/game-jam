import pyxel

import config


class Player:
    WIDTH = 9
    HEIGHT = 13

    def __init__(self, index, x, y, controls, color):
        self.index = index
        self.x = float(x)
        self.y = float(y)
        self.spawn_x = x
        self.spawn_y = y
        self.width = self.WIDTH
        self.height = self.HEIGHT
        self.vx = 0.0
        self.vy = 0.0
        self.controls = controls
        self.color = color
        self.score = 0
        self.lives = 3
        self.active = True
        self.on_ground = False
        self.facing = 1
        self.invuln = 0
        self.boost_timer = 0
        self.shield_timer = 0
        self.stun_timer = 0
        self.boost_powerup = None
        self.attack_powerup = None

    def reset(self):
        self.x = float(self.spawn_x)
        self.y = float(self.spawn_y)
        self.vx = 0.0
        self.vy = 0.0
        self.on_ground = False

    def update(self, platforms):
        if not self.active:
            return

        left, right, jump, _, _, _ = self.controls
        for attribute in ("invuln", "boost_timer", "shield_timer", "stun_timer"):
            value = getattr(self, attribute)
            if value > 0:
                setattr(self, attribute, value - 1)

        if self.stun_timer == 0:
            direction = int(self.is_pressed(right)) - int(self.is_pressed(left))
            if direction:
                self.facing = direction
            speed = 2.8 if self.boost_timer else 1.55
            self.vx = direction * speed
            if self.is_pressed(jump, just_pressed=True) and self.on_ground:
                self.vy = -4.7
                self.on_ground = False
        else:
            self.vx *= 0.85

        self.vy = min(self.vy + 0.22, 4.2)
        old_x = self.x
        old_y = self.y
        self.x += self.vx
        self.resolve_horizontal(platforms, old_x)
        self.on_ground = False
        self.y += self.vy
        self.resolve_vertical(platforms)

        self.x = max(0, min(config.WIDTH - self.width, self.x))
        if self.y > config.HEIGHT + 8:
            self.take_hit(force=True)

    @staticmethod
    def is_pressed(keys, just_pressed=False):
        if not isinstance(keys, tuple):
            keys = (keys,)
        return any(pyxel.btnp(key) if just_pressed else pyxel.btn(key) for key in keys)

    def resolve_horizontal(self, platforms, old_x):
        for platform in platforms:
            if self.overlaps(platform):
                if self.vx > 0:
                    self.x = old_x
                    self.x = min(self.x, platform["x"] - self.width)
                elif self.vx < 0:
                    self.x = old_x
                    self.x = max(self.x, platform["x"] + platform["w"])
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

    def take_hit(self, force=False):
        if not force and (self.invuln or self.shield_timer):
            return False
        self.lives -= 1
        self.invuln = 75
        self.reset()
        if self.lives <= 0:
            self.active = False
        return True

    def take_powerup(self, kind):
        if kind in ("energy", "heart"):
            self.boost_powerup = kind
        else:
            self.attack_powerup = kind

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
        if self.invuln and pyxel.frame_count % 6 < 3:
            return
        x = int(self.x)
        y = int(self.y)
        pyxel.rect(x + 2, y, 5, 4, config.COLORS["peach"])
        pyxel.rect(x + 1, y + 4, 7, 6, self.color)
        pyxel.rect(x + 2, y + 5, 5, 2, config.COLORS["white"])
        pyxel.rect(x, y + 5, 2, 4, config.COLORS["peach"])
        pyxel.rect(x + 8, y + 5, 2, 4, config.COLORS["peach"])
        pyxel.rect(x + 1, y + 10, 3, 3, config.COLORS["light_gray"])
        pyxel.rect(x + 6, y + 10, 3, 3, config.COLORS["light_gray"])
        pyxel.pset(x + 5, y + 2, config.COLORS["black"])
        if self.shield_timer:
            pyxel.circb(x + 4, y + 6, 9, config.COLORS["cyan"])

