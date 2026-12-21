"""Cubo de hielo que el bartender lanza y rueda por las plataformas."""

import pyxel
from assets import sprites


class IceCube:
    SIZE = 6

    def __init__(self, x, y, vx, kind="ice", color=12, initial_vy=-1.5):
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = initial_vy
        self.kind = kind
        self.color = color
        self.platform = None
        self.spin = 0
        self.active = True

    def update(self, platforms):
        if not self.active:
            return
        self.spin += 1
        left_edge = min(platform["x"] for platform in platforms)
        right_edge = max(platform["x"] + platform["w"] for platform in platforms)
        bottom_edge = max(
            platform["y"] + platform.get("h", 7)
            for platform in platforms
            if not platform.get("slope")
        )
        if self.platform is not None:
            self.x += self.vx
            self.y = self.platform["y"] - self.SIZE
            if self.x <= self.platform["x"] or self.x + self.SIZE >= self.platform["x"] + self.platform["w"]:
                self.platform = None
                self.vy = 0.25
            return

        old_bottom = self.y + self.SIZE
        self.vy = min(self.vy + 0.24, 4.5)
        self.x += self.vx
        self.y += self.vy
        if self.x + self.SIZE < left_edge or self.x > right_edge:
            self.active = False
            return
        if self.vy >= 0:
            for platform in platforms:
                if (old_bottom <= platform["y"] + 1 and self.y + self.SIZE >= platform["y"]
                        and self.x + self.SIZE > platform["x"]
                        and self.x < platform["x"] + platform["w"]):
                    self.y = platform["y"] - self.SIZE
                    self.platform = platform
                    self.vy = 0
                    self.vx = -1.35 if self.vx < -0.15 else 1.35
                    break
        if self.y > bottom_edge:
            self.active = False

    def hits(self, player):
        return (self.active and player.x < self.x + self.SIZE and player.x + player.WIDTH > self.x
                and player.y < self.y + self.SIZE and player.y + player.HEIGHT > self.y)

    def draw(self):
        if self.active:
            if self.kind == "drink":
                sprites.draw_drink(int(self.x), int(self.y), self.color, self.spin)
            else:
                sprites.draw_ice_cube(int(self.x), int(self.y), self.spin)
