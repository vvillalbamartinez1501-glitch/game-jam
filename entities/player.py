import math
import pyxel
import config
from assets import sprites, audio

NONE, HIT, SHIELDED = 0, 1, 2
DASH_COOLDOWN = 105


class Player:
    WIDTH = 9
    HEIGHT = 13
    # Fisica del salto (tools/check_levels.py la usa para validar los niveles).
    JUMP_SPEED = 4.7
    BOOST_JUMP_SPEED = 5.8
    GRAVITY = 0.22
    MAX_FALL_SPEED = 4.2

    def __init__(self, index, x, y):
        self.index = index
        self.spawn_x = float(x)
        self.spawn_y = float(y)
        self.color = config.PLAYER_COLORS[index - 1]
        controls = config.PLAYER_CONTROLS[index - 1]
        self.controls = controls[:5]
        self.boost_key = controls[5]
        self.troll_key = controls[6]
        self.reset(full=True)

    def reset(self, full=False):
        self.x, self.y = self.spawn_x, self.spawn_y
        self.vx = self.vy = 0.0
        self.on_ground = False
        self.facing = 1
        self.active = True
        self.invuln = 0
        self.dash_timer = 0
        self.stun_timer = 0
        self.cooldown_dash = 0
        self.drop = 0
        self.ground_y = None
        self.ground_solid = True
        self.level = 0
        self.anim = 0
        self.ladder = None
        self.ladder_exit = None
        self.powerup_slots = {"boost": None, "troll": None}
        self.boost_speed_timer = 0
        self.boost_jump_timer = 0
        self.boost_threat_timer = 0
        self.boost_ghost_timer = 0
        self.boost_shield = False
        self.troll_slow_timer = 0
        self.troll_honey_timer = 0
        self.troll_jump_weak_timer = 0
        self.troll_invert_timer = 0
        self.checkpoint = None
        if full:
            self.score = 0
            self.lives = config.START_LIVES

    def new_round(self, spawn=None):
        """Vuelve a la celda con las vidas llenas; los puntos se conservan."""
        if spawn is not None:
            self.spawn_x, self.spawn_y = float(spawn[0]), float(spawn[1])
        self.reset(full=False)
        self.lives = config.START_LIVES

    def update(self, platforms, ladders=()):
        if not self.active:
            return
        left, right, jump, down, dash = self.controls
        for name in ("invuln", "dash_timer", "stun_timer", "cooldown_dash", "drop",
                     "boost_speed_timer", "boost_jump_timer", "boost_threat_timer",
                     "boost_ghost_timer",
                     "troll_slow_timer", "troll_honey_timer",
                     "troll_jump_weak_timer", "troll_invert_timer"):
            value = getattr(self, name)
            if value:
                setattr(self, name, value - 1)

        speed_multiplier = (1.5 if self.boost_speed_timer else 1.0)
        if self.troll_slow_timer:
            speed_multiplier *= 0.7

        if self.stun_timer == 0:
            direction = int(pyxel.btn(right)) - int(pyxel.btn(left))
            if self.troll_invert_timer:
                direction = -direction
            jump_pressed = pyxel.btnp(jump)
            honey_stuck = self.troll_honey_timer and self.on_ground and not jump_pressed
            if honey_stuck:
                direction = 0
            if direction:
                self.facing = direction
                self.anim += 1
            if not honey_stuck and pyxel.btnp(dash) and self.cooldown_dash == 0:
                self.dash_timer = 9
                self.cooldown_dash = DASH_COOLDOWN
                audio.play("dash")
            # El dash empuja siempre hacia donde mira, aunque sueltes la tecla.
            self.vx = (0.0 if honey_stuck else
                       self.facing * 3.2 if self.dash_timer else direction * 1.55)
            self.vx *= speed_multiplier
            lad = self.find_ladder(ladders)
            if self.ladder is None and lad and (pyxel.btn(jump) or pyxel.btn(down)):
                self.ladder = lad                     # agarra la escalera
                self.x = lad["x"] + lad["w"] / 2 - self.WIDTH / 2
                self.vx = self.vy = 0.0
                self.drop = 10
            if self.ladder is not None:
                self.climb(direction, speed_multiplier)
                return
            if jump_pressed and self.on_ground:
                jump_velocity = -(self.BOOST_JUMP_SPEED if self.boost_jump_timer else self.JUMP_SPEED)
                if self.troll_jump_weak_timer:
                    jump_velocity *= 0.8
                self.vy = jump_velocity
                self.on_ground = False
                audio.play("jump")
            if pyxel.btnp(down) and self.on_ground and not self.ground_solid:
                self.drop = 10   # atraviesa la plataforma hacia abajo
        else:
            self.vx *= 0.85

        self.vy = min(self.vy + self.GRAVITY, self.MAX_FALL_SPEED)
        old_top = self.y
        old_bottom = self.y + self.HEIGHT
        self.x += self.vx
        self.x = max(0, min(config.WIDTH - self.WIDTH, self.x))

        self.y += self.vy
        self.on_ground = False
        if self.vy < 0 and not self.boost_ghost_timer:
            for p in platforms:
                if p.get("slope"):
                    continue          # las rampas no hacen de techo
                platform_bottom = p["y"] + p.get("h", 6)
                if (old_top >= platform_bottom and self.y <= platform_bottom
                        and self.x + self.WIDTH > p["x"] and self.x < p["x"] + p["w"]):
                    self.y = platform_bottom
                    self.vy = 0
                    break
        if self.vy >= 0:
            for p in platforms:
                if self.drop and not p.get("solid"):
                    continue
                if p.get("slope"):
                    cx = self.x + self.WIDTH / 2
                    if p["x"] <= cx <= p["x"] + p["w"]:
                        surface = p["y"] + (p["y2"] - p["y"]) * ((cx - p["x"]) / p["w"])
                        if old_bottom <= surface + 2 and self.y + self.HEIGHT >= surface:
                            self.y = surface - self.HEIGHT
                            self.vy = 0
                            self.on_ground = True
                            self.ground_y = int(surface)
                            self.ground_solid = False
                            break
                elif (old_bottom <= p["y"] + 1 and self.y + self.HEIGHT >= p["y"]
                        and self.x + self.WIDTH > p["x"] and self.x < p["x"] + p["w"]):
                    self.y = p["y"] - self.HEIGHT
                    self.vy = 0
                    self.on_ground = True
                    self.ground_y = p["y"]
                    self.ground_solid = bool(p.get("solid"))
                    break
        if self.y > config.HEIGHT + 8:
            self.take_hit(force=True)

    def find_ladder(self, ladders):
        cx = self.x + self.WIDTH / 2
        feet = self.y + self.HEIGHT
        for lad in ladders:
            if lad is self.ladder_exit:
                left = lad["x"]
                right = lad["x"] + lad["w"]
                at_bottom = abs(feet - lad["y1"]) <= 2
                if cx < left or cx > right or at_bottom:
                    self.ladder_exit = None
                else:
                    continue
            if lad["x"] <= cx <= lad["x"] + lad["w"] and lad["y0"] - 1 <= feet <= lad["y1"] + 1:
                return lad
        return None

    def climb(self, direction, speed_multiplier):
        """Sube con la tecla de salto, baja con la de bajar; izquierda/derecha la suelta."""
        jump, down = self.controls[2:4]
        lad = self.ladder
        if direction:
            self.ladder = None
            self.vx = direction * 1.55 * speed_multiplier
            self.vy = 0.0
            self.drop = 0
            return
        move = int(pyxel.btn(down)) - int(pyxel.btn(jump))
        self.vy = 0.0
        if move:
            self.anim += 1
        self.y += move * 1.4 * speed_multiplier
        feet = self.y + self.HEIGHT
        if feet <= lad["y0"] or feet >= lad["y1"]:
            top = feet <= lad["y0"]
            self.y = (lad["y0"] if top else lad["y1"]) - self.HEIGHT
            self.on_ground = True
            self.ground_y = lad["y0"] if top else lad["y1"]
            self.ground_solid = not top and lad.get("solid_bottom", False)
            self.ladder = None
            if top:
                self.ladder_exit = lad
            self.drop = 0
        else:
            self.on_ground = False

    def take_hit(self, force=False):
        """Devuelve HIT, SHIELDED o NONE."""
        if not force and self.invuln:
            return NONE
        if self.boost_shield:
            self.boost_shield = False
            self.invuln = max(self.invuln, 20)
            self.vx = self.vy = 0
            self.dash_timer = 0
            self.ladder = None
            self.ladder_exit = None
            if force:
                self.x, self.y = self.checkpoint or (self.spawn_x, self.spawn_y)
            return SHIELDED
        self.lives -= 1
        self.invuln = 75
        self.x, self.y = self.checkpoint or (self.spawn_x, self.spawn_y)
        self.checkpoint = None
        self.vx = self.vy = 0
        self.dash_timer = 0
        self.ladder = None
        self.ladder_exit = None
        if self.lives <= 0:
            self.active = False
        return HIT

    def frame_name(self):
        if self.ladder is not None:
            return "walk1" if (self.anim // 5) % 2 == 0 else "walk2"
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
        sprites.draw_player(x, y, self.frame_name(), self.color, self.facing < 0, self.index)
        if self.boost_shield:
            pyxel.circb(x + self.WIDTH // 2, y + self.HEIGHT // 2, 8, 10)
        if self.boost_ghost_timer:
            pyxel.circb(x + self.WIDTH // 2, y + self.HEIGHT // 2, 7, 12)
        if self.stun_timer:
            for k in range(3):
                a = pyxel.frame_count * 0.25 + k * 2.1
                pyxel.pset(int(x + 4 + math.cos(a) * 5), int(y - 3 + math.sin(a) * 2), 10)
