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
        ("MANOS LARGAS", "ROBA EL BOOST A UN RIVAL"),
        ("AMENAZANTE", "LOS GUARDIAS TE EVITAN"),
        ("ESCUDO", "EL PROXIMO GOLPE NO QUITA VIDA"),
    )

    def __init__(self, x, y):
        super().__init__(x, y)
        self.name, self.description = self.EFFECTS[
            pyxel.rndi(0, len(self.EFFECTS) - 1)]

    def apply(self, targets, scene):
        duration = config.BOOST_DURATION_SECONDS * config.FPS
        for target in targets:
            if self.name == "MANOS LARGAS":
                self.description = scene.steal_boost(target)
            elif self.name == "AMENAZANTE":
                target.boost_threat_timer = max(target.boost_threat_timer, duration)
            else:
                target.boost_shield = True


class TrollPowerUp(PowerUp):
    category = "troll"
    kind = "troll"
    name = "TROLL"
    EFFECTS = (
        ("SUELO DE MIEL", "TE PEGA AL SUELO; SALTO -20%"),
        ("TERREMOTO", "BAJA UN NIVEL Y TIEMBLA LA PANTALLA"),
        ("RAYO", "LOS RIVALES VAN 30% MAS LENTO"),
        ("AMBIZURDO", "INVIERTE IZQUIERDA Y DERECHA"),
    )

    def __init__(self, x, y):
        super().__init__(x, y)
        self.name, self.description = self.EFFECTS[
            pyxel.rndi(0, len(self.EFFECTS) - 1)]

    def apply(self, targets, scene):
        duration = config.TROLL_DURATION_SECONDS * config.FPS
        for target in targets:
            if self.name == "SUELO DE MIEL":
                target.troll_honey_timer = max(target.troll_honey_timer, duration)
                target.troll_jump_weak_timer = max(target.troll_jump_weak_timer, duration)
            elif self.name == "TERREMOTO":
                scene.drop_players_one_level(targets)
                return
            elif self.name == "RAYO":
                target.troll_slow_timer = max(target.troll_slow_timer, duration)
            else:
                target.troll_invert_timer = max(target.troll_invert_timer, duration)


POWERUP_TYPES = (BoostPowerUp, TrollPowerUp)


def create_random_powerup(x, y):
    powerup_type = POWERUP_TYPES[pyxel.rndi(0, len(POWERUP_TYPES) - 1)]
    return powerup_type(x, y)
