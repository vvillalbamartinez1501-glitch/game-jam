"""Registro de niveles. Cada nivel es un diccionario de datos (ver levels/patio.py)."""
import copy
from levels import patio, bloque, torre, nido, neon_club

# Orden de los niveles. La ronda 1 usa el primero, la 2 el segundo...
# Si hay menos niveles que rondas, se vuelve a empezar por el primero.
LEVELS = [patio.LEVEL, bloque.LEVEL, torre.LEVEL, nido.LEVEL, neon_club.LEVEL]

LADDER_WIDTH = 9   # ancho por defecto de la zona de subida de una escalera


def get_level(round_number, level_index=None):
    """Devuelve una copia del nivel elegido con ajustes para la ronda actual."""
    selected_index = round_number if level_index is None else level_index
    level = copy.deepcopy(LEVELS[(selected_index - 1) % len(LEVELS)])
    # Pisos ordenados de abajo (0) a arriba: sirven para dar +50 al subir.
    heights = sorted({p["y"] for p in level["platforms"]}, reverse=True)
    level["floor_index"] = {y: i for i, y in enumerate(heights)}
    # Las rampas se guardan como plataformas inclinadas: "y" en x, "y2" en x + w.
    for x1, y1, x2, y2 in level.get("ramps", ()):
        if x2 < x1:                       # que el ancho sea siempre positivo
            x1, y1, x2, y2 = x2, y2, x1, y1
        if x2 > x1:
            level["platforms"].append({"x": x1, "y": y1, "w": x2 - x1, "y2": y2, "slope": True})
    # Una escalera cuyo pie esta en una plataforma solida deja al jugador en suelo solido.
    solid_tops = {p["y"] for p in level["platforms"] if p.get("solid")}
    for ladder in level["ladders"]:
        ladder.setdefault("w", LADDER_WIDTH)
        ladder["solid_bottom"] = ladder["y1"] in solid_tops
    level.setdefault("enemy", "guard")
    level["guards"] = list(level["guards"])
    for from_round, guards in sorted(level.get("extra_guards", {}).items()):
        if round_number >= from_round:
            level["guards"] += guards
    return level
