import math
import pyxel
import config
from assets import sprites, audio

NONE, HIT, BLOCKED = 0, 1, 2
DASH_COOLDOWN = 105
SHIELD_COOLDOWN = 240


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
        self.drop = 0
        self.ground_y = None
        self.ground_solid = True
        self.level = 0
        self.anim = 0
        if full:
            self.score = 0
            self.lives = config.START_LIVES

    def new_round(self):
        """Vuelve a la celda con las vidas llenas; los puntos se conservan."""
        self.reset(full=False)
        self.lives = config.START_LIVES

    def update(self, platforms):
        if not self.active:
            return
        left, right, jump, down, dash, shield = self.controls
        for name in ("invuln", "dash_timer", "shield_timer", "stun_timer",
                     "cooldown_dash", "cooldown_shield", "drop"):
            value = getattr(self, name)
            if value:
                setattr(self, name, value - 1)

        if self.stun_timer == 0:
            direction = int(pyxel.btn(right)) - int(pyxel.btn(left))
            if direction:
                self.facing = direction
                self.anim += 1
            if pyxel.btnp(dash) and self.cooldown_dash == 0:
                self.dash_timer = 9
                self.cooldown_dash = DASH_COOLDOWN
                audio.play("dash")
            # El dash empuja siempre hacia donde mira, aunque sueltes la tecla.
            self.vx = self.facing * 3.2 if self.dash_timer else direction * 1.55
            if pyxel.btnp(jump) and self.on_ground:
                self.vy = -4.7
                self.on_ground = False
                audio.play("jump")
            if pyxel.btnp(down) and self.on_ground and not self.ground_solid:
                self.drop = 10   # atraviesa la plataforma hacia abajo
            if pyxel.btnp(shield) and self.cooldown_shield == 0:
                self.shield_timer = 100
                self.cooldown_shield = SHIELD_COOLDOWN
                audio.play("shield")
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
                if self.drop and not p.get("solid"):
                    continue
                if (old_bottom <= p["y"] + 1 and self.y + self.HEIGHT >= p["y"]
                        and self.x + self.WIDTH > p["x"] and self.x < p["x"] + p["w"]):
                    self.y = p["y"] - self.HEIGHT
                    self.vy = 0
                    self.on_ground = True
                    self.ground_y = p["y"]
                    self.ground_solid = bool(p.get("solid"))
                    break
        if self.y > config.HEIGHT + 8:
            self.take_hit(force=True)

    def take_hit(self, force=False):
        """Devuelve HIT, BLOCKED (el escudo absorbe el golpe) o NONE."""
        if not force:
            if self.invuln:
                return NONE
            if self.shield_timer:
                self.shield_timer = 0
                self.invuln = 25
                return BLOCKED
        self.lives -= 1
        self.invuln = 75
        self.x, self.y = self.spawn_x, self.spawn_y
        self.vx = self.vy = 0
        self.dash_timer = 0
        if self.lives <= 0:
            self.active = False
        return HIT

    def frame_name(self):
        if not self.on_ground:
            return "jump"
        if abs(self.vx) > 0.1:
            return "walk1" if (self.anim // 4) % 2 == 0 else "walk2"
        return "idle"

    def draw(self):
        if not self.active:
            return
        if self.invuln and pyxel.frame_count % 6 < 3:
            return
        x, y = int(self.x), int(self.y)
        sprites.draw_player(x, y, self.frame_name(), self.color, self.facing < 0)
        if self.shield_timer:
            pyxel.circb(x + 4, y + 6, 9, 12 if pyxel.frame_count % 4 < 2 else 7)
        if self.stun_timer:
            for k in range(3):
                a = pyxel.frame_count * 0.25 + k * 2.1
                pyxel.pset(int(x + 4 + math.cos(a) * 5), int(y - 3 + math.sin(a) * 2), 10)
