import pyxel
import config
from assets import sprites


class PowerUp:
    SIZE = sprites.ITEM_SIZE
    category = None
    kind = None
    name = "POWER-UP"
    description = ""

    def __init__(self, x, y):
        self.x, self.y = x, y
        self.phase = 0

    def update(self):
        self.phase = (self.phase + 1) % 36

    def hits(self, player):
        return (player.x < self.x + self.SIZE and player.x + player.WIDTH > self.x
                and player.y < self.y + self.SIZE
                and player.y + player.HEIGHT > self.y)

    def draw(self):
        bob = 1 if self.phase < 18 else 0
        x, y = self.x, self.y - bob
        pyxel.rect(x + 1, y + 1, 7, 7, 0)
        sprites.draw_item(x, y, self.kind)

    def draw_icon(self, x, y):
        sprites.draw_item(x, y, self.kind)

class BoostPowerUp(PowerUp):
    category = "boost"
    kind = "boost"
    name = "BOOST"
    EFFECTS = (
        ("MAS VELOCIDAD", "boost_speed_timer"),
        ("SALTO MAS ALTO", "boost_jump_timer"),
    )

    def __init__(self, x, y):
        super().__init__(x, y)
        self.description, self.target_timer = self.EFFECTS[
            pyxel.rndi(0, len(self.EFFECTS) - 1)]

    def apply(self, targets):
        duration = config.BOOST_DURATION_SECONDS * config.FPS
        for target in targets:
            current = getattr(target, self.target_timer)
            setattr(target, self.target_timer, max(current, duration))


class TrollPowerUp(PowerUp):
    category = "troll"
    kind = "troll"
    name = "TROLL"
    EFFECTS = (
        ("RALENTIZA A LOS RIVALES", "troll_slow_timer"),
        ("IMPIDE SALTAR A LOS RIVALES", "troll_no_jump_timer"),
    )

    def __init__(self, x, y):
        super().__init__(x, y)
        self.description, self.target_timer = self.EFFECTS[
            pyxel.rndi(0, len(self.EFFECTS) - 1)]

    def apply(self, targets):
        duration = config.TROLL_DURATION_SECONDS * config.FPS
        for target in targets:
            current = getattr(target, self.target_timer)
            setattr(target, self.target_timer, max(current, duration))


POWERUP_TYPES = (BoostPowerUp, TrollPowerUp)


def create_random_powerup(x, y):
    powerup_type = POWERUP_TYPES[pyxel.rndi(0, len(POWERUP_TYPES) - 1)]
    return powerup_type(x, y)
