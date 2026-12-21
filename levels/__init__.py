"""Registro de niveles. Cada nivel es un diccionario de datos (ver levels/carcel.py)."""
import copy
from levels import carcel

# Orden de los niveles. La ronda 1 usa el primero, la 2 el segundo...
# Si hay menos niveles que rondas, se vuelve a empezar por el primero.
LEVELS = [carcel.LEVEL]


def get_level(round_number):
    """Devuelve una copia lista para usar del nivel de esa ronda."""
    level = copy.deepcopy(LEVELS[(round_number - 1) % len(LEVELS)])
    # Pisos ordenados de abajo (0) a arriba: sirven para dar +50 al subir.
    heights = sorted({p["y"] for p in level["platforms"]}, reverse=True)
    level["floor_index"] = {y: i for i, y in enumerate(heights)}
    # Una escalera cuyo pie esta en una plataforma solida deja al jugador en suelo solido.
    solid_tops = {p["y"] for p in level["platforms"] if p.get("solid")}
    for ladder in level["ladders"]:
        ladder["solid_bottom"] = ladder["y1"] in solid_tops
    level["guards"] = list(level["guards"])
    for from_round, guards in sorted(level.get("extra_guards", {}).items()):
        if round_number >= from_round:
            level["guards"] += guards
    return level
