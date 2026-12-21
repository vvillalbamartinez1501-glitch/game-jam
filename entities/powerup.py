import pyxel
from assets import sprites


class PowerUp:
    SIZE = sprites.ITEM_SIZE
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

    def use(self, _player):
        return


class EnergyPowerUp(PowerUp):
    kind = "energy"
    name = "ENERGIA"
    description = "RECARGA EL DASH"


class HeartPowerUp(PowerUp):
    kind = "heart"
    name = "CORAZON"
    description = "RECUPERA UNA VIDA"


class ZapPowerUp(PowerUp):
    kind = "zap"
    name = "RAYO"
    description = "ATURDE A LOS RIVALES"


POWERUP_TYPES = (EnergyPowerUp, HeartPowerUp, ZapPowerUp)


def create_random_powerup(x, y):
    powerup_type = POWERUP_TYPES[pyxel.rndi(0, len(POWERUP_TYPES) - 1)]
    return powerup_type(x, y)
