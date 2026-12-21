import pyxel
import config


class Player:
    WIDTH = 9
    HEIGHT = 13

    def __init__(self, index, x, y):
        self.index = index
        self.spawn_x = float(x)
        self.spawn_y = float(y)
        self.color = config.PLAYER_COLORS[index - 1]
        self.controls = config.PLAYER_CONTROLS[index - 1]
        self.reset(full=True)

    def reset(self, full=False):
        self.x, self.y = self.spawn_x, self.spawn_y
        self.vx = self.vy = 0.0
        self.on_ground = False
        self.facing = 1
        self.active = True
        self.invuln = 0
        self.dash_timer = 0
        self.shield_timer = 0
        self.stun_timer = 0
        self.cooldown_dash = 0
        self.cooldown_shield = 0
        if full:
            self.score = 0
            self.lives = 3

    def rect(self):
        return (self.x, self.y, self.WIDTH, self.HEIGHT)

    def overlaps(self, other):
        return (self.x < other.x + other.WIDTH and self.x + self.WIDTH > other.x
                and self.y < other.y + other.HEIGHT and self.y + self.HEIGHT > other.y)

    def update(self, platforms):
        if not self.active:
            return
        left, right, jump, down, dash, shield = self.controls
        if self.invuln: self.invuln -= 1
        if self.dash_timer: self.dash_timer -= 1
        if self.shield_timer: self.shield_timer -= 1
        if self.stun_timer: self.stun_timer -= 1
        if self.cooldown_dash: self.cooldown_dash -= 1
        if self.cooldown_shield: self.cooldown_shield -= 1

        if self.stun_timer == 0:
            direction = int(pyxel.btn(right)) - int(pyxel.btn(left))
            if direction:
                self.facing = direction
            speed = 1.55 if self.dash_timer == 0 else 3.2
            self.vx = direction * speed
            if pyxel.btnp(jump) and self.on_ground:
                self.vy = -4.7
                self.on_ground = False
            if pyxel.btnp(dash) and self.cooldown_dash == 0:
                self.dash_timer = 9
                self.cooldown_dash = 105
                self.vx = self.facing * 3.2
            if pyxel.btnp(shield) and self.cooldown_shield == 0:
                self.shield_timer = 100
                self.cooldown_shield = 240
        else:
            self.vx *= 0.85

        self.vy = min(self.vy + 0.22, 4.2)
        old_bottom = self.y + self.HEIGHT
        self.x += self.vx
        self.x = max(0, min(config.WIDTH - self.WIDTH, self.x))

        self.y += self.vy
        self.on_ground = False
        if self.vy >= 0:
            for p in platforms:
                if (old_bottom <= p["y"] + 1 and self.y + self.HEIGHT >= p["y"]
                        and self.x + self.WIDTH > p["x"] and self.x < p["x"] + p["w"]):
                    self.y = p["y"] - self.HEIGHT
                    self.vy = 0
                    self.on_ground = True
                    break
        if self.y > config.HEIGHT + 8:
            self.take_hit(force=True)

    def take_hit(self, force=False):
        if not force and (self.invuln or self.shield_timer):
            return False
        self.lives -= 1
        self.invuln = 75
        self.x, self.y = self.spawn_x, self.spawn_y
        self.vx = self.vy = 0
        if self.lives <= 0:
            self.active = False
        return True

    def draw(self):
        if not self.active:
            return
        if self.invuln and pyxel.frame_count % 6 < 3:
            return
        x, y = int(self.x), int(self.y)
        # Silueta de preso original: cabeza, uniforme, brazos y botas.
        pyxel.rect(x + 2, y, 5, 4, 15)
        pyxel.rect(x + 1, y + 4, 7, 6, self.color)
        pyxel.rect(x + 2, y + 5, 5, 2, 7)
        pyxel.rect(x, y + 5, 2, 4, 15)
        pyxel.rect(x + 8, y + 5, 2, 4, 15)
        pyxel.rect(x + 1, y + 10, 3, 3, 6)
        pyxel.rect(x + 6, y + 10, 3, 3, 6)
        pyxel.pset(x + 5, y + 2, 0)
        if self.shield_timer:
            pyxel.circb(x + 4, y + 6, 9, 12)
